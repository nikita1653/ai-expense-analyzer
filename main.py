#!/usr/bin/env python3
"""
Expense Analyzer - AI-Powered Personal Finance Management System
Main Application - FIXED VERSION
"""

import os
import sys
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import webbrowser
import warnings
warnings.filterwarnings('ignore')

# Add the src directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
src_dir = os.path.join(current_dir, 'src')
if src_dir not in sys.path:
    sys.path.insert(0, src_dir)

# Try to import modules
try:
    from src.data_loader import DataLoader
    from src.expense_analyzer import ExpenseAnalyzer
    from src.ai_insights import AIInsights
    from src.visualizer import ExpenseVisualizer
    from src.report_generator import ReportGenerator
    print("✅ All modules imported successfully")
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Installing required packages...")
    os.system("pip install pandas numpy scikit-learn matplotlib seaborn plotly scipy reportlab")
    print("Please restart the application")
    sys.exit(1)

class ExpenseAnalyzerApp:
    def __init__(self):
        """Initialize the application"""
        self.data_loader = DataLoader()
        self.visualizer = ExpenseVisualizer()
        self.report_gen = ReportGenerator()
        self.current_df = None
        
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def print_header(self, title):
        """Print a formatted header"""
        print("\n" + "="*60)
        print(f"🏦 {title}")
        print("="*60)
    
    def load_data(self):
        """Load expense data"""
        print("\n📊 LOADING DATA...")
        self.current_df = self.data_loader.load_data()
        
        if self.current_df is not None and not self.current_df.empty:
            print(f"✅ Successfully loaded {len(self.current_df)} expense records")
            print(f"📅 Date Range: {self.current_df['date'].min().date()} to {self.current_df['date'].max().date()}")
            print(f"💰 Total Amount: ₹{self.current_df['amount'].sum():,.2f}")
            return True
        else:
            print("❌ No data loaded or data is empty")
            # Create sample data
            print("Creating sample data...")
            self.create_sample_data()
            self.current_df = self.data_loader.load_data()
            if self.current_df is not None:
                return True
            return False
    
    def create_sample_data(self):
        """Create sample data if none exists"""
        print("Creating sample expense data...")
        
        # Create 30 days of sample data
        dates = pd.date_range(start='2024-01-01', periods=30, freq='D')
        categories = ['Grocery', 'Transportation', 'Food', 'Entertainment', 'Shopping', 'Utilities']
        descriptions = {
            'Grocery': ['Supermarket', 'Vegetables', 'Fruits', 'Dairy'],
            'Transportation': ['Uber', 'Petrol', 'Metro', 'Bus'],
            'Food': ['Restaurant', 'Cafe', 'Lunch', 'Dinner'],
            'Entertainment': ['Movie', 'Netflix', 'Concert'],
            'Shopping': ['Amazon', 'Clothes', 'Electronics'],
            'Utilities': ['Electricity', 'Internet', 'Water Bill']
        }
        
        data = []
        for date in dates:
            # 1-3 transactions per day
            num_transactions = np.random.randint(1, 4)
            for _ in range(num_transactions):
                category = np.random.choice(categories)
                description = np.random.choice(descriptions[category])
                
                # Generate amount based on category
                amount_ranges = {
                    'Grocery': (500, 3000),
                    'Transportation': (200, 1500),
                    'Food': (300, 2500),
                    'Entertainment': (500, 4000),
                    'Shopping': (1000, 8000),
                    'Utilities': (800, 3500)
                }
                min_amt, max_amt = amount_ranges[category]
                amount = np.random.uniform(min_amt, max_amt)
                amount = round(amount / 100) * 100  # Round to nearest 100
                
                data.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'category': category,
                    'description': description,
                    'amount': amount
                })
        
        # Create DataFrame and save
        df = pd.DataFrame(data)
        os.makedirs('data', exist_ok=True)
        df.to_csv('data/expenses.csv', index=False)
        print(f"✅ Created sample data with {len(df)} transactions")
        print(f"💰 Total: ₹{df['amount'].sum():,.2f}")
    
    def run_complete_analysis(self):
        """Run complete analysis with dashboard generation"""
        print("\n" + "="*60)
        print("🚀 RUNNING COMPLETE ANALYSIS")
        print("="*60)
        
        # Load data if not loaded
        if self.current_df is None or self.current_df.empty:
            if not self.load_data():
                print("❌ Failed to load data")
                return
        
        print(f"\n📊 Analyzing {len(self.current_df)} transactions...")
        
        # Create necessary directories
        os.makedirs('reports/visualizations', exist_ok=True)
        
        # 1. Basic Analysis
        print("🔍 Performing basic analysis...")
        analyzer = ExpenseAnalyzer(self.current_df)
        stats = analyzer.calculate_basic_statistics()
        
        print(f"   • Total Expenses: ₹{stats['total_expense']:,.2f}")
        print(f"   • Transactions: {stats['total_transactions']}")
        print(f"   • Categories: {stats['unique_categories']}")
        
        # 2. Category Analysis
        print("📈 Analyzing categories...")
        category_summary = self.data_loader.get_category_summary(self.current_df)
        if not category_summary.empty:
            print("   • Category breakdown completed")
        
        # 3. Monthly Analysis
        print("📅 Analyzing monthly trends...")
        monthly_summary = self.data_loader.get_monthly_summary(self.current_df)
        
        # 4. Create Visualizations
        print("🎨 Creating visualizations...")
        
        # Create simple visualizations even if Plotly is not available
        try:
            # Category pie chart (simple version)
            self.create_simple_category_chart(category_summary)
            
            # Monthly trend chart
            if not monthly_summary.empty:
                monthly_totals = monthly_summary.sum(axis=1)
                self.create_simple_trend_chart(monthly_totals)
            
            print("✅ Visualizations created")
        except Exception as e:
            print(f"⚠️  Could not create advanced visualizations: {e}")
            print("Creating basic text-based charts...")
            self.create_text_charts(category_summary)
        
        # 5. Create Dashboard
        print("📊 Creating dashboard...")
        dashboard_path = self.create_simple_dashboard()
        
        if dashboard_path and os.path.exists(dashboard_path):
            print(f"✅ Dashboard created: {dashboard_path}")
            
            # Open dashboard
            print("🌐 Opening dashboard in browser...")
            try:
                webbrowser.open(f'file://{os.path.abspath(dashboard_path)}')
                print("✅ Dashboard opened in browser!")
            except Exception as e:
                print(f"⚠️  Could not open browser: {e}")
                print(f"📁 Dashboard file location: {os.path.abspath(dashboard_path)}")
        else:
            print("❌ Dashboard creation failed")
        
        # 6. Generate Report
        print("\n📄 Generating report...")
        self.generate_simple_report(stats, category_summary)
        
        print("\n" + "="*60)
        print("✅ ANALYSIS COMPLETE!")
        print("="*60)
        
        # Show summary
        self.show_analysis_summary(stats, category_summary)
        
        input("\nPress Enter to return to main menu...")
    
    def create_simple_category_chart(self, category_summary):
        """Create a simple category chart"""
        try:
            if category_summary.empty:
                return
            
            import matplotlib.pyplot as plt
            
            # Get data
            if isinstance(category_summary, pd.DataFrame):
                if 'sum' in category_summary.columns:
                    amounts = category_summary['sum']
                else:
                    amounts = category_summary.iloc[:, 0]
            else:
                amounts = category_summary
            
            # Create chart
            plt.figure(figsize=(10, 6))
            colors = plt.cm.Set3(range(len(amounts)))
            plt.pie(amounts.values, labels=amounts.index, autopct='%1.1f%%', colors=colors)
            plt.title('Expense Distribution by Category', fontsize=16)
            plt.tight_layout()
            
            # Save
            os.makedirs('reports/visualizations', exist_ok=True)
            plt.savefig('reports/visualizations/category_chart.png', dpi=100)
            plt.close()
            
        except Exception as e:
            print(f"⚠️  Could not create category chart: {e}")
    
    def create_simple_trend_chart(self, monthly_totals):
        """Create a simple trend chart"""
        try:
            import matplotlib.pyplot as plt
            
            plt.figure(figsize=(12, 6))
            plt.plot(monthly_totals.index, monthly_totals.values, marker='o', linewidth=2)
            plt.xlabel('Month')
            plt.ylabel('Amount (₹)')
            plt.title('Monthly Expense Trend', fontsize=16)
            plt.grid(True, alpha=0.3)
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            # Save
            plt.savefig('reports/visualizations/trend_chart.png', dpi=100)
            plt.close()
            
        except Exception as e:
            print(f"⚠️  Could not create trend chart: {e}")
    
    def create_text_charts(self, category_summary):
        """Create text-based charts for terminal display"""
        if category_summary.empty:
            return
        
        print("\n📊 TEXT-BASED CHARTS")
        print("-"*40)
        
        if isinstance(category_summary, pd.DataFrame):
            if 'sum' in category_summary.columns:
                amounts = category_summary['sum']
            else:
                amounts = category_summary.iloc[:, 0]
        else:
            amounts = category_summary
        
        total = amounts.sum()
        
        for category, amount in amounts.items():
            percentage = (amount / total) * 100
            bars = '█' * int(percentage / 2)  # Each █ represents 2%
            print(f"{category:15} {bars} {percentage:5.1f}% (₹{amount:,.2f})")
    
    def create_simple_dashboard(self):
        """Create a simple HTML dashboard"""
        try:
            # Load data for dashboard
            if self.current_df is None:
                return None
            
            # Create dashboard HTML
            dashboard_html = """
            <!DOCTYPE html>
            <html>
            <head>
                <title>Expense Analyzer Dashboard</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
                    .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                              color: white; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
                    .card { background: white; padding: 20px; border-radius: 10px; 
                            box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 20px; }
                    .stats { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); 
                             gap: 15px; margin-bottom: 20px; }
                    .stat-box { background: white; padding: 15px; border-radius: 8px; 
                                text-align: center; box-shadow: 0 1px 5px rgba(0,0,0,0.1); }
                    .stat-value { font-size: 24px; font-weight: bold; color: #667eea; margin: 10px 0; }
                    table { width: 100%; border-collapse: collapse; margin-top: 10px; }
                    th, td { padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }
                    th { background-color: #f8f9fa; }
                    .positive { color: #28a745; }
                    .negative { color: #dc3545; }
                    img { max-width: 100%; height: auto; border-radius: 8px; margin: 10px 0; }
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>📊 Expense Analyzer Dashboard</h1>
                    <p>AI-Powered Personal Finance Insights</p>
                    <p>Generated on: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """</p>
                </div>
            """
            
            # Add statistics
            if self.current_df is not None and not self.current_df.empty:
                total = self.current_df['amount'].sum()
                avg = self.current_df['amount'].mean()
                count = len(self.current_df)
                categories = self.current_df['category'].nunique()
                
                dashboard_html += """
                <div class="stats">
                    <div class="stat-box">
                        <div>💰 Total Expenses</div>
                        <div class="stat-value">₹""" + f"{total:,.2f}" + """</div>
                    </div>
                    <div class="stat-box">
                        <div>📈 Average Expense</div>
                        <div class="stat-value">₹""" + f"{avg:,.2f}" + """</div>
                    </div>
                    <div class="stat-box">
                        <div>📋 Transactions</div>
                        <div class="stat-value">""" + str(count) + """</div>
                    </div>
                    <div class="stat-box">
                        <div>🏷️ Categories</div>
                        <div class="stat-value">""" + str(categories) + """</div>
                    </div>
                </div>
                """
            
            # Add category table
            if self.current_df is not None:
                category_summary = self.current_df.groupby('category')['amount'].agg(['sum', 'count']).round(2)
                category_summary = category_summary.sort_values('sum', ascending=False)
                
                dashboard_html += """
                <div class="card">
                    <h2>📊 Category Breakdown</h2>
                    <table>
                        <tr>
                            <th>Category</th>
                            <th>Total Amount</th>
                            <th>Transactions</th>
                            <th>Percentage</th>
                        </tr>
                """
                
                for category, row in category_summary.iterrows():
                    percentage = (row['sum'] / total * 100) if total > 0 else 0
                    dashboard_html += f"""
                    <tr>
                        <td>{category}</td>
                        <td>₹{row['sum']:,.2f}</td>
                        <td>{int(row['count'])}</td>
                        <td>{percentage:.1f}%</td>
                    </tr>
                    """
                
                dashboard_html += """
                    </table>
                </div>
                """
            
            # Add recent transactions
            if self.current_df is not None:
                recent = self.current_df.sort_values('date', ascending=False).head(10)
                
                dashboard_html += """
                <div class="card">
                    <h2>🕒 Recent Transactions</h2>
                    <table>
                        <tr>
                            <th>Date</th>
                            <th>Category</th>
                            <th>Description</th>
                            <th>Amount</th>
                        </tr>
                """
                
                for _, row in recent.iterrows():
                    dashboard_html += f"""
                    <tr>
                        <td>{row['date'].strftime('%Y-%m-%d')}</td>
                        <td>{row['category']}</td>
                        <td>{row['description']}</td>
                        <td>₹{row['amount']:,.2f}</td>
                    </tr>
                    """
                
                dashboard_html += """
                    </table>
                </div>
                """
            
            # Add visualizations if they exist
            vis_dir = 'reports/visualizations'
            if os.path.exists(vis_dir):
                images = [f for f in os.listdir(vis_dir) if f.endswith('.png')]
                if images:
                    dashboard_html += """
                    <div class="card">
                        <h2>📈 Visualizations</h2>
                    """
                    for img in images[:2]:  # Show first 2 images
                        img_path = os.path.join(vis_dir, img)
                        rel_path = os.path.relpath(img_path, start='.')
                        dashboard_html += f'<h3>{img.replace(".png", "").replace("_", " ").title()}</h3>'
                        dashboard_html += f'<img src="{rel_path}" alt="{img}">'
                    
                    dashboard_html += "</div>"
            
            # Add insights
            dashboard_html += """
                <div class="card">
                    <h2>💡 Insights & Recommendations</h2>
                    <ul>
                        <li>Track your expenses daily for better control</li>
                        <li>Set monthly budgets for each category</li>
                        <li>Review large transactions regularly</li>
                        <li>Consider automating bill payments</li>
                        <li>Save at least 20% of your income</li>
                    </ul>
                </div>
                
                <div class="card" style="text-align: center; background: #f8f9fa;">
                    <p>Generated by AI-Powered Expense Analyzer</p>
                    <p>For personal financial management</p>
                </div>
            </body>
            </html>
            """
            
            # Save dashboard
            dashboard_path = 'reports/visualizations/dashboard.html'
            os.makedirs(os.path.dirname(dashboard_path), exist_ok=True)
            
            with open(dashboard_path, 'w', encoding='utf-8') as f:
                f.write(dashboard_html)
            
            return dashboard_path
            
        except Exception as e:
            print(f"❌ Error creating dashboard: {e}")
            return None
    
    def generate_simple_report(self, stats, category_summary):
        """Generate a simple text report"""
        try:
            report_path = f'reports/report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.txt'
            os.makedirs('reports', exist_ok=True)
            
            with open(report_path, 'w') as f:
                f.write("="*60 + "\n")
                f.write("EXPENSE ANALYSIS REPORT\n")
                f.write("="*60 + "\n\n")
                
                f.write(f"Report Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                f.write("SUMMARY STATISTICS:\n")
                f.write("-"*40 + "\n")
                f.write(f"Total Expenses: ₹{stats['total_expense']:,.2f}\n")
                f.write(f"Total Transactions: {stats['total_transactions']}\n")
                f.write(f"Average Expense: ₹{stats['average_daily_expense']:,.2f}\n")
                f.write(f"Unique Categories: {stats['unique_categories']}\n\n")
                
                if not category_summary.empty:
                    f.write("CATEGORY BREAKDOWN:\n")
                    f.write("-"*40 + "\n")
                    
                    if isinstance(category_summary, pd.DataFrame):
                        if 'sum' in category_summary.columns:
                            amounts = category_summary['sum']
                        else:
                            amounts = category_summary.iloc[:, 0]
                    else:
                        amounts = category_summary
                    
                    total = amounts.sum()
                    for category, amount in amounts.items():
                        percent = (amount / total * 100) if total > 0 else 0
                        f.write(f"{category:15} ₹{amount:10,.2f} ({percent:5.1f}%)\n")
                
                f.write("\n" + "="*60 + "\n")
                f.write("END OF REPORT\n")
                f.write("="*60 + "\n")
            
            print(f"✅ Report saved: {report_path}")
            
        except Exception as e:
            print(f"⚠️  Could not generate report: {e}")
    
    def show_analysis_summary(self, stats, category_summary):
        """Show analysis summary in terminal"""
        print("\n📋 ANALYSIS SUMMARY")
        print("-"*40)
        print(f"💰 Total Expenses: ₹{stats['total_expense']:,.2f}")
        print(f"📊 Transactions: {stats['total_transactions']}")
        print(f"📈 Average: ₹{stats['average_daily_expense']:,.2f}")
        
        if not category_summary.empty:
            print("\n🏷️ Top Categories:")
            if isinstance(category_summary, pd.DataFrame):
                if 'sum' in category_summary.columns:
                    amounts = category_summary['sum']
                else:
                    amounts = category_summary.iloc[:, 0]
            else:
                amounts = category_summary
            
            # Sort and show top 3
            top_categories = amounts.nlargest(3)
            total = amounts.sum()
            
            for category, amount in top_categories.items():
                percent = (amount / total * 100) if total > 0 else 0
                print(f"  • {category}: ₹{amount:,.2f} ({percent:.1f}%)")
    
    def generate_quick_dashboard(self):
        """Generate quick dashboard only"""
        print("\n" + "="*60)
        print("🚀 GENERATING QUICK DASHBOARD")
        print("="*60)
        
        # Load data if not loaded
        if self.current_df is None or self.current_df.empty:
            if not self.load_data():
                print("❌ Failed to load data")
                return
        
        print(f"\n📊 Processing {len(self.current_df)} transactions...")
        
        # Create dashboard
        dashboard_path = self.create_simple_dashboard()
        
        if dashboard_path and os.path.exists(dashboard_path):
            print(f"✅ Dashboard created: {dashboard_path}")
            
            # Open dashboard
            print("🌐 Opening dashboard in browser...")
            try:
                webbrowser.open(f'file://{os.path.abspath(dashboard_path)}')
                print("✅ Dashboard opened in browser!")
            except Exception as e:
                print(f"⚠️  Could not open browser: {e}")
                print(f"📁 Dashboard file location: {os.path.abspath(dashboard_path)}")
        else:
            print("❌ Dashboard creation failed")
        
        input("\nPress Enter to continue...")
    
    def open_dashboard(self):
        """Open existing dashboard"""
        dashboard_path = 'reports/visualizations/dashboard.html'
        
        if os.path.exists(dashboard_path):
            print(f"\n🌐 Opening dashboard in browser...")
            try:
                webbrowser.open(f'file://{os.path.abspath(dashboard_path)}')
                print("✅ Dashboard opened in browser!")
                print(f"📁 Location: {os.path.abspath(dashboard_path)}")
            except Exception as e:
                print(f"⚠️  Could not open browser: {e}")
                print(f"📁 You can manually open: {os.path.abspath(dashboard_path)}")
        else:
            print("\n❌ Dashboard not found!")
            print("Please run 'Complete Analysis' or 'Generate Quick Dashboard' first")
        
        input("\nPress Enter to continue...")
    
    def show_menu(self):
        """Display main menu"""
        while True:
            self.clear_screen()
            self.print_header("AI-POWERED EXPENSE ANALYZER")
            
            print("\n📊 MAIN MENU:")
            print("1. Load/Refresh Data")
            print("2. Run Complete Analysis")
            print("3. Generate Quick Dashboard")
            print("4. Open Dashboard")
            print("5. View Data Summary")
            print("6. Add New Expense")
            print("7. Exit")
            print("\n" + "="*60)
            
            choice = input("\nSelect option (1-7): ").strip()
            
            if choice == '1':
                self.load_data()
                input("\nPress Enter to continue...")
            
            elif choice == '2':
                self.run_complete_analysis()
            
            elif choice == '3':
                self.generate_quick_dashboard()
            
            elif choice == '4':
                self.open_dashboard()
            
            elif choice == '5':
                self.view_data_summary()
            
            elif choice == '6':
                self.add_expense_interactive()
            
            elif choice == '7':
                print("\n👋 Thank you for using Expense Analyzer!")
                break
            
            else:
                print("❌ Invalid choice. Please try again.")
                input("\nPress Enter to continue...")
    
    def view_data_summary(self):
        """View data summary"""
        if self.current_df is None or self.current_df.empty:
            print("\n❌ No data available. Please load data first.")
            input("\nPress Enter to continue...")
            return
        
        self.print_header("DATA SUMMARY")
        
        print(f"\n📅 Date Range: {self.current_df['date'].min().date()} to {self.current_df['date'].max().date()}")
        print(f"💰 Total Amount: ₹{self.current_df['amount'].sum():,.2f}")
        print(f"📊 Total Transactions: {len(self.current_df)}")
        print(f"🏷️ Unique Categories: {self.current_df['category'].nunique()}")
        
        print("\n📈 Category Summary:")
        category_summary = self.current_df.groupby('category')['amount'].agg(['sum', 'count'])
        for category, row in category_summary.iterrows():
            print(f"  • {category}: ₹{row['sum']:,.2f} ({row['count']} transactions)")
        
        print("\n🏆 Top 5 Expenses:")
        top5 = self.current_df.nlargest(5, 'amount')
        for _, row in top5.iterrows():
            print(f"  • {row['date'].date()}: {row['category']} - ₹{row['amount']:,.2f}")
        
        input("\nPress Enter to continue...")
    
    def add_expense_interactive(self):
        """Add a new expense interactively"""
        self.print_header("ADD NEW EXPENSE")
        
        print("\nEnter expense details:")
        print("-"*40)
        
        # Date
        date = input("Date (YYYY-MM-DD) [Today]: ").strip()
        if not date:
            date = datetime.now().strftime("%Y-%m-%d")
        
        # Category
        print("\nAvailable categories:")
        categories = ['Grocery', 'Transportation', 'Food', 'Entertainment', 
                     'Shopping', 'Utilities', 'Healthcare', 'Education', 'Other']
        for i, cat in enumerate(categories, 1):
            print(f"{i}. {cat}")
        
        while True:
            cat_choice = input("\nSelect category (1-9): ").strip()
            if cat_choice.isdigit() and 1 <= int(cat_choice) <= 9:
                category = categories[int(cat_choice) - 1]
                break
            elif cat_choice in categories:
                category = cat_choice
                break
            else:
                print("❌ Invalid choice. Please enter 1-9 or category name")
        
        # Description
        description = input("\nDescription: ").strip()
        if not description:
            description = f"{category} expense"
        
        # Amount
        while True:
            amount_str = input("Amount (₹): ").strip()
            try:
                amount = float(amount_str)
                if amount > 0:
                    break
                else:
                    print("❌ Amount must be positive")
            except ValueError:
                print("❌ Invalid amount. Please enter a number")
        
        # Confirm
        print(f"\n📝 Expense Summary:")
        print(f"   Date: {date}")
        print(f"   Category: {category}")
        print(f"   Description: {description}")
        print(f"   Amount: ₹{amount:,.2f}")
        
        confirm = input("\nConfirm addition? (y/n): ").strip().lower()
        if confirm == 'y':
            success = self.data_loader.add_expense(date, category, description, amount)
            if success:
                print(f"\n✅ Expense added successfully!")
                # Reload data
                self.current_df = self.data_loader.load_data()
            else:
                print(f"\n❌ Failed to add expense")
        else:
            print("\n❌ Addition cancelled")
        
        input("\nPress Enter to continue...")

def main():
    """Main entry point"""
    try:
        print("🚀 Starting Expense Analyzer...")
        
        # Check if required directories exist
        os.makedirs('data', exist_ok=True)
        os.makedirs('reports', exist_ok=True)
        os.makedirs('reports/visualizations', exist_ok=True)
        
        app = ExpenseAnalyzerApp()
        app.show_menu()
        
    except KeyboardInterrupt:
        print("\n\n👋 Program interrupted. Goodbye!")
    except Exception as e:
        print(f"\n❌ An error occurred: {str(e)}")
        import traceback
        traceback.print_exc()
        input("\nPress Enter to exit...")

if __name__ == "__main__":
    main()