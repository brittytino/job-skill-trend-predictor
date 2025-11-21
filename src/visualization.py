"""
Visualization Module
Creates charts and graphs for skill trends
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))
from config.settings import PROCESSED_DATA_DIR

class TrendVisualizer:
    """Creates visualizations for skill trends"""
    
    def __init__(self):
        self.processed_data_path = PROCESSED_DATA_DIR
        sns.set_style('whitegrid')
        
    def load_data(self):
        """Load processed and prediction data"""
        historical = pd.read_csv(self.processed_data_path / 'monthly_trends.csv')
        historical['date'] = pd.to_datetime(historical['date'])
        
        predictions = pd.read_csv(self.processed_data_path / 'future_predictions.csv')
        predictions['date'] = pd.to_datetime(predictions['date'])
        
        return historical, predictions
    
    def create_skill_timeline(self, skill_name):
        """Create timeline chart for a specific skill"""
        historical, predictions = self.load_data()
        
        hist_skill = historical[historical['skill'] == skill_name.lower()]
        pred_skill = predictions[predictions['skill'] == skill_name.lower()]
        
        fig = go.Figure()
        
        # Historical data
        fig.add_trace(go.Scatter(
            x=hist_skill['date'],
            y=hist_skill['count'],
            mode='lines+markers',
            name='Historical',
            line=dict(color='#3498db', width=2)
        ))
        
        # Predictions
        fig.add_trace(go.Scatter(
            x=pred_skill['date'],
            y=pred_skill['predicted_demand'],
            mode='lines+markers',
            name='Predicted',
            line=dict(color='#e74c3c', width=2, dash='dash')
        ))
        
        fig.update_layout(
            title=f'Skill Trend: {skill_name.title()}',
            xaxis_title='Date',
            yaxis_title='Demand (Job Postings)',
            hovermode='x unified',
            template='plotly_white'
        )
        
        return fig
    
    def create_top_skills_chart(self, n=15):
        """Create bar chart of top skills"""
        historical, _ = self.load_data()
        
        top_skills = historical.groupby('skill')['count'].sum().nlargest(n)
        
        fig = px.bar(
            x=top_skills.values,
            y=top_skills.index,
            orientation='h',
            title=f'Top {n} Most In-Demand Skills',
            labels={'x': 'Total Job Postings', 'y': 'Skill'},
            color=top_skills.values,
            color_continuous_scale='Viridis'
        )
        
        fig.update_layout(showlegend=False, template='plotly_white')
        
        return fig
    
    def create_trend_heatmap(self):
        """Create heatmap of skill trends over time"""
        historical, _ = self.load_data()
        
        # Get top 20 skills
        top_skills = historical.groupby('skill')['count'].sum().nlargest(20).index
        
        # Filter and pivot
        df_filtered = historical[historical['skill'].isin(top_skills)]
        pivot_data = df_filtered.pivot_table(
            values='count',
            index='skill',
            columns='date',
            aggfunc='sum',
            fill_value=0
        )
        
        fig = px.imshow(
            pivot_data,
            title='Skill Demand Heatmap (Top 20 Skills)',
            labels=dict(x='Date', y='Skill', color='Demand'),
            color_continuous_scale='RdYlGn',
            aspect='auto'
        )
        
        return fig
    
    def create_trend_summary(self):
        """Create summary of rising, stable, and declining skills"""
        _, predictions = self.load_data()
        
        # Get latest trend for each skill
        latest_trends = predictions.groupby('skill')['trend'].first()
        trend_counts = latest_trends.value_counts()
        
        fig = px.pie(
            values=trend_counts.values,
            names=trend_counts.index,
            title='Skill Trend Distribution',
            color=trend_counts.index,
            color_discrete_map={
                'Rising': '#2ecc71',
                'Stable': '#3498db',
                'Declining': '#e74c3c'
            }
        )
        
        return fig

def main():
    """Test visualizations"""
    viz = TrendVisualizer()
    
    print("Creating visualizations...")
    
    # Create sample charts
    top_skills_fig = viz.create_top_skills_chart()
    trend_summary_fig = viz.create_trend_summary()
    
    print("✅ Visualizations created!")

if __name__ == "__main__":
    main()
