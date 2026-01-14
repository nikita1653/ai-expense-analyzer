import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class ExpenseAnalyzer:
    def __init__(self, df):
        self.df = df.copy()
        self.total_expense = df['amount'].sum() if not df.empty else 0
        
    def calculate_basic_statistics(self):
        """Calculate basic expense statistics"""
        if self.df.empty:
            return {
                'total_expense': 0,
                'average_daily_expense': 0,
                'median_expense': 0,
                'std_expense': 0,
                'total_transactions': 0,
                'unique_categories': 0,
                'max_expense': 0,
                'min_expense': 0
            }
        
        stats = {
            'total_expense': self.total_expense,
            'average_daily_expense': self.df['amount'].mean(),
            'median_expense': self.df['amount'].median(),
            'std_expense': self.df['amount'].std(),
            'total_transactions': len(self.df),
            'unique_categories': self.df['category'].nunique(),
            'max_expense': self.df['amount'].max(),
            'min_expense': self.df['amount'].min()
        }
        return stats
    
    def check_overspending(self, threshold_percent=30):
        """Identify categories where spending exceeds threshold percentage of total"""
        if self.df.empty or self.total_expense == 0:
            return {}
        
        category_totals = self.df.groupby('category')['amount'].sum()
        overspending = {}
        
        for category, amount in category_totals.items():
            percent = (amount / self.total_expense) * 100
            if percent > threshold_percent:
                overspending[category] = {
                    'amount': amount,
                    'percentage': round(percent, 2),
                    'threshold_exceeded_by': round(percent - threshold_percent, 2)
                }
        
        return overspending
    
    def analyze_spending_patterns(self):
        """Analyze spending patterns over time"""
        if self.df.empty:
            return {
                'daily_average': pd.Series(),
                'monthly_total': pd.Series(),
                'weekend_vs_weekday': {'weekend': 0, 'weekday': 0},
                'hourly_pattern': pd.Series()
            }
        
        df = self.df.copy()
        df['day_of_week'] = df['date'].dt.day_name()
        df['month'] = df['date'].dt.month_name()
        df['hour'] = df['date'].dt.hour
        df['is_weekend'] = df['date'].dt.dayofweek >= 5
        
        patterns = {
            'daily_average': df.groupby('day_of_week')['amount'].mean(),
            'monthly_total': df.groupby('month')['amount'].sum(),
            'weekend_vs_weekday': {
                'weekend': df[df['is_weekend']]['amount'].sum(),
                'weekday': df[~df['is_weekend']]['amount'].sum()
            },
            'hourly_pattern': df.groupby('hour')['amount'].sum()
        }
        return patterns
    
    def identify_anomalies(self, n_std=2):
        """Identify anomalous transactions using Z-score"""
        if self.df.empty:
            return pd.DataFrame()
        
        df = self.df.copy()
        mean_amount = df['amount'].mean()
        std_amount = df['amount'].std()
        
        if std_amount == 0:
            return pd.DataFrame()
        
        df['z_score'] = np.abs((df['amount'] - mean_amount) / std_amount)
        anomalies = df[df['z_score'] > n_std]
        
        return anomalies[['date', 'category', 'description', 'amount', 'z_score']]
    
    def get_top_expenses(self, n=5):
        """Get top N largest expenses"""
        if self.df.empty:
            return pd.DataFrame()
        
        return self.df.nlargest(n, 'amount')
    
    def calculate_savings_potential(self, target_savings_rate=20):
        """Calculate potential savings if expenses are optimized"""
        if self.df.empty or self.total_expense == 0:
            return {
                'suggestions': [],
                'total_potential_saving': 0,
                'new_possible_savings_rate': 0
            }
        
        suggestions = []
        category_totals = self.df.groupby('category')['amount'].sum()
        
        for category, amount in category_totals.items():
            percent = (amount / self.total_expense) * 100
            
            # Categories consuming more than 15% of total are candidates for reduction
            if percent > 15:
                potential_saving = amount * 0.2  # Assume 20% reduction possible
                suggestions.append({
                    'category': category,
                    'current_spending': amount,
                    'percentage_of_total': round(percent, 2),
                    'potential_saving': round(potential_saving, 2),
                    'suggestion': f"Consider reducing {category} expenses by 20%",
                    'priority': 'High' if percent > 30 else 'Medium'
                })
            elif percent > 10:
                potential_saving = amount * 0.1  # Assume 10% reduction possible
                suggestions.append({
                    'category': category,
                    'current_spending': amount,
                    'percentage_of_total': round(percent, 2),
                    'potential_saving': round(potential_saving, 2),
                    'suggestion': f"Consider optimizing {category} expenses by 10%",
                    'priority': 'Low'
                })
        
        # Sort suggestions by potential saving
        suggestions.sort(key=lambda x: x['potential_saving'], reverse=True)
        
        total_potential_saving = sum(item['potential_saving'] for item in suggestions)
        new_savings_rate = (total_potential_saving / self.total_expense) * 100 if self.total_expense > 0 else 0
        
        return {
            'suggestions': suggestions,
            'total_potential_saving': round(total_potential_saving, 2),
            'new_possible_savings_rate': round(new_savings_rate, 2)
        }
    
    def calculate_category_efficiency(self):
        """Calculate efficiency score for each category"""
        if self.df.empty:
            return pd.DataFrame()
        
        category_stats = self.df.groupby('category').agg({
            'amount': ['sum', 'count', 'mean', 'std'],
            'date': ['min', 'max']
        }).round(2)
        
        # Flatten multi-index columns
        category_stats.columns = ['_'.join(col).strip() for col in category_stats.columns.values]
        
        # Calculate efficiency score (higher is better)
        # Efficiency = (Total Amount / Number of Transactions) * Consistency
        category_stats['efficiency_score'] = (
            (category_stats['amount_mean'] / category_stats['amount_mean'].max()) * 
            (1 / (1 + category_stats['amount_std'] / category_stats['amount_mean']))
        ).round(3)
        
        return category_stats.sort_values('efficiency_score', ascending=False)
    
    def get_expense_trend(self, period='M'):
        """Get expense trend over time"""
        if self.df.empty:
            return pd.Series()
        
        df = self.df.copy()
        df.set_index('date', inplace=True)
        
        if period == 'D':
            trend = df['amount'].resample('D').sum()
        elif period == 'W':
            trend = df['amount'].resample('W').sum()
        elif period == 'M':
            trend = df['amount'].resample('M').sum()
        else:
            trend = df['amount'].resample('M').sum()
        
        return trend.fillna(0)
    
    def get_category_trend(self):
        """Get category-wise trend over months"""
        if self.df.empty:
            return pd.DataFrame()
        
        df = self.df.copy()
        df['month'] = df['date'].dt.to_period('M').astype(str)
        
        pivot = pd.pivot_table(
            df, 
            values='amount', 
            index='month', 
            columns='category', 
            aggfunc='sum', 
            fill_value=0
        )
        
        return pivot