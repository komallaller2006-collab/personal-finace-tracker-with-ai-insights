import pandas as pd
import numpy as np
from add_transaction import TransactionManager


class FinancialAnalyzer:
    def __init__(self, transaction_manager):
        self.tm = transaction_manager
        self.df = None
        self._load_dataframe()

    def _load_dataframe(self):
        transactions = self.tm.get_all_transactions()
        if transactions:
            self.df = pd.DataFrame(transactions)
            for column in ['type', 'category', 'description']:
                if column in self.df.columns:
                    self.df[column] = self.df[column].fillna('').astype(str)
            self.df['type'] = self.df['type'].str.lower()
            self.df['date'] = pd.to_datetime(self.df['date'])
            self.df['amount'] = pd.to_numeric(self.df['amount'])
            self.df = self.df.sort_values('date')
        else:
            self.df = pd.DataFrame(columns=['date', 'id', 'type', 'amount', 'category', 'description'])

    def get_dataframe(self):
        self._load_dataframe()
        return self.df

    def total_income(self):
        if self.df.empty:
            return 0
        income_df = self.df[self.df['type'] == 'income']
        return income_df['amount'].sum()

    def total_expenses(self):
        if self.df.empty:
            return 0
        expense_df = self.df[self.df['type'] == 'expense']
        return expense_df['amount'].sum()

    def monthly_savings(self):
        return self.total_income() - self.total_expenses()

    def category_wise_spending(self):
        if self.df.empty:
            return {}
        expense_df = self.df[self.df['type'] == 'expense']
        category_spending = expense_df.groupby('category')['amount'].sum().to_dict()
        return category_spending

    def daily_spending(self):
        if self.df.empty:
            return pd.Series(dtype=float)
        expense_df = self.df[self.df['type'] == 'expense']
        daily_spending = expense_df.groupby(expense_df['date'].dt.date)['amount'].sum()
        daily_spending.index = pd.to_datetime(daily_spending.index)
        return daily_spending

    def highest_expense(self):
        if self.df.empty:
            return 0
        expense_df = self.df[self.df['type'] == 'expense']
        return expense_df['amount'].max() if not expense_df.empty else 0

    def average_expense(self):
        if self.df.empty:
            return 0
        expense_df = self.df[self.df['type'] == 'expense']
        return expense_df['amount'].mean() if not expense_df.empty else 0

    def monthly_summary(self):
        if self.df.empty:
            return pd.DataFrame(columns=['month', 'income', 'expenses', 'savings'])
        self.df['month'] = self.df['date'].dt.to_period('M')
        monthly_summary = self.df.groupby('month').apply(lambda x: pd.Series({
            'income': x[x['type'] == 'income']['amount'].sum(),
            'expenses': x[x['type'] == 'expense']['amount'].sum(),
            'savings': x[x['type'] == 'income']['amount'].sum() - x[x['type'] == 'expense']['amount'].sum()
        })).reset_index()
        return monthly_summary.rename(columns={'month': 'month'})

    def daily_summary(self):
        if self.df.empty:
            return pd.DataFrame(columns=['date', 'expenses'])
        expense_df = self.df[self.df['type'] == 'expense'].copy()
        if expense_df.empty:
            return pd.DataFrame(columns=['date', 'expenses'])
        expense_df['date'] = expense_df['date'].dt.floor('D')
        daily_summary = expense_df.groupby('date')['amount'].sum().reset_index(name='expenses')
        return daily_summary

    def get_expense_array(self):
        if self.df.empty:
            return np.array([])
        expense_df = self.df[self.df['type'] == 'expense']
        return expense_df['amount'].values.astype(float)

    def get_income_array(self):
        if self.df.empty:
            return np.array([])
        income_df = self.df[self.df['type'] == 'income']
        return income_df['amount'].values.astype(float)

    def mean_expense(self):
        expense_array = self.get_expense_array()
        return np.mean(expense_array) if expense_array.size > 0 else 0

    def median_expense(self):
        expense_array = self.get_expense_array()
        return np.median(expense_array) if expense_array.size > 0 else 0

    def std_dev_expense(self):
        expense_array = self.get_expense_array()
        return np.std(expense_array) if expense_array.size > 0 else 0

    def min_expense(self):
        expense_array = self.get_expense_array()
        return np.min(expense_array) if expense_array.size > 0 else 0

    def max_expense(self):
        expense_array = self.get_expense_array()
        return np.max(expense_array) if expense_array.size > 0 else 0

    def mean_income(self):
        income_array = self.get_income_array()
        return np.mean(income_array) if income_array.size > 0 else 0

    def variance_income(self):
        income_array = self.get_income_array()
        return np.var(income_array) if income_array.size > 0 else 0

    def savings_percentage(self):
        total_income = self.total_income()
        total_expenses = self.total_expenses()
        if total_income == 0:
            return 0
        return ((total_income - total_expenses) / total_income) * 100

    def expense_distribution(self):
        expenses = self.df[self.df['type'] == 'expense']
        if len(expenses) == 0:
            return {}
        q1, q2, q3 = np.percentile(expenses['amount'], [25, 50, 75])
        return {
            'q1': float(q1),
            'median': float(q2),
            'q3': float(q3),
            'iqr': float(q3 - q1)
        }

    def spending_trend(self):
        if self.df.empty:
            return {}
        df_copy = self.df.copy()
        df_copy['month'] = df_copy['date'].dt.to_period('M')
        monthly_expenses = df_copy[df_copy['type'] == 'expense'].groupby('month')['amount'].sum()

        if len(monthly_expenses) < 2:
            return {
                'trend_slope': 'flat',
                'magnitude': 0,
                'monthly_average': float(monthly_expenses.mean()) if len(monthly_expenses) else 0
            }

        x = np.arange(len(monthly_expenses))
        y = monthly_expenses.values.astype(float)
        slope, _ = np.polyfit(x, y, 1)
        direction = 'increasing' if slope > 0 else 'decreasing' if slope < 0 else 'flat'
        return {
            'trend_slope': direction,
            'magnitude': abs(float(slope)),
            'monthly_average': float(monthly_expenses.mean())
        }
    def budget_calculations(self):
        expenses=self.get_expense_array()
        if len(expenses)==0:
            return{}
        mean_expense=np.mean(expenses)
        std_dev_expense=np.std(expenses)
        return{
            'mean':float(mean_expense),
            'conservative':float(mean_expense+std_dev_expense),
            'moderate':float(mean_expense+0.5*std_dev_expense),
            'aggressive':float(mean_expense-0.5*std_dev_expense)
        }
        