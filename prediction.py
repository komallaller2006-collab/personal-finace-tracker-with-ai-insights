import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from datetime import datetime, timedelta


class FinancialAnalyzer:
    """Small helper that turns raw transactions into monthly expense signals."""

    def __init__(self, transaction_manager):
        self.tm = transaction_manager

    def get_transaction_frame(self):
        """Return a normalized DataFrame of transactions."""
        if self.tm is None:
            return pd.DataFrame(columns=["date", "amount", "category", "type"])

        txns = self.tm.get_transactions() if hasattr(self.tm, "get_transactions") else self.tm
        if isinstance(txns, pd.DataFrame):
            df = txns.copy()
        else:
            df = pd.DataFrame(txns)

        if df.empty:
            return pd.DataFrame(columns=["date", "amount", "category", "type"])

        if "date" not in df.columns:
            df["date"] = pd.to_datetime(df.index)
        df["date"] = pd.to_datetime(df["date"])

        if "amount" not in df.columns:
            df["amount"] = 0.0
        if "category" not in df.columns:
            df["category"] = "uncategorized"
        if "type" not in df.columns:
            df["type"] = "expense"

        df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0.0)
        return df

    def get_monthly_expense_series(self):
        """Aggregate expense totals by month."""
        df = self.get_transaction_frame()
        if df.empty:
            return pd.Series(dtype=float)

        expenses = df[df["type"].astype(str).str.lower().isin(["expense", "debit", "withdrawal"])]
        if expenses.empty:
            return pd.Series(dtype=float)

        monthly = expenses.assign(month=expenses["date"].dt.to_period("M")).groupby("month")["amount"].sum()
        return monthly.sort_index()


class ExpensePredictor:
    def __init__(self, transaction_manager):
        self.tm = transaction_manager
        self.analyzer = FinancialAnalyzer(transaction_manager)
        self._scaler = StandardScaler()
        self._linear_model = LinearRegression()
        self._random_forest_model = RandomForestRegressor(n_estimators=200, random_state=42)
        self._trained = False

    def _prepare_training_data(self, months_back=12):
        """Build a small monthly time series dataset for supervised learning."""
        series = self.analyzer.get_monthly_expense_series()
        if series.empty:
            return pd.DataFrame({"month_index": [], "expense": []}), pd.Series(dtype=float)

        history = series.sort_index().tail(months_back)
        if len(history) < 2:
            history = series.sort_index()

        monthly_index = np.arange(len(history))
        data = pd.DataFrame({
            "month_index": monthly_index,
            "expense": history.to_numpy(dtype=float),
        })
        return data, history

    def fit_model(self, months_back=12):
        """Train the forecasting models on the recent expense history."""
        data, history = self._prepare_training_data(months_back=months_back)
        if data.empty:
            self._trained = False
            return None

        X = data[["month_index"]].values
        y = data["expense"].values

        self._scaler.fit(X)
        X_scaled = self._scaler.transform(X)

        self._linear_model.fit(X_scaled, y)
        self._random_forest_model.fit(X_scaled, y)
        self._trained = True
        return history

    def predict(self, months_ahead=1, months_back=12):
        """Predict future monthly total expense(s). Returns a float or a list of floats."""
        if not self._trained:
            self.fit_model(months_back=months_back)

        series = self.analyzer.get_monthly_expense_series()
        if series.empty:
            return [0.0] * months_ahead if months_ahead > 1 else 0.0

        history = series.sort_index().tail(months_back)
        if len(history) < 2:
            history = series.sort_index()

        last_index = len(history) - 1
        future = []
        for offset in range(1, months_ahead + 1):
            month_index = last_index + offset
            X = self._scaler.transform(np.array([[month_index]], dtype=float))
            linear_pred = float(self._linear_model.predict(X)[0])
            rf_pred = float(self._random_forest_model.predict(X)[0])
            blended = max(0.0, (linear_pred + rf_pred) / 2.0)
            future.append(blended)

        return future if months_ahead > 1 else future[0]

    def predict_next_month_expense(self):
        """Convenience wrapper for the next month."""
        return self.predict(months_ahead=1)

    def forecast(self, months_ahead=3, months_back=12):
        """Return a compact forecast table for the next few months."""
        if not self._trained:
            self.fit_model(months_back=months_back)

        series = self.analyzer.get_monthly_expense_series()
        if series.empty:
            base_date = pd.Timestamp(datetime.now().date()).to_period("M")
            predictions = pd.DataFrame({
                "month": [base_date + i for i in range(1, months_ahead + 1)],
                "predicted_expense": [0.0] * months_ahead,
            })
            return predictions

        history = series.sort_index().tail(months_back)
        last_date = history.index[-1]
        forecast_values = self.predict(months_ahead=months_ahead, months_back=months_back)
        if not isinstance(forecast_values, list):
            forecast_values = [forecast_values]

        forecast_df = pd.DataFrame({
            "month": [last_date + i for i in range(1, len(forecast_values) + 1)],
            "predicted_expense": forecast_values,
        })
        forecast_df["month"] = pd.PeriodIndex(forecast_df["month"], freq="M")
        return forecast_df

    def estimate_daily_budget(self, days=30):
        """Estimate a sustainable daily spending budget using recent average expenses."""
        series = self.analyzer.get_monthly_expense_series()
        if series.empty:
            return 0.0

        avg_monthly = float(series.mean())
        return max(0.0, avg_monthly / max(days, 1))

    def get_summary(self):
        """Return a text-friendly summary of current spending trends."""
        series = self.analyzer.get_monthly_expense_series()
        if series.empty:
            return {
                "months_analyzed": 0,
                "average_monthly_expense": 0.0,
                "next_month_prediction": 0.0,
                "daily_budget": 0.0,
            }

        avg_monthly = float(series.mean())
        next_month_prediction = float(self.predict_next_month_expense())
        return {
            "months_analyzed": len(series),
            "average_monthly_expense": avg_monthly,
            "next_month_prediction": next_month_prediction,
            "daily_budget": self.estimate_daily_budget(),
        }