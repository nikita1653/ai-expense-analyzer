"""
Expense Analyzer - AI-Powered Personal Finance Management System
"""

__version__ = "2.0.0"
__author__ = "Expense Analyzer Team"
__email__ = "support@expense-analyzer.com"

from .data_loader import DataLoader
from .expense_analyzer import ExpenseAnalyzer
from .ai_insights import AIInsights
from .visualizer import ExpenseVisualizer
from .report_generator import ReportGenerator

__all__ = [
    'DataLoader',
    'ExpenseAnalyzer',
    'AIInsights',
    'ExpenseVisualizer',
    'ReportGenerator'
]