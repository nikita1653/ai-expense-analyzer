import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import os

class ExpenseVisualizer:
    def __init__(self, output_dir="reports/visualizations"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

        plt.style.use('seaborn-v0_8-darkgrid')
        sns.set_palette("husl")

    # -------------------- PIE CHART --------------------
    def create_category_pie_chart(self, category_summary, save=True):
        try:
            if category_summary.empty:
                return None

            data = category_summary.iloc[:, 0] if isinstance(category_summary, pd.DataFrame) else category_summary

            plot_data = pd.DataFrame({
                "category": data.index,
                "amount": data.values
            })

            fig = px.pie(
                plot_data,
                values="amount",
                names="category",
                title="Expense Distribution by Category",
                hole=0.35
            )

            if save:
                fig.write_html(f"{self.output_dir}/category_pie_chart.html")

            return fig

        except Exception as e:
            print(f"❌ Pie chart error: {e}")
            return None

    # -------------------- MONTHLY TREND --------------------
    def create_monthly_trend_chart(self, monthly_data, save=True):
        try:
            series = monthly_data.iloc[:, 0] if isinstance(monthly_data, pd.DataFrame) else monthly_data

            fig = px.line(
                x=series.index,
                y=series.values,
                title="Monthly Expense Trend",
                labels={"x": "Month", "y": "Amount (₹)"}
            )

            if save:
                fig.write_html(f"{self.output_dir}/monthly_trend.html")

            return fig

        except Exception as e:
            print(f"❌ Trend chart error: {e}")
            return None

    # -------------------- DASHBOARD (FIXED) --------------------
    def create_dashboard(self, df, category_summary, monthly_data, cluster_results=None):
        try:
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=[
                    "Category Distribution",
                    "Monthly Trend",
                    "Weekly Spending Pattern",
                    "Top Categories"
                ]
            )

            # PIE
            if not category_summary.empty:
                pie_data = category_summary.iloc[:, 0]
                fig.add_trace(
                    go.Pie(
                        labels=pie_data.index,
                        values=pie_data.values,
                        hole=0.4
                    ),
                    row=1, col=1
                )

            # MONTHLY TREND
            if not monthly_data.empty:
                series = monthly_data.iloc[:, 0]
                fig.add_trace(
                    go.Scatter(
                        x=series.index,
                        y=series.values,
                        mode="lines+markers"
                    ),
                    row=1, col=2
                )

            # WEEKLY PATTERN
            if "date" in df.columns:
                df["day"] = df["date"].dt.day_name()
                weekly = df.groupby("day")["amount"].sum()
                fig.add_trace(
                    go.Bar(x=weekly.index, y=weekly.values),
                    row=2, col=1
                )

            # TOP CATEGORIES
            top = category_summary.iloc[:, 0].nlargest(8)
            fig.add_trace(
                go.Bar(x=top.index, y=top.values),
                row=2, col=2
            )

            fig.update_layout(
                height=800,
                title_text="Expense Analysis Dashboard",
                title_x=0.5
            )

            fig.write_html(f"{self.output_dir}/dashboard.html")
            return fig

        except Exception as e:
            print(f"❌ Dashboard error: {e}")
            return None

    # -------------------- CLUSTER VISUAL (FIXED) --------------------
    def create_cluster_visualization(self, df, save=True):
        try:
            if "spending_cluster" not in df.columns:
                return None

            fig = px.scatter(
                df,
                x="date",
                y="amount",
                color=df["spending_cluster"].astype(str),
                hover_data=["category"],
                title="Spending Clusters"
            )

            if save:
                fig.write_html(f"{self.output_dir}/clusters.html")

            return fig

        except Exception as e:
            print(f"❌ Cluster visualization error: {e}")
            return None
