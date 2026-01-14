import pandas as pd
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.lib import colors
from datetime import datetime
import os
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO

class ReportGenerator:
    def __init__(self, output_dir="reports"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)
        self.styles = getSampleStyleSheet()
        
        # Custom styles
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=1,
            textColor=colors.HexColor('#2C3E50')
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionTitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceAfter=12,
            spaceBefore=20,
            textColor=colors.HexColor('#2980B9')
        ))
        
        self.styles.add(ParagraphStyle(
            name='Highlight',
            parent=self.styles['Normal'],
            fontSize=11,
            backColor=colors.HexColor('#F8F9FA'),
            borderPadding=5,
            borderColor=colors.HexColor('#E9ECEF'),
            borderWidth=1
        ))
        
        self.styles.add(ParagraphStyle(
            name='Footer',
            parent=self.styles['Normal'],
            fontSize=8,
            alignment=1,
            textColor=colors.gray
        ))
    
    def generate_pdf_report(self, analysis_results, visualizations_path):
        """Generate comprehensive PDF report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.output_dir}/expense_report_{timestamp}.pdf"
        
        doc = SimpleDocTemplate(
            filename, 
            pagesize=A4,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=72
        )
        
        story = []
        
        # Title
        story.append(Paragraph("AI-Powered Expense Analysis Report", self.styles['CustomTitle']))
        story.append(Spacer(1, 12))
        
        # Date and Info
        date_str = f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
        story.append(Paragraph(date_str, self.styles['Normal']))
        story.append(Spacer(1, 30))
        
        # Executive Summary
        story.append(Paragraph("Executive Summary", self.styles['SectionTitle']))
        
        stats = analysis_results['statistics']
        summary_text = f"""
        <b>Total Expenses:</b> ₹{stats['total_expense']:,.2f}<br/>
        <b>Total Transactions:</b> {stats['total_transactions']}<br/>
        <b>Average Daily Expense:</b> ₹{stats['average_daily_expense']:,.2f}<br/>
        <b>Categories Analyzed:</b> {stats['unique_categories']}<br/>
        <b>Financial Health:</b> {analysis_results['ai_insights']['financial_health']}<br/>
        <b>Potential Monthly Savings:</b> ₹{analysis_results['savings_potential']['total_potential_saving']:,.2f}
        """
        story.append(Paragraph(summary_text, self.styles['Normal']))
        story.append(Spacer(1, 30))
        
        # Financial Overview
        story.append(Paragraph("Financial Overview", self.styles['SectionTitle']))
        
        overview_data = [
            ['Metric', 'Value'],
            ['Total Spending', f"₹{stats['total_expense']:,.2f}"],
            ['Average Transaction', f"₹{stats['average_daily_expense']:,.2f}"],
            ['Largest Expense', f"₹{stats['max_expense']:,.2f}"],
            ['Smallest Expense', f"₹{stats['min_expense']:,.2f}"],
            ['Spending Consistency', f"Std Dev: ₹{stats['std_expense']:,.2f}"]
        ]
        
        overview_table = Table(overview_data, colWidths=[3*inch, 2*inch])
        overview_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2C3E50')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ]))
        story.append(overview_table)
        story.append(Spacer(1, 30))
        
        # Category Breakdown
        story.append(Paragraph("Category Breakdown", self.styles['SectionTitle']))
        
        if not analysis_results['category_summary'].empty:
            cat_data = [['Category', 'Total Amount', 'Transactions', 'Average']]
            
            for category, row in analysis_results['category_summary'].iterrows():
                total = row['sum'] if 'sum' in row else row.iloc[0]
                count = row['count'] if 'count' in row else 0
                avg = row['mean'] if 'mean' in row else total / count if count > 0 else 0
                
                cat_data.append([
                    category,
                    f"₹{total:,.2f}",
                    str(int(count)),
                    f"₹{avg:,.2f}"
                ])
            
            # Sort by total amount
            cat_data[1:] = sorted(cat_data[1:], key=lambda x: float(x[1].replace('₹', '').replace(',', '')), reverse=True)
            
            cat_table = Table(cat_data, colWidths=[2*inch, 1.5*inch, 1.2*inch, 1.3*inch])
            cat_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#34495E')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#ECF0F1')),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
            ]))
            story.append(cat_table)
            story.append(Spacer(1, 30))
        
        # AI Insights
        story.append(Paragraph("AI Insights & Analysis", self.styles['SectionTitle']))
        
        ai_insights = analysis_results['ai_insights']
        
        # Spending Profile
        if 'cluster_labels' in ai_insights and ai_insights['cluster_labels']:
            profile_text = "<b>Spending Profile:</b> "
            for cluster, label in ai_insights['cluster_labels'].items():
                profile_text += f"• {label} "
            story.append(Paragraph(profile_text, self.styles['Normal']))
            story.append(Spacer(1, 12))
        
        # Needs vs Wants
        if 'needs_wants_summary' in ai_insights and not ai_insights['needs_wants_summary'].empty:
            nw_summary = ai_insights['needs_wants_summary']
            if 'Need' in nw_summary.index and 'Want' in nw_summary.index:
                needs_pct = nw_summary.loc['Need', 'percentage'] if 'percentage' in nw_summary.columns else 0
                wants_pct = nw_summary.loc['Want', 'percentage'] if 'percentage' in nw_summary.columns else 0
                
                nw_text = f"""
                <b>Needs vs Wants Analysis:</b><br/>
                • Needs: {needs_pct:.1f}% of total spending<br/>
                • Wants: {wants_pct:.1f}% of total spending<br/>
                <b>Assessment:</b> {ai_insights['financial_health']}
                """
                story.append(Paragraph(nw_text, self.styles['Highlight']))
                story.append(Spacer(1, 12))
        
        # Anomaly Detection
        if 'anomaly_count' in ai_insights:
            anomaly_text = f"<b>Anomaly Detection:</b> {ai_insights['anomaly_count']} suspicious transactions identified"
            story.append(Paragraph(anomaly_text, self.styles['Normal']))
            story.append(Spacer(1, 30))
        
        # Savings Recommendations
        story.append(Paragraph("Savings Recommendations", self.styles['SectionTitle']))
        
        savings = analysis_results['savings_potential']
        
        if savings['suggestions']:
            savings_text = f"""
            <b>Total Potential Savings:</b> ₹{savings['total_potential_saving']:,.2f}<br/>
            <b>New Possible Savings Rate:</b> {savings['new_possible_savings_rate']:.1f}%<br/><br/>
            <b>Top Recommendations:</b>
            """
            story.append(Paragraph(savings_text, self.styles['Normal']))
            story.append(Spacer(1, 12))
            
            for i, suggestion in enumerate(savings['suggestions'][:3], 1):
                rec_text = f"""
                <b>{i}. {suggestion['category']}</b><br/>
                Current: ₹{suggestion['current_spending']:,.2f} ({suggestion['percentage_of_total']}%)<br/>
                Potential Saving: ₹{suggestion['potential_saving']:,.2f}<br/>
                {suggestion['suggestion']}
                """
                story.append(Paragraph(rec_text, self.styles['Highlight']))
                story.append(Spacer(1, 8))
        else:
            story.append(Paragraph("No significant savings opportunities identified.", self.styles['Normal']))
        
        story.append(Spacer(1, 30))
        
        # Overspending Alerts
        overspending = analysis_results['overspending']
        if overspending:
            story.append(Paragraph("Overspending Alerts", self.styles['SectionTitle']))
            
            alert_text = "<b>Categories exceeding 30% of total spending:</b><br/>"
            for category, data in overspending.items():
                alert_text += f"• {category}: ₹{data['amount']:,.2f} ({data['percentage']}%)<br/>"
            
            story.append(Paragraph(alert_text, self.styles['Highlight']))
            story.append(Spacer(1, 30))
        
        # Top Expenses
        top_expenses = analysis_results['top_expenses']
        if not top_expenses.empty:
            story.append(Paragraph("Top 5 Largest Expenses", self.styles['SectionTitle']))
            
            top_data = [['Date', 'Category', 'Description', 'Amount']]
            for _, row in top_expenses.head().iterrows():
                top_data.append([
                    row['date'].strftime('%Y-%m-%d'),
                    row['category'],
                    row['description'][:30] + ('...' if len(row['description']) > 30 else ''),
                    f"₹{row['amount']:,.2f}"
                ])
            
            top_table = Table(top_data, colWidths=[1.2*inch, 1.2*inch, 2*inch, 1.2*inch])
            top_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#C0392B')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('ALIGN', (3, 1), (3, -1), 'RIGHT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 8),
                ('BACKGROUND', (0, 1), (-1, -1), colors.HexColor('#FDEDEC')),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ]))
            story.append(top_table)
            story.append(Spacer(1, 30))
        
        # Try to add visualizations
        try:
            story.append(Paragraph("Visual Summary", self.styles['SectionTitle']))
            story.append(Spacer(1, 12))
            
            # Add category pie chart if exists
            pie_chart_path = f"{visualizations_path}/category_pie_chart.png"
            if os.path.exists(pie_chart_path):
                img = Image(pie_chart_path, width=4*inch, height=3*inch)
                story.append(img)
                story.append(Spacer(1, 20))
            
            # Add monthly trend if exists
            trend_chart_path = f"{visualizations_path}/monthly_trend.png"
            if os.path.exists(trend_chart_path):
                img = Image(trend_chart_path, width=4*inch, height=3*inch)
                story.append(img)
                story.append(Spacer(1, 20))
        except:
            pass  # Skip if images can't be added
        
        # Footer
        story.append(Spacer(1, 40))
        footer_text = "Generated by AI-Powered Expense Analyzer • For personal financial management • Confidential"
        story.append(Paragraph(footer_text, self.styles['Footer']))
        
        # Build PDF
        doc.build(story)
        print(f"✅ PDF report generated: {filename}")
        return filename
    
    def generate_summary_report(self, analysis_results):
        """Generate a quick summary report (text format)"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.output_dir}/summary_report_{timestamp}.txt"
        
        with open(filename, 'w') as f:
            f.write("="*60 + "\n")
            f.write("EXPENSE ANALYSIS SUMMARY REPORT\n")
            f.write("="*60 + "\n\n")
            
            stats = analysis_results['statistics']
            
            f.write("FINANCIAL OVERVIEW:\n")
            f.write("-"*40 + "\n")
            f.write(f"Total Expenses: ₹{stats['total_expense']:,.2f}\n")
            f.write(f"Transactions: {stats['total_transactions']}\n")
            f.write(f"Average Daily: ₹{stats['average_daily_expense']:,.2f}\n")
            f.write(f"Categories: {stats['unique_categories']}\n\n")
            
            f.write("CATEGORY BREAKDOWN:\n")
            f.write("-"*40 + "\n")
            if not analysis_results['category_summary'].empty:
                for category, row in analysis_results['category_summary'].iterrows():
                    total = row['sum'] if 'sum' in row else row.iloc[0]
                    percent = (total / stats['total_expense'] * 100) if stats['total_expense'] > 0 else 0
                    f.write(f"{category:20} ₹{total:10,.2f} ({percent:5.1f}%)\n")
            f.write("\n")
            
            f.write("AI INSIGHTS:\n")
            f.write("-"*40 + "\n")
            ai_insights = analysis_results['ai_insights']
            f.write(f"Financial Health: {ai_insights['financial_health']}\n")
            
            if 'needs_ratio' in ai_insights:
                f.write(f"Needs/Wants Ratio: {ai_insights['needs_ratio']:.1f}% / {ai_insights.get('wants_ratio', 0):.1f}%\n")
            
            if 'cluster_labels' in ai_insights:
                f.write("Spending Profile: ")
                for cluster, label in ai_insights['cluster_labels'].items():
                    f.write(f"{label} ")
                f.write("\n")
            f.write("\n")
            
            f.write("SAVINGS OPPORTUNITIES:\n")
            f.write("-"*40 + "\n")
            savings = analysis_results['savings_potential']
            f.write(f"Total Potential: ₹{savings['total_potential_saving']:,.2f}\n")
            f.write(f"Savings Rate Improvement: {savings['new_possible_savings_rate']:.1f}%\n\n")
            
            if savings['suggestions']:
                f.write("Top Recommendations:\n")
                for i, suggestion in enumerate(savings['suggestions'][:3], 1):
                    f.write(f"{i}. {suggestion['category']}: Save ₹{suggestion['potential_saving']:,.2f}\n")
                f.write("\n")
            
            f.write("="*60 + "\n")
            f.write("Report generated on: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n")
            f.write("="*60 + "\n")
        
        print(f"✅ Summary report generated: {filename}")
        return filename