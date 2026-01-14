import pandas as pd
import os
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class DataLoader:
    def __init__(self, data_path="data/expenses.csv"):
        self.data_path = data_path
        self.df = None
        
    def load_data(self):
        """Load expense data from CSV file"""
        try:
            if not os.path.exists(self.data_path):
                print(f"❌ File not found: {self.data_path}")
                print("📝 Creating sample data...")
                self.create_sample_data()
            
            self.df = pd.read_csv(self.data_path)
            
            # Convert date column to datetime
            if 'date' in self.df.columns:
                self.df['date'] = pd.to_datetime(self.df['date'])
            
            print(f"✅ Data loaded successfully: {len(self.df)} records")
            return self.df
        except Exception as e:
            print(f"❌ Error loading data: {str(e)}")
            return None
    
    def create_sample_data(self):
        """Create sample data if file doesn't exist"""
        sample_data = {
            'date': pd.date_range(start='2024-01-01', periods=30, freq='D'),
            'category': ['Grocery', 'Transportation', 'Entertainment', 'Food', 'Utilities'] * 6,
            'description': ['Shopping'] * 30,
            'amount': [1500, 800, 1200, 900, 1100] * 6
        }
        
        df = pd.DataFrame(sample_data)
        os.makedirs(os.path.dirname(self.data_path), exist_ok=True)
        df.to_csv(self.data_path, index=False)
        print(f"✅ Created sample data at {self.data_path}")
        return df
    
    def add_expense(self, date, category, description, amount):
        """Add a new expense to the dataset"""
        try:
            new_expense = {
                'date': pd.to_datetime(date),
                'category': category,
                'description': description,
                'amount': float(amount)
            }
            
            # Read existing data
            if os.path.exists(self.data_path):
                df = pd.read_csv(self.data_path)
            else:
                df = pd.DataFrame(columns=['date', 'category', 'description', 'amount'])
            
            # Append new expense
            df = pd.concat([df, pd.DataFrame([new_expense])], ignore_index=True)
            
            # Save back to CSV
            df.to_csv(self.data_path, index=False)
            print(f"✅ Expense added successfully: {description} - ₹{amount}")
            
            # Update internal dataframe
            self.df = df
            self.df['date'] = pd.to_datetime(self.df['date'])
            
            return True
        except Exception as e:
            print(f"❌ Error adding expense: {str(e)}")
            return False
    
    def get_monthly_summary(self, df=None):
        """Get monthly expense summary"""
        if df is None:
            df = self.df
        
        if df is None or df.empty:
            return pd.DataFrame()
        
        df['month'] = df['date'].dt.to_period('M').astype(str)
        monthly_summary = df.groupby(['month', 'category'])['amount'].sum().unstack(fill_value=0)
        return monthly_summary
    
    def get_category_summary(self, df=None):
        """Get category-wise summary"""
        if df is None:
            df = self.df
        
        if df is None or df.empty:
            return pd.DataFrame()
        
        summary = df.groupby('category')['amount'].agg(['sum', 'count', 'mean', 'std']).round(2)
        summary = summary.sort_values('sum', ascending=False)
        return summary
    
    def get_daily_summary(self, df=None):
        """Get daily expense summary"""
        if df is None:
            df = self.df
        
        if df is None or df.empty:
            return pd.DataFrame()
        
        daily_summary = df.groupby(df['date'].dt.date)['amount'].agg(['sum', 'count']).round(2)
        daily_summary.index = pd.to_datetime(daily_summary.index)
        return daily_summary
    
    def get_expenses_by_date_range(self, start_date, end_date, df=None):
        """Get expenses within a date range"""
        if df is None:
            df = self.df
        
        if df is None or df.empty:
            return pd.DataFrame()
        
        mask = (df['date'] >= pd.to_datetime(start_date)) & (df['date'] <= pd.to_datetime(end_date))
        return df[mask].copy()
    
    def get_top_expenses(self, n=10, df=None):
        """Get top N largest expenses"""
        if df is None:
            df = self.df
        
        if df is None or df.empty:
            return pd.DataFrame()
        
        return df.nlargest(n, 'amount')
    
    def save_data(self, df, filepath=None):
        """Save data to CSV"""
        if filepath is None:
            filepath = self.data_path
        
        try:
            df.to_csv(filepath, index=False)
            print(f"✅ Data saved successfully to {filepath}")
            return True
        except Exception as e:
            print(f"❌ Error saving data: {str(e)}")
            return False