"""
Budget Management Module
Phase 9: Budget tracking, limit setting, and spending alerts.

Features:
  - Set per-category monthly budgets (persisted to SQLite)
  - Check actual spending vs budget for the current month
  - Alert when approaching or exceeding budget limits
  - Recommend budgets automatically based on historical spending
  - Monthly budget summary report
"""

import sqlite3
import os
from datetime import datetime
import pandas as pd
import numpy as np
from analysis import FinancialAnalyzer


class BudgetManager:
    """Manage monthly budgets per category"""

    def __init__(self, transaction_manager, db_path=None):
        self.tm = transaction_manager
        self.analyzer = FinancialAnalyzer(transaction_manager)

        if db_path is None:
            project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
            db_path = os.path.join(project_root, "data", "finance.db")
        self.db_path = db_path

        self._init_budget_table()

    # ------------------------------------------------------------------
    # DB helpers
    # ------------------------------------------------------------------

    def _connect(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_budget_table(self):
        """Create the budgets table if it doesn't exist."""
        try:
            with self._connect() as conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS budgets (
                        id       INTEGER PRIMARY KEY AUTOINCREMENT,
                        category TEXT NOT NULL UNIQUE,
                        amount   REAL NOT NULL,
                        updated  TEXT NOT NULL
                    )
                """)
                conn.commit()
        except sqlite3.Error as e:
            print(f"Error initialising budget table: {e}")

    # ------------------------------------------------------------------
    # CRUD
    # ------------------------------------------------------------------

    def set_budget(self, category: str, amount: float) -> bool:
        """
        Set or update the monthly budget for a category.

        Args:
            category: Category name (case-insensitive)
            amount:   Monthly budget limit in dollars

        Returns:
            bool: True on success
        """
        if amount <= 0:
            print("Budget amount must be positive.")
            return False
        category = category.strip().capitalize()
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with self._connect() as conn:
                conn.execute("""
                    INSERT INTO budgets (category, amount, updated)
                    VALUES (?, ?, ?)
                    ON CONFLICT(category) DO UPDATE SET amount=excluded.amount, updated=excluded.updated
                """, (category, amount, now))
                conn.commit()
            return True
        except sqlite3.Error as e:
            print(f"Error setting budget: {e}")
            return False

    def get_budgets(self) -> dict:
        """
        Return all saved budgets as {category: amount}.
        """
        try:
            with self._connect() as conn:
                rows = conn.execute("SELECT category, amount FROM budgets").fetchall()
            return {row['category']: row['amount'] for row in rows}
        except sqlite3.Error as e:
            print(f"Error reading budgets: {e}")
            return {}

    def delete_budget(self, category: str) -> bool:
        """Remove the budget for a category."""
        category = category.strip().capitalize()
        try:
            with self._connect() as conn:
                cur = conn.execute("DELETE FROM budgets WHERE category=?", (category,))
                conn.commit()
            return cur.rowcount > 0
        except sqlite3.Error as e:
            print(f"Error deleting budget: {e}")
            return False

    # ------------------------------------------------------------------
    # Spending vs Budget
    # ------------------------------------------------------------------

    def current_month_spending(self) -> dict:
        """
        Actual spending per category for the current calendar month.

        Returns:
            dict: {category: total_spent}
        """
        df = self.analyzer.get_dataframe()
        if df.empty:
            return {}
        now = datetime.now()
        month_df = df[
            (df['type'] == 'expense') &
            (df['date'].dt.year  == now.year) &
            (df['date'].dt.month == now.month)
        ]
        if month_df.empty:
            return {}
        return month_df.groupby('category')['amount'].sum().to_dict()

    def budget_status(self) -> list:
        """
        Compare actual current-month spending against budgets.

        Returns:
            list of dicts: [{category, budget, spent, remaining, pct_used, status}]
        """
        budgets  = self.get_budgets()
        spending = self.current_month_spending()

        all_categories = set(list(budgets.keys()) + list(spending.keys()))
        report = []
        for cat in sorted(all_categories):
            budget  = budgets.get(cat, None)
            spent   = spending.get(cat, 0.0)
            if budget is None:
                status = 'no budget'
                remaining = None
                pct = None
            else:
                remaining = budget - spent
                pct = (spent / budget * 100) if budget > 0 else 0
                if pct >= 100:
                    status = 'OVER BUDGET'
                elif pct >= 80:
                    status = 'WARNING (>80%)'
                elif pct >= 50:
                    status = 'On track'
                else:
                    status = 'Good'
            report.append({
                'category':  cat,
                'budget':    budget,
                'spent':     spent,
                'remaining': remaining,
                'pct_used':  pct,
                'status':    status,
            })
        return report

    # ------------------------------------------------------------------
    # Auto-recommend budgets
    # ------------------------------------------------------------------

    def recommend_budgets(self) -> dict:
        """
        Suggest budgets based on recent 3-month average spending per category,
        with a 10% buffer added.

        Returns:
            dict: {category: recommended_budget}
        """
        df = self.analyzer.get_dataframe()
        if df.empty:
            return {}

        now = datetime.now()
        # Last 90 days
        cutoff = pd.Timestamp(now) - pd.Timedelta(days=90)
        recent = df[(df['type'] == 'expense') & (df['date'] >= cutoff)]
        if recent.empty:
            return {}

        # Average monthly spend per category
        recent = recent.copy()
        recent['month'] = recent['date'].dt.to_period('M')
        monthly_cat = (
            recent.groupby(['category', 'month'])['amount']
            .sum()
            .groupby('category')
            .mean()
        )
        return {cat: round(float(avg * 1.10), 2) for cat, avg in monthly_cat.items()}

    # ------------------------------------------------------------------
    # Report
    # ------------------------------------------------------------------

    def get_summary_report(self) -> str:
        """
        Full budget report for the current month.

        Returns:
            str: Formatted multi-line report
        """
        now = datetime.now()
        lines = []
        sep  = '=' * 60
        thin = '-' * 40

        lines.append(f"\n{sep}")
        lines.append("  BUDGET MANAGEMENT REPORT")
        lines.append(f"  Month: {now.strftime('%B %Y')}")
        lines.append(sep)

        statuses = self.budget_status()
        if not statuses:
            lines.append("  No transactions or budgets found.")
            lines.append(sep)
            return '\n'.join(lines)

        # Table header
        lines.append(f"\n  {'Category':<20} {'Budget (Rs.)':>12} {'Spent (Rs.)':>12} {'Remaining':>12} {'Used%':>7}  Status")
        lines.append("  " + "-" * 76)

        total_budget = 0
        total_spent  = 0
        over_budget  = []

        for s in statuses:
            budget_str    = f"Rs.{s['budget']:>8,.2f}" if s['budget'] is not None else "    N/A    "
            remaining_str = f"Rs.{s['remaining']:>8,.2f}" if s['remaining'] is not None else "    N/A    "
            pct_str       = f"{s['pct_used']:>6.1f}%" if s['pct_used'] is not None else "   N/A "

            lines.append(
                f"  {s['category']:<20} {budget_str} Rs.{s['spent']:>8,.2f} "
                f"{remaining_str} {pct_str}  {s['status']}"
            )
            if s['budget']:
                total_budget += s['budget']
            total_spent += s['spent']
            if s['status'] == 'OVER BUDGET':
                over_budget.append(s['category'])

        lines.append("  " + "-" * 76)
        lines.append(f"  {'TOTAL':<20} Rs.{total_budget:>8,.2f} Rs.{total_spent:>8,.2f}")

        if over_budget:
            lines.append(f"\n  *** OVER BUDGET: {', '.join(over_budget)} ***")

        # Days remaining in month
        import calendar
        days_in_month  = calendar.monthrange(now.year, now.month)[1]
        days_remaining = days_in_month - now.day
        if total_budget > 0:
            remaining_budget = total_budget - total_spent
            daily_allowance  = max(remaining_budget / max(days_remaining, 1), 0)
            lines.append(f"\n  Days remaining this month: {days_remaining}")
            lines.append(f"  Daily spending allowance:  Rs. {daily_allowance:,.2f}")

        # Recommendations
        recs = self.recommend_budgets()
        if recs:
            budgets = self.get_budgets()
            unset = {cat: amt for cat, amt in recs.items() if cat not in budgets}
            if unset:
                lines.append(f"\nSUGGESTED BUDGETS (based on last 90 days + 10% buffer)")
                lines.append(thin)
                for cat, amt in sorted(unset.items(), key=lambda x: x[1], reverse=True):
                    lines.append(f"  {cat:<20} Rs. {amt:>10,.2f}/month")

        lines.append(f"\n{sep}\n")
        return '\n'.join(lines)
