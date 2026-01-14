"""
Utility functions for Expense Analyzer
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import re

def format_currency(amount):
    """Format amount as Indian currency"""
    if pd.isna(amount):
        return "₹0.00"
    
    try:
        # Handle both string and numeric inputs
        amount = float(amount)
        
        # Format with commas for thousands and two decimal places
        if amount >= 0:
            return f"₹{amount:,.2f}"
        else:
            return f"-₹{abs(amount):,.2f}"
    except (ValueError, TypeError):
        return f"₹0.00"

def calculate_percentage(part, whole):
    """Calculate percentage safely"""
    if whole == 0:
        return 0.0
    
    try:
        return (float(part) / float(whole)) * 100
    except (ValueError, TypeError, ZeroDivisionError):
        return 0.0

def validate_date(date_str, format='%Y-%m-%d'):
    """Validate date string format"""
    try:
        datetime.strptime(date_str, format)
        return True
    except ValueError:
        # Try other common formats
        other_formats = ['%d-%m-%Y', '%m/%d/%Y', '%Y/%m/%d', '%d/%m/%Y']
        for fmt in other_formats:
            try:
                datetime.strptime(date_str, fmt)
                return True
            except ValueError:
                continue
        return False

def get_date_ranges():
    """Get common date ranges for analysis"""
    today = datetime.now()
    
    ranges = {
        'today': (today.date(), today.date()),
        'yesterday': ((today - timedelta(days=1)).date(), (today - timedelta(days=1)).date()),
        'last_7_days': ((today - timedelta(days=7)).date(), today.date()),
        'last_30_days': ((today - timedelta(days=30)).date(), today.date()),
        'last_90_days': ((today - timedelta(days=90)).date(), today.date()),
        'this_month': (
            today.replace(day=1).date(),
            (today.replace(day=28) + timedelta(days=4)).replace(day=1) - timedelta(days=1)
        ).date(),
        'last_month': (
            ((today.replace(day=1) - timedelta(days=1)).replace(day=1)).date(),
            (today.replace(day=1) - timedelta(days=1)).date()
        ),
        'this_year': (
            today.replace(month=1, day=1).date(),
            today.replace(month=12, day=31).date()
        )
    }
    
    return ranges

def clean_description(description):
    """Clean expense description"""
    if not isinstance(description, str):
        return str(description)
    
    # Remove extra whitespace
    description = ' '.join(description.split())
    
    # Remove common transaction prefixes
    prefixes = [
        'POS ', 'UPI ', 'IMPS ', 'NEFT ', 'ATM ', 'CREDIT ', 'DEBIT ',
        'TRANSFER ', 'PAYMENT ', 'BILL ', 'INVOICE '
    ]
    
    for prefix in prefixes:
        if description.upper().startswith(prefix):
            description = description[len(prefix):]
            break
    
    # Remove special characters but keep basic punctuation
    description = re.sub(r'[^\w\s\-.,&@#]', '', description)
    
    # Capitalize first letter of each word
    description = description.title()
    
    # Truncate if too long
    if len(description) > 50:
        description = description[:47] + '...'
    
    return description.strip()

def categorize_description(description, existing_categories=None):
    """Simple NLP-based categorization"""
    if not description:
        return 'Other'
    
    description_lower = description.lower()
    
    # Define category keywords (can be extended)
    category_keywords = {
        'Grocery': ['grocery', 'supermarket', 'vegetable', 'fruit', 'milk', 'bread', 'dairy', 'food store'],
        'Transportation': ['uber', 'ola', 'taxi', 'petrol', 'fuel', 'metro', 'bus', 'auto', 'transport', 'travel'],
        'Food': ['restaurant', 'cafe', 'food', 'dinner', 'lunch', 'breakfast', 'coffee', 'meal', 'eat'],
        'Entertainment': ['movie', 'concert', 'netflix', 'prime', 'spotify', 'theater', 'game', 'entertain'],
        'Shopping': ['amazon', 'flipkart', 'clothes', 'shoes', 'electronics', 'shop', 'purchase', 'buy'],
        'Utilities': ['electricity', 'water', 'internet', 'mobile', 'bill', 'utility', 'wifi', 'broadband'],
        'Healthcare': ['hospital', 'doctor', 'medicine', 'pharmacy', 'medical', 'health', 'clinic'],
        'Education': ['course', 'book', 'education', 'school', 'college', 'tuition', 'learn'],
        'Rent': ['rent', 'house', 'apartment', 'accommodation', 'lease'],
        'Insurance': ['insurance', 'premium', 'policy', 'cover'],
        'Investment': ['investment', 'stock', 'mutual fund', 'sip', 'share', 'trade'],
        'Personal Care': ['salon', 'spa', 'beauty', 'gym', 'fitness', 'wellness']
    }
    
    # Check each category
    for category, keywords in category_keywords.items():
        for keyword in keywords:
            if keyword in description_lower:
                return category
    
    # If existing categories provided, check for matches
    if existing_categories:
        for category in existing_categories:
            if category.lower() in description_lower:
                return category
    
    return 'Other'

def calculate_financial_metrics(income, expenses, savings, debts=0):
    """Calculate common financial metrics"""
    metrics = {}
    
    if income > 0:
        metrics['savings_rate'] = (savings / income * 100) if income > 0 else 0
        metrics['expense_ratio'] = (expenses / income * 100) if income > 0 else 0
        metrics['debt_to_income'] = (debts / income * 100) if income > 0 else 0
    else:
        metrics['savings_rate'] = 0
        metrics['expense_ratio'] = 0
        metrics['debt_to_income'] = 0
    
    if expenses > 0:
        metrics['emergency_fund_months'] = savings / (expenses / 12) if expenses > 0 else 0
    else:
        metrics['emergency_fund_months'] = 0
    
    # Calculate financial health score (0-100)
    health_score = 0
    
    # Savings rate component (max 40 points)
    if metrics['savings_rate'] >= 20:
        health_score += 40
    elif metrics['savings_rate'] >= 15:
        health_score += 30
    elif metrics['savings_rate'] >= 10:
        health_score += 20
    elif metrics['savings_rate'] >= 5:
        health_score += 10
    
    # Emergency fund component (max 40 points)
    if metrics['emergency_fund_months'] >= 6:
        health_score += 40
    elif metrics['emergency_fund_months'] >= 3:
        health_score += 30
    elif metrics['emergency_fund_months'] >= 1:
        health_score += 20
    
    # Debt component (max 20 points)
    if metrics['debt_to_income'] <= 10:
        health_score += 20
    elif metrics['debt_to_income'] <= 20:
        health_score += 15
    elif metrics['debt_to_income'] <= 30:
        health_score += 10
    elif metrics['debt_to_income'] <= 40:
        health_score += 5
    
    metrics['financial_health_score'] = min(100, health_score)
    
    # Health rating
    if metrics['financial_health_score'] >= 80:
        metrics['financial_health'] = "Excellent"
    elif metrics['financial_health_score'] >= 60:
        metrics['financial_health'] = "Good"
    elif metrics['financial_health_score'] >= 40:
        metrics['financial_health'] = "Fair"
    else:
        metrics['financial_health'] = "Needs Improvement"
    
    return metrics

def generate_expense_id(date, amount, category, counter=1):
    """Generate unique ID for expense"""
    try:
        if hasattr(date, 'strftime'):
            date_str = date.strftime('%Y%m%d')
        else:
            date_str = str(date).replace('-', '')[:8]
        
        amount_str = str(int(float(amount))).zfill(6)
        category_code = category[:3].upper().ljust(3, 'X')
        counter_str = str(counter).zfill(3)
        
        return f"EXP-{date_str}-{category_code}-{amount_str}-{counter_str}"
    except:
        return f"EXP-{datetime.now().strftime('%Y%m%d%H%M%S')}"

def validate_amount(amount_str):
    """Validate and parse amount string"""
    try:
        # Remove currency symbols and commas
        clean_str = str(amount_str).replace('₹', '').replace('$', '').replace(',', '').strip()
        
        # Try to convert to float
        amount = float(clean_str)
        
        # Check if positive
        if amount <= 0:
            return None, "Amount must be positive"
        
        return amount, None
    except ValueError:
        return None, "Invalid amount format"
    except Exception as e:
        return None, f"Error: {str(e)}"

def get_month_name(month_num):
    """Get month name from number"""
    months = [
        'January', 'February', 'March', 'April', 'May', 'June',
        'July', 'August', 'September', 'October', 'November', 'December'
    ]
    
    if 1 <= month_num <= 12:
        return months[month_num - 1]
    return 'Unknown'

def format_date_range(start_date, end_date):
    """Format date range for display"""
    if start_date == end_date:
        return start_date.strftime('%B %d, %Y')
    else:
        return f"{start_date.strftime('%b %d')} - {end_date.strftime('%b %d, %Y')}"

def calculate_budget_vs_actual(budget, actual):
    """Calculate budget vs actual performance"""
    if budget == 0:
        return {
            'difference': actual,
            'percentage': 0,
            'status': 'No Budget'
        }
    
    difference = actual - budget
    percentage = (difference / budget) * 100
    
    if difference < 0:
        status = 'Under Budget'
    elif difference == 0:
        status = 'On Budget'
    else:
        status = 'Over Budget'
    
    return {
        'difference': difference,
        'percentage': percentage,
        'status': status
    }