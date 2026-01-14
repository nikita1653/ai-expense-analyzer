from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest
import pandas as pd
import numpy as np
from datetime import datetime, timedelta

class AIInsights:
    def __init__(self, df):
        self.df = df.copy()
        if 'date' in self.df.columns:
            self.df['date'] = pd.to_datetime(self.df['date'])
        
    def cluster_spending_habits(self, n_clusters=3):
        """Cluster users based on spending habits using KMeans"""
        if self.df.empty or len(self.df) < n_clusters:
            return None
        
        try:
            # Prepare features
            features = pd.DataFrame()
            
            # Amount-based features
            features['amount'] = self.df['amount']
            features['amount_log'] = np.log1p(self.df['amount'])
            
            # Time-based features
            if 'date' in self.df.columns:
                features['hour'] = self.df['date'].dt.hour
                features['day_of_week'] = self.df['date'].dt.dayofweek
                features['day_of_month'] = self.df['date'].dt.day
                features['is_weekend'] = (self.df['date'].dt.dayofweek >= 5).astype(int)
            
            # Category encoding (one-hot for top categories)
            top_categories = self.df['category'].value_counts().head(5).index
            for cat in top_categories:
                features[f'cat_{cat}'] = (self.df['category'] == cat).astype(int)
            
            # Handle missing values
            features = features.fillna(features.mean())
            
            # Scale features
            scaler = StandardScaler()
            features_scaled = scaler.fit_transform(features)
            
            # Apply KMeans clustering
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            clusters = kmeans.fit_predict(features_scaled)
            
            # Analyze clusters
            self.df['spending_cluster'] = clusters
            
            cluster_analysis = {}
            for cluster_id in range(n_clusters):
                cluster_data = self.df[self.df['spending_cluster'] == cluster_id]
                cluster_analysis[cluster_id] = {
                    'size': len(cluster_data),
                    'avg_amount': cluster_data['amount'].mean(),
                    'total_amount': cluster_data['amount'].sum(),
                    'common_categories': cluster_data['category'].value_counts().head(3).index.tolist(),
                    'avg_transactions_per_day': len(cluster_data) / cluster_data['date'].nunique() if 'date' in cluster_data.columns else 0
                }
            
            # Assign meaningful labels
            cluster_labels = {}
            avg_amounts = [cluster_analysis[i]['avg_amount'] for i in range(n_clusters)]
            
            if n_clusters == 3:
                # Sort by average amount
                sorted_indices = np.argsort(avg_amounts)
                labels = ['Low Spender', 'Moderate Spender', 'High Spender']
                for idx, label_idx in enumerate(sorted_indices):
                    cluster_labels[label_idx] = labels[idx]
            else:
                # Generic labeling
                for i in range(n_clusters):
                    if avg_amounts[i] < np.percentile(avg_amounts, 33):
                        cluster_labels[i] = "Conservative Spender"
                    elif avg_amounts[i] < np.percentile(avg_amounts, 66):
                        cluster_labels[i] = "Balanced Spender"
                    else:
                        cluster_labels[i] = "Aggressive Spender"
            
            return {
                'clusters': clusters,
                'cluster_analysis': cluster_analysis,
                'cluster_labels': cluster_labels,
                'centroids': kmeans.cluster_centers_,
                'model': kmeans
            }
            
        except Exception as e:
            print(f"❌ Error in clustering: {str(e)}")
            return None
    
    def predict_future_expenses(self, forecast_days=30):
        """Simple forecast of future expenses based on historical data"""
        if self.df.empty or len(self.df) < 7:
            return None
        
        try:
            df = self.df.copy()
            
            # Ensure we have date column
            if 'date' not in df.columns:
                print("❌ Date column not found for forecasting")
                return None
            
            df.set_index('date', inplace=True)
            
            # Resample to daily frequency
            daily_expenses = df['amount'].resample('D').sum().fillna(0)
            
            if len(daily_expenses) < 7:
                return None
            
            # Simple moving average forecast
            window = min(7, len(daily_expenses) // 2)
            last_values = daily_expenses.iloc[-window:].values
            
            # Weighted average (more recent = higher weight)
            weights = np.arange(1, len(last_values) + 1)
            weights = weights / weights.sum()
            
            weighted_avg = np.sum(last_values * weights)
            forecast = weighted_avg * forecast_days
            
            # Calculate confidence interval
            std_dev = daily_expenses.std()
            if std_dev > 0:
                margin_error = 1.96 * std_dev * np.sqrt(forecast_days)
                confidence_interval = {
                    'lower': max(0, forecast - margin_error),
                    'upper': forecast + margin_error
                }
            else:
                confidence_interval = {'lower': forecast * 0.8, 'upper': forecast * 1.2}
            
            # Calculate trend
            if len(daily_expenses) >= 14:
                recent_avg = daily_expenses.iloc[-7:].mean()
                previous_avg = daily_expenses.iloc[-14:-7].mean()
                if previous_avg > 0:
                    trend_percent = ((recent_avg - previous_avg) / previous_avg) * 100
                    trend = 'increasing' if trend_percent > 5 else 'decreasing' if trend_percent < -5 else 'stable'
                else:
                    trend = 'stable'
            else:
                trend = 'unknown'
            
            return {
                'forecast_amount': round(forecast, 2),
                'daily_average': round(weighted_avg, 2),
                'confidence_interval': confidence_interval,
                'trend': trend,
                'forecast_period_days': forecast_days,
                'last_data_date': df.index.max().strftime('%Y-%m-%d')
            }
            
        except Exception as e:
            print(f"❌ Error in forecasting: {str(e)}")
            return None
    
    def detect_fraud_patterns(self, contamination=0.1):
        """Detect potential fraud patterns using Isolation Forest"""
        if self.df.empty or len(self.df) < 10:
            return {
                'suspicious_transactions': pd.DataFrame(),
                'anomaly_count': 0,
                'anomaly_rate': 0
            }
        
        try:
            # Prepare features for anomaly detection
            features = pd.DataFrame()
            
            # Basic features
            features['amount'] = self.df['amount']
            features['amount_log'] = np.log1p(self.df['amount'])
            
            # Time-based features
            if 'date' in self.df.columns:
                features['hour'] = self.df['date'].dt.hour
                features['day_of_week'] = self.df['date'].dt.dayofweek
                features['day_of_month'] = self.df['date'].dt.day
            
            # Category frequency encoding
            category_freq = self.df['category'].value_counts(normalize=True)
            features['category_freq'] = self.df['category'].map(category_freq)
            
            # Handle missing values
            features = features.fillna(features.mean())
            
            # Scale features
            scaler = StandardScaler()
            features_scaled = scaler.fit_transform(features)
            
            # Use Isolation Forest for anomaly detection
            iso_forest = IsolationForest(
                contamination=contamination,
                random_state=42,
                n_estimators=100
            )
            
            anomaly_scores = iso_forest.fit_predict(features_scaled)
            
            # Mark anomalies (-1 indicates anomaly)
            self.df['is_anomaly'] = anomaly_scores == -1
            self.df['anomaly_score'] = iso_forest.score_samples(features_scaled)
            
            # Get suspicious transactions
            suspicious = self.df[self.df['is_anomaly']].copy()
            
            # Add suspicion reasons
            def get_suspicion_reason(row, features_df):
                reasons = []
                
                # Check amount
                amount_mean = features_df['amount'].mean()
                amount_std = features_df['amount'].std()
                if amount_std > 0:
                    z_score = abs(row['amount'] - amount_mean) / amount_std
                    if z_score > 3:
                        reasons.append(f"High amount (Z-score: {z_score:.1f})")
                
                # Check time (unusual hours)
                if 'hour' in features_df.columns:
                    if row['hour'] < 5 or row['hour'] > 23:
                        reasons.append(f"Unusual time ({int(row['hour'])}:00)")
                
                # Check category frequency
                if 'category_freq' in row:
                    if row['category_freq'] < 0.01:  # Rare category
                        reasons.append("Rare category")
                
                return "; ".join(reasons) if reasons else "Multiple unusual patterns"
            
            if not suspicious.empty:
                suspicious['suspicion_reason'] = suspicious.apply(
                    lambda x: get_suspicion_reason(x, features), axis=1
                )
            
            return {
                'suspicious_transactions': suspicious,
                'anomaly_count': len(suspicious),
                'anomaly_rate': (len(suspicious) / len(self.df)) * 100,
                'model': iso_forest,
                'features_used': features.columns.tolist()
            }
            
        except Exception as e:
            print(f"❌ Error in fraud detection: {str(e)}")
            return {
                'suspicious_transactions': pd.DataFrame(),
                'anomaly_count': 0,
                'error': str(e)
            }
    
    def categorize_spending_needs(self):
        """Categorize expenses into Needs vs Wants using AI"""
        if self.df.empty:
            return {
                'summary': pd.DataFrame(),
                'financial_health': 'Unknown',
                'needs_ratio': 0
            }
        
        # Define category classification
        needs_categories = ['Grocery', 'Utilities', 'Healthcare', 'Transportation', 
                           'Education', 'Rent', 'Insurance', 'Medicines']
        wants_categories = ['Entertainment', 'Shopping', 'Food', 'Dining', 
                           'Travel', 'Hobbies', 'Electronics', 'Gifts']
        
        def classify_expense(category):
            category_lower = str(category).lower()
            
            # Check for needs keywords
            need_keywords = ['grocery', 'utility', 'health', 'medical', 'transport', 
                            'education', 'rent', 'insurance', 'bill', 'necessary']
            for keyword in need_keywords:
                if keyword in category_lower:
                    return 'Need'
            
            # Check for wants keywords
            want_keywords = ['entertain', 'shop', 'movie', 'restaurant', 'dining',
                            'travel', 'hobby', 'game', 'luxury', 'gift']
            for keyword in want_keywords:
                if keyword in category_lower:
                    return 'Want'
            
            # Default classification based on predefined lists
            if category in needs_categories:
                return 'Need'
            elif category in wants_categories:
                return 'Want'
            else:
                # If not in lists, classify based on amount patterns
                category_data = self.df[self.df['category'] == category]
                if len(category_data) > 0:
                    avg_amount = category_data['amount'].mean()
                    # Higher average amounts might indicate wants
                    return 'Want' if avg_amount > 2000 else 'Need'
                return 'Other'
        
        self.df['expense_type'] = self.df['category'].apply(classify_expense)
        
        # Calculate summary
        summary = self.df.groupby('expense_type')['amount'].agg(['sum', 'count', 'mean']).round(2)
        total_amount = self.df['amount'].sum()
        
        if total_amount > 0:
            summary['percentage'] = (summary['sum'] / total_amount * 100).round(1)
        
        # Financial health assessment
        if 'Need' in summary.index:
            needs_amount = summary.loc['Need', 'sum']
            needs_ratio = (needs_amount / total_amount * 100) if total_amount > 0 else 0
            
            # Determine financial health based on 50/30/20 rule (needs/wants/savings)
            if needs_ratio <= 50:
                financial_health = "Excellent"
            elif needs_ratio <= 65:
                financial_health = "Good"
            elif needs_ratio <= 80:
                financial_health = "Needs Attention"
            else:
                financial_health = "Critical - High Needs Spending"
        else:
            needs_ratio = 0
            financial_health = "Cannot Assess"
        
        return {
            'summary': summary,
            'financial_health': financial_health,
            'needs_ratio': round(needs_ratio, 1),
            'wants_ratio': round(100 - needs_ratio, 1) if 'Want' in summary.index else 0
        }
    
    def generate_spending_recommendations(self):
        """Generate personalized spending recommendations"""
        if self.df.empty:
            return {
                'recommendations': [],
                'priority': 'low',
                'total_impact': 0
            }
        
        recommendations = []
        total_expense = self.df['amount'].sum()
        
        # Analyze category spending
        category_stats = self.df.groupby('category').agg({
            'amount': ['sum', 'count', 'mean', 'std'],
            'date': 'nunique'
        }).round(2)
        
        category_stats.columns = ['total', 'count', 'mean', 'std', 'unique_days']
        
        for category, stats in category_stats.iterrows():
            category_percent = (stats['total'] / total_expense * 100) if total_expense > 0 else 0
            
            # Recommendation 1: High spending categories
            if category_percent > 25:
                recommendations.append({
                    'type': 'high_spending',
                    'category': category,
                    'message': f"High spending in {category} ({category_percent:.1f}% of total)",
                    'suggestion': f"Review {category} expenses and look for alternatives",
                    'potential_saving': stats['total'] * 0.15,  # 15% saving potential
                    'priority': 'high'
                })
            
            # Recommendation 2: Frequent small transactions
            elif stats['count'] > 10 and stats['mean'] < 500:
                recommendations.append({
                    'type': 'frequent_small',
                    'category': category,
                    'message': f"Many small transactions in {category} ({stats['count']} transactions)",
                    'suggestion': f"Consider bundling {category} purchases",
                    'potential_saving': stats['count'] * 50,  # ₹50 saved per transaction
                    'priority': 'medium'
                })
            
            # Recommendation 3: High variability
            elif stats['std'] > stats['mean'] * 2:
                recommendations.append({
                    'type': 'high_variability',
                    'category': category,
                    'message': f"Inconsistent spending in {category}",
                    'suggestion': f"Set a budget for {category} to reduce variability",
                    'potential_saving': stats['std'] * 0.5,
                    'priority': 'medium'
                })
        
        # Analyze time patterns
        if 'date' in self.df.columns:
            daily_spending = self.df.groupby(self.df['date'].dt.date)['amount'].sum()
            if len(daily_spending) > 7:
                spending_std = daily_spending.std()
                spending_mean = daily_spending.mean()
                
                if spending_std > spending_mean * 1.5:
                    recommendations.append({
                        'type': 'irregular_spending',
                        'category': 'Overall',
                        'message': "Irregular daily spending patterns",
                        'suggestion': "Try to maintain consistent daily spending",
                        'potential_saving': spending_std * 0.3,
                        'priority': 'medium'
                    })
        
        # Sort by potential saving
        recommendations.sort(key=lambda x: x['potential_saving'], reverse=True)
        
        # Calculate total impact
        total_impact = sum(r['potential_saving'] for r in recommendations)
        
        return {
            'recommendations': recommendations[:5],  # Top 5 recommendations
            'priority': 'high' if any(r['priority'] == 'high' for r in recommendations) else 'medium',
            'total_impact': round(total_impact, 2),
            'impact_percentage': round((total_impact / total_expense * 100), 1) if total_expense > 0 else 0
        }