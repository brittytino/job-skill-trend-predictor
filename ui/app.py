"""
Main Streamlit Application
User interface for Skill Trend Predictor
"""

import streamlit as st
import pandas as pd
import sys
from pathlib import Path
import json

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from src.data_collection import DataCollector
from src.data_cleaning import DataCleaner
from src.feature_engineering import FeatureEngineer
from src.model_training import SkillTrendModel
from src.prediction import SkillPredictor
from src.visualization import TrendVisualizer
from config.settings import APP_TITLE, PAGE_ICON, LAYOUT

# Page config
st.set_page_config(
    page_title=APP_TITLE,
    page_icon=PAGE_ICON,
    layout=LAYOUT,
    initial_sidebar_state="expanded"
)

# Load custom CSS
css_file = Path(__file__).parent / 'assets' / 'styles.css'
if css_file.exists():
    with open(css_file) as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

class SkillTrendApp:
    """Main application class"""
    
    def __init__(self):
        self.initialize_session_state()
        
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'data_collected' not in st.session_state:
            st.session_state.data_collected = False
        if 'model_trained' not in st.session_state:
            st.session_state.model_trained = False
        if 'predictions_generated' not in st.session_state:
            st.session_state.predictions_generated = False
    
    def render_sidebar(self):
        """Render sidebar with navigation and controls"""
        st.sidebar.title("📊 Navigation")
        
        page = st.sidebar.radio(
            "Go to",
            ["🏠 Home", "📈 Dashboard", "🔍 Skill Search", "⚙️ Data Pipeline", "ℹ️ About"]
        )
        
        st.sidebar.markdown("---")
        st.sidebar.markdown("### System Status")
        
        # Check data status
        data_path = Path(__file__).parent.parent / 'data' / 'raw' / 'job_postings.csv'
        model_path = Path(__file__).parent.parent / 'data' / 'models' / 'skill_trend_model.pkl'
        pred_path = Path(__file__).parent.parent / 'data' / 'processed' / 'future_predictions.csv'
        
        st.sidebar.info(f"📁 Data: {'✅' if data_path.exists() else '❌'}")
        st.sidebar.info(f"🤖 Model: {'✅' if model_path.exists() else '❌'}")
        st.sidebar.info(f"🔮 Predictions: {'✅' if pred_path.exists() else '❌'}")
        
        return page
    
    def render_home(self):
        """Render home page"""
        st.title("🎯 Skill Trend Predictor")
        st.markdown("### Predict Future Job Skill Trends with Data Science")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("#### 📊 Data-Driven")
            st.write("Analyzes real job market data to identify patterns")
        
        with col2:
            st.markdown("#### 🤖 ML Powered")
            st.write("Uses machine learning to forecast future trends")
        
        with col3:
            st.markdown("#### 📈 Actionable Insights")
            st.write("Provides clear visualizations for decision making")
        
        st.markdown("---")
        
        st.markdown("### 🚀 Getting Started")
        st.write("1. Go to **Data Pipeline** to collect and process data")
        st.write("2. Train the machine learning model")
        st.write("3. Generate predictions for future skill trends")
        st.write("4. Explore insights in the **Dashboard**")
        
        # Quick stats if data exists
        try:
            pred_path = Path(__file__).parent.parent / 'data' / 'processed' / 'future_predictions.csv'
            if pred_path.exists():
                df = pd.read_csv(pred_path)
                
                st.markdown("---")
                st.markdown("### 📊 Quick Stats")
                
                col1, col2, col3, col4 = st.columns(4)
                
                col1.metric("Total Skills Tracked", df['skill'].nunique())
                
                rising = len(df[df['trend'] == 'Rising']['skill'].unique())
                col2.metric("Rising Skills", rising, delta=f"+{rising}")
                
                declining = len(df[df['trend'] == 'Declining']['skill'].unique())
                col3.metric("Declining Skills", declining, delta=f"-{declining}")
                
                stable = len(df[df['trend'] == 'Stable']['skill'].unique())
                col4.metric("Stable Skills", stable)
        except:
            pass
    
    def render_dashboard(self):
        """Render main dashboard"""
        st.title("📈 Skill Trends Dashboard")
        
        try:
            viz = TrendVisualizer()
            
            # Top skills chart
            st.markdown("### 🏆 Most In-Demand Skills")
            fig = viz.create_top_skills_chart(15)
            st.plotly_chart(fig, use_container_width=True)
            
            # Trend distribution
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("### 📊 Trend Distribution")
                fig = viz.create_trend_summary()
                st.plotly_chart(fig, use_container_width=True)
            
            with col2:
                st.markdown("### 🔥 Top Rising Skills")
                predictor = SkillPredictor()
                rising, _ = predictor.get_top_trending_skills(10)
                
                for idx, row in rising.iterrows():
                    st.markdown(f"**{row['skill'].title()}** - Score: +{row['trend_score']:.1f}")
            
            # Heatmap
            st.markdown("### 🗺️ Skill Demand Heatmap")
            fig = viz.create_trend_heatmap()
            st.plotly_chart(fig, use_container_width=True)
            
        except FileNotFoundError:
            st.warning("⚠️ No data available. Please run the data pipeline first.")
            if st.button("Go to Data Pipeline"):
                st.session_state.page = "⚙️ Data Pipeline"
    
    def render_skill_search(self):
        """Render skill search page"""
        st.title("🔍 Skill Search & Analysis")
        
        try:
            viz = TrendVisualizer()
            historical, predictions = viz.load_data()
            
            # Get all unique skills
            all_skills = sorted(historical['skill'].unique())
            
            # Search box
            selected_skill = st.selectbox(
                "Select a skill to analyze:",
                all_skills,
                format_func=lambda x: x.title()
            )
            
            if selected_skill:
                # Get trend info
                skill_pred = predictions[predictions['skill'] == selected_skill]
                if not skill_pred.empty:
                    trend = skill_pred.iloc[0]['trend']
                    trend_score = skill_pred.iloc[0]['trend_score']
                    
                    # Display metrics
                    col1, col2, col3 = st.columns(3)
                    
                    col1.metric("Skill", selected_skill.title())
                    col2.metric("Trend", trend)
                    col3.metric("Trend Score", f"{trend_score:.1f}")
                
                # Timeline chart
                st.markdown("### 📈 Historical & Predicted Trend")
                fig = viz.create_skill_timeline(selected_skill)
                st.plotly_chart(fig, use_container_width=True)
                
                # Statistics
                st.markdown("### 📊 Statistics")
                hist_skill = historical[historical['skill'] == selected_skill]
                
                col1, col2, col3, col4 = st.columns(4)
                col1.metric("Average Demand", f"{hist_skill['count'].mean():.0f}")
                col2.metric("Peak Demand", f"{hist_skill['count'].max():.0f}")
                col3.metric("Min Demand", f"{hist_skill['count'].min():.0f}")
                col4.metric("Total Postings", f"{hist_skill['count'].sum():.0f}")
                
        except FileNotFoundError:
            st.warning("⚠️ No data available. Please run the data pipeline first.")
    
    def render_data_pipeline(self):
        """Render data pipeline page"""
        st.title("⚙️ Data Pipeline")
        st.write("Run the complete data pipeline to collect, process, and train the model.")
        
        st.markdown("---")
        
        # Step 1: Data Collection
        st.markdown("### 1️⃣ Data Collection")
        st.write("Collect job posting data from various sources")
        
        if st.button("🔄 Collect Data", key="collect"):
            with st.spinner("Collecting data..."):
                try:
                    collector = DataCollector()
                    df = collector.collect_from_job_portals()
                    st.success(f"✅ Collected {len(df)} job postings!")
                    st.session_state.data_collected = True
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        
        st.markdown("---")
        
        # Step 2: Data Cleaning
        st.markdown("### 2️⃣ Data Cleaning & Processing")
        st.write("Clean and preprocess the collected data")
        
        if st.button("🧹 Clean Data", key="clean"):
            with st.spinner("Cleaning data..."):
                try:
                    cleaner = DataCleaner()
                    cleaner.process_all_data()
                    st.success("✅ Data cleaned successfully!")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        
        st.markdown("---")
        
        # Step 3: Feature Engineering
        st.markdown("### 3️⃣ Feature Engineering")
        st.write("Create features for machine learning")
        
        if st.button("🔧 Engineer Features", key="features"):
            with st.spinner("Engineering features..."):
                try:
                    engineer = FeatureEngineer()
                    engineer.prepare_training_data()
                    st.success("✅ Features engineered successfully!")
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        
        st.markdown("---")
        
        # Step 4: Model Training
        st.markdown("### 4️⃣ Model Training")
        st.write("Train the machine learning model")
        
        if st.button("🤖 Train Model", key="train"):
            with st.spinner("Training model... This may take a minute..."):
                try:
                    trainer = SkillTrendModel()
                    trainer.train_pipeline()
                    st.success("✅ Model trained successfully!")
                    st.session_state.model_trained = True
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        
        st.markdown("---")
        
        # Step 5: Generate Predictions
        st.markdown("### 5️⃣ Generate Predictions")
        st.write("Generate future skill trend predictions")
        
        forecast_years = st.slider("Forecast Years", 1, 5, 3)
        
        if st.button("🔮 Generate Predictions", key="predict"):
            with st.spinner("Generating predictions..."):
                try:
                    predictor = SkillPredictor()
                    predictor.predict_future_trends(months_ahead=forecast_years*12)
                    st.success("✅ Predictions generated successfully!")
                    st.session_state.predictions_generated = True
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
        
        st.markdown("---")
        
        # Run All button
        st.markdown("### ⚡ Quick Start")
        if st.button("🚀 Run Complete Pipeline", key="run_all"):
            with st.spinner("Running complete pipeline..."):
                progress_bar = st.progress(0)
                
                try:
                    # Step 1
                    st.write("Step 1/5: Collecting data...")
                    collector = DataCollector()
                    collector.collect_from_job_portals()
                    progress_bar.progress(20)
                    
                    # Step 2
                    st.write("Step 2/5: Cleaning data...")
                    cleaner = DataCleaner()
                    cleaner.process_all_data()
                    progress_bar.progress(40)
                    
                    # Step 3
                    st.write("Step 3/5: Engineering features...")
                    engineer = FeatureEngineer()
                    engineer.prepare_training_data()
                    progress_bar.progress(60)
                    
                    # Step 4
                    st.write("Step 4/5: Training model...")
                    trainer = SkillTrendModel()
                    trainer.train_pipeline()
                    progress_bar.progress(80)
                    
                    # Step 5
                    st.write("Step 5/5: Generating predictions...")
                    predictor = SkillPredictor()
                    predictor.predict_future_trends()
                    progress_bar.progress(100)
                    
                    st.success("🎉 Complete pipeline executed successfully!")
                    st.balloons()
                    
                except Exception as e:
                    st.error(f"❌ Error: {str(e)}")
    
    def render_about(self):
        """Render about page"""
        st.title("ℹ️ About Skill Trend Predictor")
        
        st.markdown("""
        ### 🎯 Project Overview
        
        The **Skill Trend Predictor** is a data science application that helps students, employees, 
        and companies make informed decisions about skill development and hiring by predicting 
        future job market trends.
        
        ### 🔬 How It Works
        
        1. **Data Collection**: Gathers job posting data from multiple sources
        2. **Data Processing**: Cleans and standardizes the collected information
        3. **Feature Engineering**: Extracts meaningful patterns and trends
        4. **Machine Learning**: Trains predictive models using Gradient Boosting
        5. **Forecasting**: Generates future skill demand predictions
        6. **Visualization**: Presents insights through interactive charts
        
        ### 🛠️ Technology Stack
        
        - **Python**: Core programming language
        - **Pandas & NumPy**: Data processing and analysis
        - **Scikit-learn**: Machine learning algorithms
        - **Streamlit**: User interface framework
        - **Plotly**: Interactive visualizations
        
        ### 📊 Features
        
        - Real-time skill trend analysis
        - Future demand predictions (1-5 years)
        - Interactive dashboards and charts
        - Skill search and comparison
        - Trend categorization (Rising/Stable/Declining)
        
        ### 🎓 Use Cases
        
        - **Students**: Plan career paths based on future demand
        - **Professionals**: Identify skills to learn for career growth
        - **Companies**: Make data-driven hiring and training decisions
        - **Educators**: Design curricula aligned with industry needs
        
        ---
        
        **Version**: 1.0.0  
        **Built with**: Python 3.8+ and Streamlit
        """)
    
    def run(self):
        """Main application entry point"""
        page = self.render_sidebar()
        
        if page == "🏠 Home":
            self.render_home()
        elif page == "📈 Dashboard":
            self.render_dashboard()
        elif page == "🔍 Skill Search":
            self.render_skill_search()
        elif page == "⚙️ Data Pipeline":
            self.render_data_pipeline()
        elif page == "ℹ️ About":
            self.render_about()

def main():
    """Application entry point"""
    app = SkillTrendApp()
    app.run()

if __name__ == "__main__":
    main()
