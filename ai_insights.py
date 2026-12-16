"""
AI Insights Module
Phase 5: Intelligent analysis and recommendations
Detects overspending, suggests improvements, finds anomalies
"""

import numpy as np
import pandas as pd
from analysis import FinancialAnalyzer
from datetime import datetime, timedelta


class AIInsights:
    """Provides AI-based financial insights and recommendations"""
    
    def __init__(self, transaction_manager):
        """
        Initialize AI insights
        
        Args:
            transaction_manager (TransactionManager): Transaction manager instance
        """
        self.tm = transaction_manager
        self.analyzer = FinancialAnalyzer(transaction_manager)
    
    def detect_overspending(self):
        """
        Detect categories where spending exceeds budget recommendations
        Phase 5: AI Detection
        
        Returns:
            list: Overspending findings
        """
        findings = []
        df = self.analyzer.get_dataframe()
        
        if df is None or df.empty:
            return findings
        
        df_copy = df.copy()
        if 'date' not in df_copy.columns or 'type' not in df_copy.columns:
            return findings

        df_copy['date'] = pd.to_datetime(df_copy['date'])
        
        # Analyze recent transactions (last 30 days of dataset)
        max_date = df_copy['date'].max() if not df_copy['date'].empty else datetime.now()
        thirty_days_ago = max_date - timedelta(days=30)
        df_recent = df_copy[df_copy['date'] >= thirty_days_ago]
        if df_recent.empty:
            df_recent = df_copy
        
        expense_df = df_recent[df_recent['type'] == 'expense']
        
        if expense_df.empty:
            return findings
        
        # Calculate category statistics
        for category in expense_df['category'].unique():
            cat_expenses = expense_df[expense_df['category'] == category]['amount'].values
            
            if len(cat_expenses) > 0:
                mean = np.mean(cat_expenses)
                std = np.std(cat_expenses)
                max_exp = np.max(cat_expenses)
                
                # Flag if recent spending is significantly above mean
                if std > 0 and max_exp > mean + 2 * std:
                    overage = max_exp - mean
                    findings.append(
                        f"{category}: Spending spike detected! (Rs. {max_exp:,.2f} vs avg Rs. {mean:,.2f} -> Rs. {overage:,.2f} above average)"
                    )
                
                # Flag if category has high frequency spending
                if len(cat_expenses) >= 4:
                    total_cat_spending = np.sum(cat_expenses)
                    if total_cat_spending > 5000:
                        findings.append(
                            f"{category}: High frequency spending detected ({len(cat_expenses)} transactions). "
                            f"Total: Rs. {total_cat_spending:,.2f}"
                        )
        
        return findings
    
    def suggest_budget_improvements(self):
        """
        Suggest budget optimization strategies
        Phase 5: AI Recommendations
        
        Returns:
            list: Budget improvement suggestions
        """
        suggestions = []
        analyzer = self.analyzer
        
        # Analyze expense patterns
        category_spending = analyzer.category_wise_spending()
        total_expenses = analyzer.total_expenses()
        
        if total_expenses == 0:
            return suggestions
        
        # Suggestion 1: Highest spending category
        if category_spending:
            highest_category = max(category_spending, key=category_spending.get)
            highest_amount = category_spending[highest_category]
            percentage = (highest_amount / total_expenses) * 100
            
            if percentage > 30:
                suggestions.append(
                    f"[TARGET] {highest_category} accounts for {percentage:.1f}% of spending. "
                    f"Consider setting a stricter limit of Rs. {highest_amount * 0.8:,.2f}"
                )
        
        # Suggestion 2: Savings rate
        income = analyzer.total_income()
        savings_percent = (income - total_expenses) / income * 100 if income > 0 else 0
        
        if income > 0:
            if savings_percent < 10:
                suggestions.append(
                    f"[SAVINGS] Current savings rate is {savings_percent:.1f}%. "
                    f"Consider targeting 20% (Rs. {income * 0.2:,.2f}/month)"
                )
            elif savings_percent > 50:
                suggestions.append(
                    f"[EXCELLENT] Excellent savings rate of {savings_percent:.1f}%! Keep it up!"
                )
        
        # Suggestion 3: Average daily spending
        daily_spending = analyzer.daily_spending()
        if not daily_spending.empty:
            avg_daily = np.mean(daily_spending.values)
            daily_budget = analyzer.total_income() / 30 if analyzer.total_income() > 0 else 0
            
            if avg_daily > daily_budget and daily_budget > 0:
                suggestions.append(
                    f"[DAILY] Average daily spending (Rs. {avg_daily:,.2f}) exceeds "
                    f"your daily budget (Rs. {daily_budget:,.2f}). "
                    f"Reduce by Rs. {avg_daily - daily_budget:,.2f}/day"
                )
        
        # Suggestion 4: Expense volatility
        expenses_df = analyzer.get_dataframe()
        expenses = expenses_df[expenses_df['type'] == 'expense']['amount'].values
        if len(expenses) > 1:
            std_exp = np.std(expenses)
            mean_exp = np.mean(expenses)
            
            if mean_exp > 0 and std_exp > mean_exp:
                suggestions.append(
                    f"[VOLATILITY] Your spending is highly variable (Volatility: {std_exp/mean_exp:.2f}). "
                    f"Stabilizing expenses can improve financial planning"
                )
        
        return suggestions
    
    def find_anomalies(self):
        """
        Find unusual transactions that deviate from normal patterns
        Phase 5: Anomaly Detection
        
        Returns:
            list: Anomalous transactions
        """
        anomalies = []
        df = self.analyzer.get_dataframe()
        
        if df.empty:
            return anomalies
        
        expense_df = df[df['type'] == 'expense'].copy()
        
        if expense_df.empty:
            return anomalies
        
        # Use statistical method: flag items > 3 standard deviations
        for category in expense_df['category'].unique():
            cat_data = expense_df[expense_df['category'] == category]['amount'].values
            
            if len(cat_data) > 2:
                mean = np.mean(cat_data)
                std = np.std(cat_data)
                
                for idx, amount in enumerate(cat_data):
                    if std > 0:
                        z_score = abs((amount - mean) / std)
                        
                        if z_score > 2:  # 2 standard deviations
                            anomalies.append(
                                f"{category}: Rs. {amount:,.2f} is unusual "
                                f"(Normal range: Rs. {mean-2*std:,.2f} - Rs. {mean+2*std:,.2f})"
                            )
        
        # Find rarely occurring transactions
        transaction_counts = expense_df['category'].value_counts()
        rare_categories = transaction_counts[transaction_counts == 1].index
        
        for category in rare_categories:
            rare_trans = expense_df[expense_df['category'] == category].iloc[0]
            anomalies.append(
                f"New category detected: {category} (Rs. {rare_trans['amount']:,.2f})"
            )
        
        return anomalies[:5]  # Return top 5 anomalies
    
    def get_smart_recommendations(self):
        """
        Generate comprehensive smart recommendations
        Phase 5: AI Recommendations
        
        Returns:
            list: Smart recommendations
        """
        recommendations = []
        
        category_spending = self.analyzer.category_wise_spending()
        total_expenses = self.analyzer.total_expenses()
        income = self.analyzer.total_income()
        
        if total_expenses == 0 or income == 0:
            return ["Add more transactions to get personalized recommendations"]
        
        # Recommendation 1: Expense-to-Income ratio
        expense_ratio = (total_expenses / income) * 100
        if expense_ratio < 70:
            recommendations.append(
                f"[OK] Your expense-to-income ratio ({expense_ratio:.1f}%) is healthy"
            )
        else:
            recommendations.append(
                f"[WARN] Your expense-to-income ratio ({expense_ratio:.1f}%) is above 70%. "
                f"Consider reducing expenses"
            )
        
        # Recommendation 2: Budget by category (50/30/20 rule adaptation)
        if category_spending:
            sorted_categories = sorted(category_spending.items(), key=lambda x: x[1], reverse=True)
            
            recommendations.append(
                "Category-wise spending breakdown (consider 50/30/20 rule):"
            )
            for category, amount in sorted_categories[:5]:
                percentage = (amount / total_expenses) * 100
                recommendations.append(f"   * {category}: {percentage:.1f}% (Rs. {amount:,.2f})")
        
        # Recommendation 3: Savings goal
        savings = income - total_expenses
        if savings < income * 0.1:
            target_savings = income * 0.2
            current_deficit = target_savings - savings
            recommendations.append(
                f"[TARGET] To reach 20% savings goal, reduce monthly spending by Rs. {current_deficit:,.2f}"
            )
        
        # Recommendation 4: Spending trends
        df = self.analyzer.get_dataframe()
        if len(df) > 7:
            recent_expenses = df[df['type'] == 'expense'].tail(7)['amount'].sum()
            older_expenses = df[df['type'] == 'expense'].iloc[:-7]['amount'].sum()
            
            if len(df[df['type'] == 'expense'].iloc[:-7]) > 0:
                older_avg = older_expenses / len(df[df['type'] == 'expense'].iloc[:-7])
                recent_avg = recent_expenses / 7
                
                if recent_avg > older_avg * 1.2:
                    recommendations.append(
                        f"[TREND] Recent spending is Rs. {recent_avg:,.2f} vs an average of Rs. {older_avg:,.2f} earlier. "
                        f"Reduce non-essential expenses to stay on budget"
                    )

        return recommendations
    
    def predict_financial_health(self):
        """
        Assess overall financial health
        Phase 5: Financial Health Score
        
        Returns:
            dict: Health metrics and score
        """
        score = 0
        details = []
        
        income = self.analyzer.total_income()
        expenses = self.analyzer.total_expenses()
        savings = income - expenses
        
        if income == 0:
            return {'score': 0, 'details': ['No income data available']}
        
        # Savings rate (0-30 points)
        savings_percent = (savings / income) * 100
        if savings_percent >= 20:
            score += 30
            details.append("[OK] Excellent savings rate")
        elif savings_percent >= 10:
            score += 20
            details.append("[OK] Good savings rate")
        elif savings_percent >= 0:
            score += 10
            details.append("[WARN] Low savings rate")
        else:
            details.append("[ALERT] Negative savings (spending more than income)")
        
        # Expense stability (0-25 points)
        expenses_df = self.analyzer.get_dataframe()
        expenses_array = expenses_df[expenses_df['type'] == 'expense']['amount'].values
        if len(expenses_array) > 1:
            std_exp = np.std(expenses_array)
            mean_exp = np.mean(expenses_array)
            
            volatility = std_exp / mean_exp if mean_exp > 0 else 0
            if volatility < 0.5:
                score += 25
                details.append("[OK] Stable spending patterns")
            elif volatility < 1:
                score += 15
                details.append("[WARN] Moderate spending volatility")
            else:
                score += 5
                details.append("[ALERT] High spending volatility")
        
        # Expense-to-income ratio (0-25 points)
        expense_ratio = (expenses / income) * 100
        if expense_ratio < 60:
            score += 25
            details.append("[OK] Conservative spending")
        elif expense_ratio < 80:
            score += 15
            details.append("[OK] Balanced spending")
        elif expense_ratio < 100:
            score += 5
            details.append("[WARN] High spending relative to income")
        
        # Anomalies (0-20 points)
        anomalies = self.find_anomalies()
        if len(anomalies) == 0:
            score += 20
            details.append("[OK] No unusual transactions detected")
        elif len(anomalies) <= 2:
            score += 10
            details.append(f"[WARN] {len(anomalies)} unusual transaction(s) detected")
        
        return {
            'score': min(score, 100),
            'details': details,
            'rating': self._get_rating(score)
        }
    
    @staticmethod
    def _get_rating(score):
        """Convert score to rating"""
        if score >= 80:
            return "Excellent"
        elif score >= 60:
            return "Good"
        elif score >= 40:
            return "Fair"
        else:
            return "Needs Improvement"

    def get_full_report(self):
        """
        Generate a comprehensive, nicely formatted AI Insights Report.
        
        Returns:
            str: Full multi-section report string
        """
        lines = []
        lines.append("=" * 65)
        lines.append("           AI-POWERED FINANCIAL INTELLIGENCE REPORT")
        lines.append("=" * 65)
        
        # 1. Financial Health Score
        health = self.predict_financial_health()
        score = health.get('score', 0)
        rating = health.get('rating', 'N/A')
        bar_filled = int(score / 5)
        score_bar = "[" + "#" * bar_filled + "-" * (20 - bar_filled) + "]"
        
        lines.append("\n[1] FINANCIAL HEALTH SCORECARD")
        lines.append("-" * 65)
        lines.append(f"  Score  : {score}/100  {score_bar}  Rating: {rating}")
        lines.append("  Health Breakdown:")
        for d in health.get('details', []):
            lines.append(f"    * {d}")
        
        # 2. Overspending Detection
        overspending = self.detect_overspending()
        lines.append("\n[2] OVERSPENDING & SPENDING SPIKE DETECTION")
        lines.append("-" * 65)
        if overspending:
            for item in overspending:
                lines.append(f"  [ALERT] {item}")
        else:
            lines.append("  [OK] No critical overspending or spending spikes detected.")
        
        # 3. Budget Optimization Suggestions
        suggestions = self.suggest_budget_improvements()
        lines.append("\n[3] BUDGET OPTIMIZATION SUGGESTIONS")
        lines.append("-" * 65)
        if suggestions:
            for sug in suggestions:
                lines.append(f"  * {sug}")
        else:
            lines.append("  [INFO] No specific budget optimizations needed currently.")
            
        # 4. Anomaly Detection
        anomalies = self.find_anomalies()
        lines.append("\n[4] ANOMALY & OUTLIER DETECTION (Z-Score Analysis)")
        lines.append("-" * 65)
        if anomalies:
            for anom in anomalies:
                lines.append(f"  [ANOMALY] {anom}")
        else:
            lines.append("  [OK] All transactions follow normal statistical distributions.")
            
        # 5. Smart Recommendations
        recs = self.get_smart_recommendations()
        lines.append("\n[5] SMART ACTIONABLE RECOMMENDATIONS")
        lines.append("-" * 65)
        if recs:
            for rec in recs:
                lines.append(f"  * {rec}")
        else:
            lines.append("  [INFO] Add more transactions to receive smart recommendations.")
            
        lines.append("\n" + "=" * 65)
        return "\n".join(lines)


