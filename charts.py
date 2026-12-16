import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
import os
from datetime import datetime
from analysis import FinancialAnalyzer
class DashboardGenerator:
    def __init__(self,transaction_manager):
        self.tm=transaction_manager
        self.analyzer=FinancialAnalyzer(transaction_manager)
        self.output_dir="../reports"
        os.makedirs(self.output_dir,exist_ok=True)
        # Apply a clean style, fall back gracefully if not available
        try:
            plt.style.use('seaborn-v0_8-darkgrid')
        except OSError:
            try:
                plt.style.use('seaborn-darkgrid')
            except OSError:
                pass  # use matplotlib default
    def _save_figure(self,filename):
        filepath=os.path.join(self.output_dir,filename)
        plt.savefig(filepath,dpi=300,bbox_inches='tight')
        print(f"Chart saved: {filepath}")
        plt.show()   # display the chart on screen
        plt.close()
    def expense_distribution_piechart(self):
        try:
            category_spending=self.analyzer.category_wise_spending()
            if not category_spending:
                print("no expenses data is availabe")
                return
            plt.figure(figsize=(10,8))
            colors=plt.cm.Set3(range(len(category_spending)))
            # pyrefly: ignore [unexpected-keyword]
            wedges,texts,autotexts=plt.pie(category_spending.values(),label=category_spending.keys(),autopct='%1.1f%%',colors=colors,startangle=90)
            for autotext in autotexts:
                autotext.set_color('red')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(12)
            for text in texts:
                text.set_fontsize(11)
            plt.title('Expense distribution by category',fontsize=16,fontweight='bold',pad=20)
            plt.tight_layout()
            self._save_figure('01_expense_distribution_pie.png')
        except Exception as e:
            print(f"error in generation of pie chart:{e}")
    def monthly_expenses_bar(self):
        try:
            df=self.analyzer.get_dataframe()
            if df.empty:
                print("no data available")
                return
            monthly_summary=self.analyzer.monthly_summary()
            if monthly_summary.empty:
                print(" No monthly data available")
                return
            fig,ax=plt.subplots(figsize=(12,6))
            months=[str(m)for m in monthly_summary['month']]
            x=range(len(months))
            width=0.35
            bars1=ax.bar([i-width/2 for i in x], monthly_summary['income'],width,label='Income',color="#e74c3c",alpha=0.8)
            bars2=ax.bar([i+width/2 for i in x],monthly_summary['expenses'],width,label='Expenses',color='#2ecc71',alpha=0.8)
            ax.set_xlabel('Month',fontsize=12,fontweight='bold')
            ax.set_ylabel('Amount (INR)',fontsize=12,fontweight='bold')
            ax.set_title('Monthly Income vs Expenses',fontsize=14,fontweight='bold',pad=20)
            ax.set_xticks(x)
            ax.set_xticklabels(months,rotation=45,ha='right')
            ax.legend(fontsize=10)
            ax.grid(axis='y',linestyle='--',alpha=0.7)
            for bars in [bars1,bars2]:
                for bar in bars:
                    height=bar.get_height()
                    if height>0:
                        ax.text(bar.get_x()+bar.get_width()/2,height,f'Rs.{height:,.0f}',ha='center',va='bottom',fontsize=8,fontweight='bold')
            plt.tight_layout()
            self._save_figure('02_monthly_expenses_bar.png')
        except Exception as e:
            print(f"error in generation of bar chart:{e}")
    def income_vs_expenses_line(self):
        try:
            df=self.analyzer.get_dataframe()
            if df.empty:
                print("No data available")
                return
            monthly_summary=self.analyzer.monthly_summary()
            if monthly_summary.empty:
                print("No monthly data available")
                return
            fig,ax=plt.subplots(figsize=(12,6))
            months=[str(m)for m in monthly_summary['month']]
            x=range(len(months))
            ax.plot(x,monthly_summary['income'],marker='o',label='Income',color='#3498db',linewidth=2)
            ax.plot(x,monthly_summary['expenses'],marker='o',label='Expenses',color='#e67e22',linewidth=2)
            ax.fill_between(x,monthly_summary['income'],monthly_summary['expenses'],where=monthly_summary['income']>monthly_summary['expenses'],interpolate=True,color='green',alpha=0.2,label='Savings')
            ax.set_xlabel('Month',fontsize=12,fontweight='bold')
            ax.set_ylabel('Amount (INR)',fontsize=12,fontweight='bold')
            ax.set_title('Income vs Expenses Over Time',fontsize=14,fontweight='bold',pad=20)
            ax.set_xticks(x)
            ax.set_xticklabels(months,rotation=45,ha='right')
            ax.legend(fontsize=10)
            ax.grid(True,alpha=0.3)
            plt.tight_layout()
            self._save_figure('03_income_vs_expenses_line.png')
        except Exception as e:
            print(f"error in generation of line chart:{e}")
    def savings_trend_Area(self):
        try:
            monthly_summary=self.analyzer.monthly_summary()
            if monthly_summary.empty:
                print("No monthly data available")
                return
            fig,ax=plt.subplots(figsize=(12,6))
            months=[str(m)for m in monthly_summary['month']]
            x=range(len(months))
            monthly_savings = monthly_summary['income'] - monthly_summary['expenses']
            colors=['#2ecc71' if s>0 else '#e74c3c' for s in monthly_savings]
            ax.bar(x,monthly_savings, color=colors, alpha=0.7,label='monthly savings')
            ax.axhline(0,color='black',linewidth=1,linestyle='--')
            ax.set_xlabel('Month',fontsize=12,fontweight='bold')
            ax.set_ylabel('Savings (INR)',fontsize=12,fontweight='bold')
            ax.set_title('Savings Trend Over Time',fontsize=14,fontweight='bold',pad=20)
            ax.set_xticks(x)
            ax.set_xticklabels(months,rotation=45,ha='right')
            ax.legend(fontsize=10)
            ax.grid(True,alpha=0.3)
            for i,val in enumerate(monthly_savings):
                if val!=0:
                    ax.text(i,val,f'Rs.{val:,.0f}',ha='center',va='bottom' if val>0 else 'top',fontsize=8,fontweight='bold')
            plt.tight_layout()
            self._save_figure('04_savings_trend_area.png')
        except Exception as e:
            print(f"error in generation of area chart:{e}") 
    def spending_statistics_box(self):
        try:
            df=self.analyzer.get_dataframe()
            if df.empty:
                print("No data available")
                return
            expense_df=df[df['type']=='expense']
            if expense_df.empty:
                print("No expense data available")
                return
            fig,ax=plt.subplots(figsize=(10,6))
            categories=expense_df['category'].unique()
            data_by_category=[expense_df[expense_df['category']==cat]['amount']for cat in categories]
            # pyrefly: ignore [unexpected-keyword]
            bp=ax.boxplot(data_by_category,patch_artist=True,labels=categories)
            for patch in bp['boxes']:
                patch.set_facecolor('#3498db')
                patch.set_alpha(0.7)    
            ax.set_xlabel('Category',fontsize=12,fontweight='bold')
            ax.set_ylabel('Amount (INR)',fontsize=12,fontweight='bold')
            ax.set_title('Spending Statistics by Category',fontsize=14,fontweight='bold',pad=20)    
            ax.grid(axis='y',alpha=0.7)
            plt.xticks(rotation=45,ha='right')
            plt.tight_layout()
            self._save_figure('05_spending_statistics_box.png') 
        except Exception as e:
            print(f"error in generation of box plot:{e}")
    def daily_spending_line(self):
        try:
            df=self.analyzer.get_dataframe()
            if df.empty:
                print("No data available")
                return
            daily_summary=self.analyzer.daily_summary()
            if daily_summary.empty:
                print("No daily data available")
                return
            fig,ax=plt.subplots(figsize=(12,6))
            ax.plot(daily_summary['date'],daily_summary['expenses'],marker='o',label='Daily Expenses',color='#e74c3c',linewidth=2)
            ax.set_xlabel('Date',fontsize=12,fontweight='bold')
            ax.set_ylabel('Amount (INR)',fontsize=12,fontweight='bold')
            ax.set_title('Daily Spending Trend',fontsize=14,fontweight='bold',pad=20)
            ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y-%m-%d'))
            plt.xticks(rotation=45,ha='right')
            ax.legend(fontsize=10)
            ax.grid(True,alpha=0.3)
            plt.tight_layout()
            self._save_figure('06_daily_spending_line.png')
        except Exception as e:
            print(f"error in generation of daily spending line chart:{e}")
    def generate_all_charts(self):
        self.expense_distribution_piechart()
        self.monthly_expenses_bar()
        self.income_vs_expenses_line()
        self.savings_trend_Area()
        self.spending_statistics_box()
        self.daily_spending_line()
        print("dashboard generation completed. All charts saved in the 'reports' directory.")       