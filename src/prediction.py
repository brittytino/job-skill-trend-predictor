# prediction.py - Placeholder file
"""
Prediction Module
Generates future skill trend predictions
"""

import pandas as pd
import numpy as np
from pathlib import Path
import sys
import joblib
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

sys.path.append(str(Path(__file__).parent.parent))
from config.settings import PROCESSED_DATA_DIR, MODELS_DIR, FORECAST_YEARS, MODEL_NAME, SCALER_NAME

class SkillPredictor:
    """Predicts future skill trends"""
    
    def __init__(self):
        self.models_path = MODELS_DIR
        self.processed_data_path = PROCESSED_DATA_DIR
        self.model = None
        self.scaler = None
        self.skill_encoder = None
        self.feature_names = None
        self.load_model()
        
    def load_model(self):
        """Load trained model and preprocessing objects"""
        try:
            self.model = joblib.load(self.models_path / MODEL_NAME)
            self.scaler = joblib.load(self.models_path / SCALER_NAME)
            self.skill_encoder = joblib.load(self.models_path / 'skill_encoder.pkl')
            self.feature_names = joblib.load(self.models_path / 'feature_names.pkl')
        except FileNotFoundError:
            raise FileNotFoundError("Model files not found. Train the model first.")
    
    def get_latest_skill_data(self):
        """Get the most recent data for each skill"""
        features_file = self.processed_data_path / 'features_engineered.csv'
        df = pd.read_csv(features_file)
        df['date'] = pd.to_datetime(df['date'])
        
        # Get latest data point for each skill
        latest_data = df.sort_values('date').groupby('skill').tail(1)
        return latest_data
    
    def predict_future_trends(self, months_ahead=FORECAST_YEARS*12):
        """Predict skill trends for future months"""
        print(f"\n=== Predicting Trends for Next {months_ahead} Months ===\n")
        
        latest_data = self.get_latest_skill_data()
        predictions = []
        
        for skill in latest_data['skill'].unique():
            skill_data = latest_data[latest_data['skill'] == skill].iloc[0]
            
            # Encode skill
            skill_encoded = self.skill_encoder.transform([skill])[0]
            
            # Get last known date
            last_date = pd.to_datetime(skill_data['date'])
            
            # Predict for each future month
            for month_offset in range(1, months_ahead + 1):
                future_date = last_date + timedelta(days=30 * month_offset)
                
                # Prepare features
                features = {
                    'skill_encoded': skill_encoded,
                    'year': future_date.year,
                    'month': future_date.month,
                    'rolling_avg_3m': skill_data['rolling_avg_3m'],
                    'rolling_avg_6m': skill_data['rolling_avg_6m'],
                    'mom_growth': skill_data['mom_growth'],
                    'yoy_growth': skill_data['yoy_growth'],
                    'mean': skill_data['mean'],
                    'std': skill_data['std'],
                    'normalized_count': skill_data['normalized_count'],
                    'trend_strength': skill_data['trend_strength'],
                    'lag_1m': skill_data['count'],
                    'lag_2m': skill_data['lag_1m'],
                    'lag_3m': skill_data['lag_2m'],
                    'lag_6m': skill_data['lag_3m']
                }
                
                X = pd.DataFrame([features])[self.feature_names]
                X_scaled = self.scaler.transform(X)
                
                # Predict
                predicted_count = self.model.predict(X_scaled)[0]
                predicted_count = max(0, predicted_count)  # No negative predictions
                
                predictions.append({
                    'skill': skill,
                    'date': future_date,
                    'predicted_demand': predicted_count,
                    'months_ahead': month_offset
                })
        
        predictions_df = pd.DataFrame(predictions)
        
        # Calculate trend direction
        predictions_df = self.calculate_trend_direction(predictions_df)
        
        # Save predictions
        output_file = self.processed_data_path / 'future_predictions.csv'
        predictions_df.to_csv(output_file, index=False)
        print(f"✓ Predictions saved to {output_file}")
        
        return predictions_df
    
    def calculate_trend_direction(self, df):
        """Calculate if skill is rising, declining, or stable"""
        df = df.sort_values(['skill', 'date'])
        
        trend_results = []
        for skill in df['skill'].unique():
            skill_pred = df[df['skill'] == skill].copy()
            
            # Calculate overall trend slope
            x = np.arange(len(skill_pred))
            y = skill_pred['predicted_demand'].values
            slope = np.polyfit(x, y, 1)[0]
            
            # Categorize trend
            if slope > 0.5:
                trend = 'Rising'
                trend_score = min(slope * 10, 100)
            elif slope < -0.5:
                trend = 'Declining'
                trend_score = max(slope * 10, -100)
            else:
                trend = 'Stable'
                trend_score = 0
            
            for idx in skill_pred.index:
                trend_results.append({
                    'index': idx,
                    'trend': trend,
                    'trend_score': trend_score
                })
        
        trend_df = pd.DataFrame(trend_results).set_index('index')
        df['trend'] = trend_df['trend']
        df['trend_score'] = trend_df['trend_score']
        
        return df
    
    def get_top_trending_skills(self, n=10):
        """Get top N rising skills"""
        predictions = pd.read_csv(self.processed_data_path / 'future_predictions.csv')
        
        # Get average predictions for each skill
        avg_predictions = predictions.groupby('skill').agg({
            'predicted_demand': 'mean',
            'trend_score': 'first',
            'trend': 'first'
        }).reset_index()
        
        # Top rising skills
        rising = avg_predictions[avg_predictions['trend'] == 'Rising'].nlargest(n, 'trend_score')
        
        # Top declining skills
        declining = avg_predictions[avg_predictions['trend'] == 'Declining'].nsmallest(n, 'trend_score')
        
        return rising, declining

def main():
    """Run predictions"""
    predictor = SkillPredictor()
    predictions = predictor.predict_future_trends()
    
    print(f"\nGenerated predictions for {predictions['skill'].nunique()} skills")
    
    rising, declining = predictor.get_top_trending_skills()
    
    print("\n=== Top 10 Rising Skills ===")
    for idx, row in rising.iterrows():
        print(f"  {row['skill']}: +{row['trend_score']:.1f}")
    
    print("\n=== Top 10 Declining Skills ===")
    for idx, row in declining.iterrows():
        print(f"  {row['skill']}: {row['trend_score']:.1f}")
    
    print("\n✅ Prediction complete!")

if __name__ == "__main__":
    main()
