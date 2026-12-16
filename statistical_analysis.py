"""
Statistical Analysis Module
Phase 3: Deep statistical analysis of financial data
Provides descriptive stats, percentile analysis, trend detection,
spending correlations, and formatted reports.
"""

import numpy as np
import pandas as pd
from analysis import FinancialAnalyzer
from datetime import datetime


class StatisticalAnalysis:
    """Phase 3: Statistical analysis of transactions"""

    def __init__(self, transaction_manager):
        self.tm = transaction_manager
        self.analyzer = FinancialAnalyzer(transaction_manager)

    # ------------------------------------------------------------------
    # Descriptive Statistics
    # ------------------------------------------------------------------

    def descriptive_stats(self):
        """
        Full descriptive statistics for expense and income amounts.

        Returns:
            dict: {'expenses': {...}, 'income': {...}}
        """
        expense_arr = self.analyzer.get_expense_array()
        income_arr = self.analyzer.get_income_array()

        def _stats(arr):
            if arr.size == 0:
                return {}
            return {
                'count':  int(len(arr)),
                'sum':    float(np.sum(arr)),
                'mean':   float(np.mean(arr)),
                'median': float(np.median(arr)),
                'std':    float(np.std(arr)),
                'var':    float(np.var(arr)),
                'min':    float(np.min(arr)),
                'max':    float(np.max(arr)),
                'range':  float(np.max(arr) - np.min(arr)),
                'q1':     float(np.percentile(arr, 25)),
                'q3':     float(np.percentile(arr, 75)),
                'iqr':    float(np.percentile(arr, 75) - np.percentile(arr, 25)),
                'skewness': float(_skewness(arr)),
                'kurtosis': float(_kurtosis(arr)),
            }

        return {
            'expenses': _stats(expense_arr),
            'income':   _stats(income_arr),
        }

    def category_statistics(self):
        """
        Per-category statistics (count, total, mean, std, min, max).

        Returns:
            dict: {category_name: {stats_dict}}
        """
        df = self.analyzer.get_dataframe()
        if df.empty:
            return {}

        result = {}
        expense_df = df[df['type'] == 'expense']
        for cat, group in expense_df.groupby('category'):
            arr = group['amount'].values.astype(float)
            result[cat] = {
                'count':  int(len(arr)),
                'total':  float(arr.sum()),
                'mean':   float(arr.mean()),
                'median': float(np.median(arr)),
                'std':    float(arr.std()) if len(arr) > 1 else 0.0,
                'min':    float(arr.min()),
                'max':    float(arr.max()),
            }
        return result

    def monthly_stats(self):
        """
        Month-over-month summary with growth rates.

        Returns:
            pd.DataFrame
        """
        monthly = self.analyzer.monthly_summary()
        if monthly.empty:
            return pd.DataFrame()

        monthly = monthly.copy()
        monthly['savings_rate'] = monthly.apply(
            lambda r: (r['savings'] / r['income'] * 100) if r['income'] > 0 else 0,
            axis=1,
        )
        monthly['expense_growth'] = monthly['expenses'].pct_change() * 100
        monthly['income_growth']  = monthly['income'].pct_change() * 100
        return monthly

    def spending_trend(self):
        """
        Determine whether spending is increasing, decreasing, or flat.

        Returns:
            dict: {trend_slope, magnitude, monthly_average, direction_label}
        """
        trend = self.analyzer.spending_trend()
        slope_dir = trend.get('trend_slope', 'flat')
        labels = {
            'increasing': 'Spending is trending UPWARD',
            'decreasing': 'Spending is trending DOWNWARD',
            'flat':       'Spending is relatively FLAT',
        }
        trend['direction_label'] = labels.get(slope_dir, slope_dir)
        return trend

    def percentile_report(self):
        """
        Percentile breakdown (10th, 25th, 50th, 75th, 90th, 95th) for expenses.

        Returns:
            dict: {percentile_label: value}
        """
        arr = self.analyzer.get_expense_array()
        if arr.size == 0:
            return {}
        levels = [10, 25, 50, 75, 90, 95]
        return {f'p{p}': float(np.percentile(arr, p)) for p in levels}

    def volatility_report(self):
        """
        Coefficient of Variation (CV) per category -- higher means more erratic.

        Returns:
            dict: {category: cv_percent}
        """
        cat_stats = self.category_statistics()
        result = {}
        for cat, stats in cat_stats.items():
            if stats['mean'] > 0:
                result[cat] = round((stats['std'] / stats['mean']) * 100, 2)
        return dict(sorted(result.items(), key=lambda x: x[1], reverse=True))

    # ------------------------------------------------------------------
    # Formatted Report
    # ------------------------------------------------------------------

    def get_full_report(self):
        """
        Assemble a human-readable statistical report.

        Returns:
            str: Multi-line formatted report
        """
        lines = []
        sep = '=' * 60
        thin = '-' * 40

        lines.append(f"\n{sep}")
        lines.append("  STATISTICAL ANALYSIS REPORT")
        lines.append(f"  Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
        lines.append(sep)

        # --- Descriptive Stats ---
        stats = self.descriptive_stats()

        for label, key in [('EXPENSE', 'expenses'), ('INCOME', 'income')]:
            s = stats.get(key, {})
            if not s:
                lines.append(f"\n  No {label.lower()} data found.")
                continue
            lines.append(f"\n{label} DESCRIPTIVE STATISTICS (INR)")
            lines.append(thin)
            lines.append(f"  Count:          {s['count']:>12}")
            lines.append(f"  Total:          Rs. {s['sum']:>12,.2f}")
            lines.append(f"  Mean:           Rs. {s['mean']:>12,.2f}")
            lines.append(f"  Median:         Rs. {s['median']:>12,.2f}")
            lines.append(f"  Std Deviation:  Rs. {s['std']:>12,.2f}")
            lines.append(f"  Variance:       Rs. {s['var']:>12,.2f}")
            lines.append(f"  Min:            Rs. {s['min']:>12,.2f}")
            lines.append(f"  Max:            Rs. {s['max']:>12,.2f}")
            lines.append(f"  Range:          Rs. {s['range']:>12,.2f}")
            lines.append(f"  Q1 (25th pct):  Rs. {s['q1']:>12,.2f}")
            lines.append(f"  Q3 (75th pct):  Rs. {s['q3']:>12,.2f}")
            lines.append(f"  IQR:            Rs. {s['iqr']:>12,.2f}")
            lines.append(f"  Skewness:       {s['skewness']:>15.4f}")
            lines.append(f"  Kurtosis:       {s['kurtosis']:>15.4f}")

        # --- Percentile Breakdown ---
        pct = self.percentile_report()
        if pct:
            lines.append(f"\nEXPENSE PERCENTILE BREAKDOWN (INR)")
            lines.append(thin)
            for k, v in pct.items():
                lines.append(f"  {k.upper():.<20} Rs. {v:>12,.2f}")

        # --- Category Stats ---
        cat_stats = self.category_statistics()
        if cat_stats:
            lines.append(f"\nCATEGORY-WISE STATISTICS (INR)")
            lines.append(thin)
            header = f"  {'Category':<20} {'Count':>5} {'Total (Rs.)':>14} {'Mean (Rs.)':>12} {'Std (Rs.)':>12} {'Max (Rs.)':>12}"
            lines.append(header)
            lines.append("  " + "-" * 80)
            for cat, s in sorted(cat_stats.items(), key=lambda x: x[1]['total'], reverse=True):
                lines.append(
                    f"  {cat:<20} {s['count']:>5} "
                    f"Rs.{s['total']:>11,.2f} "
                    f"Rs.{s['mean']:>9,.2f} "
                    f"Rs.{s['std']:>9,.2f} "
                    f"Rs.{s['max']:>9,.2f}"
                )

        # --- Volatility ---
        vol = self.volatility_report()
        if vol:
            lines.append(f"\nSPENDING VOLATILITY (Coefficient of Variation)")
            lines.append(thin)
            lines.append("  Higher = more erratic spending in that category")
            for cat, cv in list(vol.items())[:8]:
                bar = 'X' * min(int(cv / 5), 20)
                lines.append(f"  {cat:<20} {cv:>6.1f}%  {bar}")

        # --- Trend ---
        trend = self.spending_trend()
        lines.append(f"\nSPENDING TREND")
        lines.append(thin)
        lines.append(f"  {trend.get('direction_label','N/A')}")
        lines.append(f"  Monthly average: Rs. {trend.get('monthly_average', 0):,.2f}")
        lines.append(f"  Trend magnitude: Rs. {trend.get('magnitude', 0):,.2f}/month")

        # --- Month-over-Month ---
        monthly = self.monthly_stats()
        if not monthly.empty and 'expense_growth' in monthly.columns:
            lines.append(f"\nMONTH-OVER-MONTH GROWTH (INR)")
            lines.append(thin)
            lines.append(f"  {'Month':<10} {'Income (Rs.)':>14} {'Expenses (Rs.)':>16} {'Savings (Rs.)':>15} {'Sav%':>7} {'Exp growth':>11}")
            lines.append("  " + "-" * 78)
            for _, row in monthly.iterrows():
                exp_growth = f"{row['expense_growth']:+.1f}%" if not pd.isna(row['expense_growth']) else "   N/A"
                lines.append(
                    f"  {str(row['month']):<10} "
                    f"Rs.{row['income']:>11,.0f} "
                    f"Rs.{row['expenses']:>13,.0f} "
                    f"Rs.{row['savings']:>12,.0f} "
                    f"{row['savings_rate']:>6.1f}% "
                    f"{exp_growth:>11}"
                )

        lines.append(f"\n{sep}\n")
        return '\n'.join(lines)


# ------------------------------------------------------------------
# Helper math functions
# ------------------------------------------------------------------

def _skewness(arr):
    n = len(arr)
    if n < 3:
        return 0.0
    mean = np.mean(arr)
    std  = np.std(arr)
    if std == 0:
        return 0.0
    return float(np.mean(((arr - mean) / std) ** 3))


def _kurtosis(arr):
    n = len(arr)
    if n < 4:
        return 0.0
    mean = np.mean(arr)
    std  = np.std(arr)
    if std == 0:
        return 0.0
    return float(np.mean(((arr - mean) / std) ** 4) - 3)  # excess kurtosis
