#!/usr/bin/env python3
"""
Create sample expense data for testing
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def create_sample_data(num_days=60, output_file="data/expenses.csv"):
    """Create realistic sample expense data"""
    
    np.random.seed(42)  # For reproducible results
    
    # Categories with probabilities
    categories = ['Grocery', 'Transportation', 'Food', 'Entertainment', 
                  'Shopping', 'Utilities', 'Healthcare', 'Education']
    category_probs = [0.25, 0.15, 0.20, 0.10, 0.10, 0.08, 0.07, 0.05]
    
    # Descriptions for each category
    descriptions = {
        'Grocery': ['Supermarket shopping', 'Vegetables & Fruits', 'Dairy products', 
                   'Monthly groceries', 'Weekly groceries', 'Bakery items'],
        'Transportation': ['Uber ride', 'Petrol', 'Metro card recharge', 'Bus fare', 
                         'Auto rickshaw', 'Taxi service'],
        'Food': ['Restaurant dinner', 'Cafe coffee', 'Lunch outside', 'Food delivery',
                'Fast food', 'Takeaway'],
        'Entertainment': ['Movie tickets', 'Netflix subscription', 'Concert', 
                         'Bowling alley', 'Video games', 'Books'],
        'Shopping': ['Amazon purchase', 'Clothes shopping', 'Electronics', 
                    'Shoes', 'Gifts', 'Online shopping'],
        'Utilities': ['Electricity bill', 'Internet bill', 'Mobile recharge', 
                     'Water bill', 'Gas bill'],
        'Healthcare': ['Medicine', 'Doctor visit', 'Hospital bill', 
                      'Pharmacy', 'Health checkup'],
        'Education': ['Online course', 'Books', 'Tuition fees', 
                     'Educational materials', 'Workshop']
    }
    
    # Amount ranges for each category (min, max)
    amount_ranges = {
        'Grocery': (500, 5000),
        'Transportation': (100, 2000),
        'Food': (300, 3000),
        'Entertainment': (500, 5000),
        'Shopping': (1000, 15000),
        'Utilities': (800, 5000),
        'Healthcare': (500, 10000),
        'Education': (1000, 20000)
    }
    
    # Generate data
    data = []
    start_date = datetime.now() - timedelta(days=num_days)
    
    for day in range(num_days):
        date = start_date + timedelta(days=day)
        
        # Generate 0-3 transactions per day (some days have none)
        num_transactions = np.random.choice([0, 1, 2, 3], p=[0.1, 0.5, 0.3, 0.1])
        
        for _ in range(num_transactions):
            # Select category
            category = np.random.choice(categories, p=category_probs)
            
            # Select description
            desc_options = descriptions[category]
            description = np.random.choice(desc_options)
            
            # Generate amount
            min_amt, max_amt = amount_ranges[category]
            
            # Add some randomness - most amounts are normal, some are outliers
            if np.random.random() < 0.9:  # 90% normal amounts
                amount = np.random.uniform(min_amt, max_amt)
            else:  # 10% outlier amounts
                amount = np.random.uniform(max_amt, max_amt * 3)
            
            # Round to nearest 10
            amount = round(amount / 10) * 10
            
            data.append({
                'date': date.strftime('%Y-%m-%d'),
                'category': category,
                'description': description,
                'amount': amount
            })
    
    # Create DataFrame
    df = pd.DataFrame(data)
    
    # Sort by date
    df['date'] = pd.to_datetime(df['date'])
    df = df.sort_values('date')
    
    # Save to CSV
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    df.to_csv(output_file, index=False)
    
    print(f"✅ Created sample data with {len(df)} transactions")
    print(f"📅 Date range: {df['date'].min().date()} to {df['date'].max().date()}")
    print(f"💰 Total amount: ₹{df['amount'].sum():,.2f}")
    print(f"📁 Saved to: {output_file}")
    
    return df

if __name__ == "__main__":
    create_sample_data(num_days=90, output_file="data/expenses.csv")