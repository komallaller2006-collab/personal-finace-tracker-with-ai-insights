import sys
import os
from datetime import datetime

# Configure standard streams for cross-platform compatibility
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

from add_transaction import TransactionManager
from analysis import FinancialAnalyzer
from charts import DashboardGenerator
from ai_insights import AIInsights
from prediction import ExpensePredictor
from statistical_analysis import StatisticalAnalysis
from budget_management import BudgetManager
import utils

def print_menu():
    """Display menu options"""
    print("\n"+"="*60)
    print("personal finance tracker with AI INSIGHTS")
    print("="*60)
    print("\n[1]Add Transaction")
    print("[2]View Transaction")
    print("[3]Financial Analysis(Phase 2)")
    print("[4]Statistical Analysis(Phase 3)")
    print("[5] View Dashboard(Phase 4)")
    print("[6]AI Insights(Phase 5)")
    print("[7]Expense Prediction")
    print("[8]Export Report")
    print("[9]Budget Management")
    print("[0]Exit")
def add_transaction_menu(tm):
    """Handle adding new transaction"""
    print("\n---Add Transaction")
    try:
        date=input("Date(YYYY-MM-DD)[Enter for today]:").strip() or datetime.now().strftime("%Y-%m-%d")
        trans_type=input("Type(income/expense)").strip().capitalize()
        if trans_type not in ["Income","Expense"]:
            print("Invalid type") 
            return
        category=input("Category(e.g salary,food, travel)").strip()
        amount=float(input("Amount").strip())
        description=input("Description:").strip()
        if tm.add_transaction(date,trans_type,category, amount, description):
            print("hurray!!transactions had been added successfully")
        else:
            print("Oops! there is error in addding transaction")
    except ValueError:
        print("Invalid input. Please check your entries.")
        
def view_transactions_menu(tm):
    """Display the transactions applying filter options"""
    print("\n---View Transaction---")
    print("[1]All Transactions")
    print("[2]Filter by Category")
    print("[3]Filter by the given data range")
    print("[4]Filter by Type(Income/Expense)")
    choice=input("select Option").strip()
    try:
        if choice=="1":
            transactions=tm.get_all_transactions()
        elif choice=="2":
            category=input("Enter category").strip()
            transactions=tm.filter_by_category(category)
        elif choice=="3":
            start_date=input("Start date(YYYY-MM-DD):").strip()
            end_date=input("End date(YYYY-MM-DD):").strip()
            transactions=tm.filter_by_date_range(start_date,end_date)
        elif choice=="4":
            trans_type=input("Type(Income/Expense):").strip().capitalize()
            transactions=tm.filter_by_type(trans_type)
        else:
            print("invalid choice")
            return
    except Exception as e:
        print(f"Error:{e}")
        return
    
    if transactions:
        print(utils.format_transactions_table(transactions))
    else:
        print("No transactions found")
def financial_analysis_menu(fa):
    """Phase 2: pandas-based analysis"""
    print("\n----financial analysis(phase 2)----")
    df=fa.get_dataframe()
    if df.empty:
        print("No transactions to analyze")
        return
    print(f"\n FINANCIAL SUMMARY (INR)")
    print(f"total income    : Rs. {fa.total_income():>12,.2f}")
    print(f"total expenses  : Rs. {fa.total_expenses():>12,.2f}")
    print(f"monthly savings : Rs. {fa.monthly_savings():>12,.2f}")
    print(f"average expense : Rs. {fa.average_expense():>12,.2f}")
    print(f"highest expense : Rs. {fa.highest_expense():>12,.2f}")
    print("\nCategory-wise Spending")
    print("-" * 45)
    category_spending=fa.category_wise_spending()
    for cat, amount in category_spending.items():
        print(f"  {cat:.<25} Rs. {amount:>12,.2f}")


def statistical_analysis_menu(tm):
    """Phase 3: Statistical Analysis"""
    sa = StatisticalAnalysis(tm)
    print("\n---Statistical Analysis (Phase 3)---")
    print("[1] Full Statistical Report")
    print("[2] Descriptive Statistics")
    print("[3] Category-wise Statistics")
    print("[4] Spending Volatility")
    print("[5] Expense Percentile Breakdown")
    print("[6] Spending Trend")
    print("[7] Month-over-Month Summary")
    choice = input("Select option: ").strip()

    if choice == "1":
        print(sa.get_full_report())
    elif choice == "2":
        stats = sa.descriptive_stats()
        for label, key in [("Expenses", "expenses"), ("Income", "income")]:
            s = stats.get(key, {})
            if not s:
                print(f"\nNo {label.lower()} data.")
                continue
            print(f"\n{label} Stats (INR)")
            print("-" * 40)
            for k, v in s.items():
                print(f"  {k:<15} {v:>15,.4f}")
    elif choice == "3":
        cat_stats = sa.category_statistics()
        if not cat_stats:
            print("No expense data found.")
            return
        print(f"\n  {'Category':<20} {'Count':>5} {'Total (Rs.)':>14} {'Mean (Rs.)':>12} {'Std (Rs.)':>12}")
        print("  " + "-" * 70)
        for cat, s in sorted(cat_stats.items(), key=lambda x: x[1]['total'], reverse=True):
            print(f"  {cat:<20} {s['count']:>5} Rs.{s['total']:>11,.2f} Rs.{s['mean']:>9,.2f} Rs.{s['std']:>9,.2f}")
    elif choice == "4":
        vol = sa.volatility_report()
        if not vol:
            print("Not enough data for volatility analysis.")
            return
        print("\nSpending Volatility (Coefficient of Variation - higher = more erratic)")
        print("-" * 40)
        for cat, cv in vol.items():
            bar = 'X' * min(int(cv / 5), 20)
            print(f"  {cat:<20} {cv:>6.1f}%  {bar}")
    elif choice == "5":
        pct = sa.percentile_report()
        if not pct:
            print("No expense data for percentile analysis.")
            return
        print("\nExpense Percentile Breakdown (INR)")
        print("-" * 40)
        for k, v in pct.items():
            print(f"  {k.upper():.<20} Rs. {v:>12,.2f}")
    elif choice == "6":
        trend = sa.spending_trend()
        print("\nSpending Trend")
        print("-" * 40)
        print(f"  {trend.get('direction_label', 'N/A')}")
        print(f"  Monthly average : Rs. {trend.get('monthly_average', 0):,.2f}")
        print(f"  Trend magnitude : Rs. {trend.get('magnitude', 0):,.2f}/month")
    elif choice == "7":
        import pandas as pd
        monthly = sa.monthly_stats()
        if monthly.empty:
            print("No monthly data available.")
            return
        print(f"\n  {'Month':<10} {'Income (Rs.)':>14} {'Expenses (Rs.)':>16} {'Savings (Rs.)':>15} {'Sav%':>7} {'Exp Chg':>9}")
        print("  " + "-" * 75)
        for _, row in monthly.iterrows():
            exp_g = f"{row['expense_growth']:+.1f}%" if not pd.isna(row['expense_growth']) else "  N/A"
            print(
                f"  {str(row['month']):<10} "
                f"Rs.{row['income']:>11,.0f} "
                f"Rs.{row['expenses']:>13,.0f} "
                f"Rs.{row['savings']:>12,.0f} "
                f"{row['savings_rate']:>6.1f}% "
                f"{exp_g:>9}"
            )
    else:
        print("Invalid choice.")


def budget_management_menu(tm):
    """Phase 9: Budget Management"""
    bm = BudgetManager(tm)
    while True:
        print("\n---Budget Management---")
        print("[1] View Budget Status (this month)")
        print("[2] Set / Update a Budget")
        print("[3] Delete a Budget")
        print("[4] View All Budgets")
        print("[5] Get Budget Recommendations")
        print("[6] Full Budget Report")
        print("[0] Back")
        choice = input("Select option: ").strip()

        if choice == "0":
            break
        elif choice == "1":
            statuses = bm.budget_status()
            if not statuses:
                print("No data found. Add some transactions and budgets first.")
                continue
            print(f"\n  {'Category':<20} {'Budget (Rs.)':>14} {'Spent (Rs.)':>14} {'Used%':>7}  Status")
            print("  " + "-" * 68)
            for s in statuses:
                bstr = f"Rs.{s['budget']:>10,.2f}" if s['budget'] is not None else "       N/A"
                pstr = f"{s['pct_used']:>6.1f}%" if s['pct_used'] is not None else "   N/A"
                print(f"  {s['category']:<20} {bstr} Rs.{s['spent']:>10,.2f} {pstr}  {s['status']}")
        elif choice == "2":
            category = input("Category name (e.g. Groceries, Rent, Fuel): ").strip()
            try:
                amount = float(input("Monthly budget amount in INR (Rs.): ").strip())
                if bm.set_budget(category, amount):
                    print(f"Budget set: {category.capitalize()} = Rs. {amount:,.2f}/month")
                else:
                    print("Failed to set budget.")
            except ValueError:
                print("Invalid amount.")
        elif choice == "3":
            category = input("Category to remove: ").strip()
            if bm.delete_budget(category):
                print(f"Budget for '{category.capitalize()}' removed.")
            else:
                print("Category not found.")
        elif choice == "4":
            budgets = bm.get_budgets()
            if not budgets:
                print("No budgets set yet.")
                continue
            print("\nCurrent Budgets (INR)")
            print("-" * 35)
            for cat, amt in sorted(budgets.items()):
                print(f"  {cat:<20} Rs. {amt:>10,.2f}/month")
        elif choice == "5":
            recs = bm.recommend_budgets()
            if not recs:
                print("Not enough data for recommendations (need 90+ days of history).")
                continue
            print("\nRecommended Budgets (last 90-day avg + 10% buffer)")
            print("-" * 45)
            for cat, amt in sorted(recs.items(), key=lambda x: x[1], reverse=True):
                print(f"  {cat:<20} Rs. {amt:>10,.2f}/month")
            apply = input("\nApply all recommendations? (y/n): ").strip().lower()
            if apply == 'y':
                for cat, amt in recs.items():
                    bm.set_budget(cat, amt)
                print("Recommendations applied.")
        elif choice == "6":
            print(bm.get_summary_report())
        else:
            print("Invalid choice.")


def ai_insights_menu(tm):
    """Phase 5: AI Insights & Intelligence"""
    ai = AIInsights(tm)
    print("\n--- AI Insights & Intelligence (Phase 5) ---")
    print("[1] Full AI Intelligence Report")
    print("[2] Financial Health Scorecard & Breakdown")
    print("[3] Detect Overspending & Spending Spikes")
    print("[4] Budget Optimization Suggestions")
    print("[5] Anomaly & Outlier Detection (Z-Score)")
    print("[6] Smart Recommendations")
    print("[0] Back to Main Menu")
    
    choice = input("\nEnter your choice: ").strip()
    
    if choice == "0":
        return
    elif choice == "1":
        print("\n" + ai.get_full_report())
    elif choice == "2":
        health = ai.predict_financial_health()
        score = health.get('score', 0)
        rating = health.get('rating', 'N/A')
        bar_filled = int(score / 5)
        score_bar = "[" + "#" * bar_filled + "-" * (20 - bar_filled) + "]"
        print(f"\nFinancial Health Score : {score}/100  {score_bar}")
        print(f"Overall Rating         : {rating}")
        print("\nHealth Breakdown:")
        for detail in health.get('details', []):
            print(f"  * {detail}")
    elif choice == "3":
        overspending = ai.detect_overspending()
        print("\nOverspending & Spending Spikes")
        print("-" * 50)
        if overspending:
            for item in overspending:
                print(f"  [ALERT] {item}")
        else:
            print("  [OK] No critical overspending or spending spikes detected.")
    elif choice == "4":
        suggestions = ai.suggest_budget_improvements()
        print("\nBudget Optimization Suggestions")
        print("-" * 50)
        if suggestions:
            for sug in suggestions:
                print(f"  * {sug}")
        else:
            print("  [INFO] No specific budget optimizations needed.")
    elif choice == "5":
        anomalies = ai.find_anomalies()
        print("\nAnomaly & Outlier Detection (Z-Score Analysis)")
        print("-" * 50)
        if anomalies:
            for anom in anomalies:
                print(f"  [ANOMALY] {anom}")
        else:
            print("  [OK] All transactions follow normal statistical distributions.")
    elif choice == "6":
        recs = ai.get_smart_recommendations()
        print("\nSmart Recommendations")
        print("-" * 50)
        for rec in recs:
            print(f"  * {rec}")
    else:
        print("Invalid choice.")


def expense_prediction_menu(tm):
    """Expense Prediction (Machine Learning)"""
    ep = ExpensePredictor(tm)
    print("\n--- Expense Prediction (Machine Learning) ---")
    print("[1] Predict Next Month's Total Expense")
    print("[2] 3-Month Expense Forecast")
    print("[3] 6-Month Expense Forecast")
    print("[4] Estimate Daily Budget Allowance")
    print("[5] ML Prediction Summary")
    print("[0] Back to Main Menu")
    
    choice = input("\nEnter your choice: ").strip()
    
    if choice == "0":
        return
    elif choice == "1":
        pred = ep.predict_next_month_expense()
        print(f"\nPredicted Next Month Total Expense: Rs. {pred:,.2f}")
    elif choice == "2":
        fc = ep.forecast(months_ahead=3)
        print("\n3-Month Expense Forecast (INR)")
        print("-" * 40)
        for _, row in fc.iterrows():
            print(f"  {str(row['month']):<15} Rs. {row['predicted_expense']:>12,.2f}")
    elif choice == "3":
        fc = ep.forecast(months_ahead=6)
        print("\n6-Month Expense Forecast (INR)")
        print("-" * 40)
        for _, row in fc.iterrows():
            print(f"  {str(row['month']):<15} Rs. {row['predicted_expense']:>12,.2f}")
    elif choice == "4":
        budget = ep.estimate_daily_budget()
        print(f"\nEstimated Daily Budget Allowance: Rs. {budget:,.2f}/day")
    elif choice == "5":
        summary = ep.get_summary()
        print("\nMachine Learning Prediction Summary (INR)")
        print("-" * 50)
        print(f"  Months Analyzed         : {summary.get('months_analyzed', 0)}")
        print(f"  Avg Monthly Expense     : Rs. {summary.get('average_monthly_expense', 0.0):>12,.2f}")
        print(f"  Next Month Forecast     : Rs. {summary.get('next_month_prediction', 0.0):>12,.2f}")
        print(f"  Sustainable Daily Budget: Rs. {summary.get('daily_budget', 0.0):>12,.2f}/day")
    else:
        print("Invalid choice.")


def main():
    """Main application loop"""
    tm = TransactionManager()
    
    while True:
        print_menu()
        choice = input("\nEnter your choice: ").strip()
        
        if choice == "0":
            print("Thank you for using Personal Finance Tracker!")
            break
        elif choice == "1":
            add_transaction_menu(tm)
        elif choice == "2":
            view_transactions_menu(tm)
        elif choice == "3":
            fa = FinancialAnalyzer(tm)
            financial_analysis_menu(fa)
        elif choice == "4":
            statistical_analysis_menu(tm)
        elif choice == "5":
            print("\n---Dashboard (Charts)---")
            print("[1] Expense Distribution Pie Chart")
            print("[2] Monthly Income vs Expenses Bar Chart")
            print("[3] Income vs Expenses Line Chart")
            print("[4] Savings Trend Chart")
            print("[5] Spending Statistics Box Plot")
            print("[6] Daily Spending Line Chart")
            print("[7] Generate ALL Charts")
            dash_choice = input("Select chart: ").strip()
            try:
                dg = DashboardGenerator(tm)
                if dash_choice == "1":
                    dg.expense_distribution_piechart()
                elif dash_choice == "2":
                    dg.monthly_expenses_bar()
                elif dash_choice == "3":
                    dg.income_vs_expenses_line()
                elif dash_choice == "4":
                    dg.savings_trend_Area()
                elif dash_choice == "5":
                    dg.spending_statistics_box()
                elif dash_choice == "6":
                    dg.daily_spending_line()
                elif dash_choice == "7":
                    dg.generate_all_charts()
                else:
                    print("Invalid choice.")
            except Exception as e:
                print(f"Error generating chart: {e}")
        elif choice == "6":
            ai_insights_menu(tm)
        elif choice == "7":
            expense_prediction_menu(tm)
        elif choice == "8":
            print("\n[Export Report]")
            try:
                export_path = input("Enter export path (default: ../reports/export.csv): ").strip() or "../reports/export.csv"
                tm.export_to_csv(export_path)
                print(f"Report exported to {export_path}")
            except Exception as e:
                print(f"Error exporting: {e}")
        elif choice == "9":
            budget_management_menu(tm)
        else:
            print("Invalid choice. Please try again.")


if __name__ == "__main__":
    main()
