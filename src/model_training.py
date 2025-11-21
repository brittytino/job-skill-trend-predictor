# model_training.py - Placeholder file
"""
Model Training Module
Trains machine learning models to predict skill trends
"""

import pandas as pd
import numpy as np
from pathlib import Path
import sys
import joblib
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.metrics import mean_squared_error, mean_absolute_error, r2_score
import warnings
warnings.filterwarnings('ignore')

sys.path.append(str(Path(__file__).parent.parent))
from config.settings import PROCESSED_DATA_DIR, MODELS_DIR, TEST_SIZE, RANDOM_STATE, MODEL_NAME, SCALER_NAME

class SkillTrendModel:
    """Trains and evaluates skill trend prediction model"""

    def __init__(self):
        self.processed_data_path = PROCESSED_DATA_DIR
        self.models_path = MODELS_DIR
        self.model = None
        self.scaler = None
        self.skill_encoder = None

    def load_data(self):
        """Load engineered features"""
        features_file = self.processed_data_path / 'features_engineered.csv'

        if not features_file.exists():
            raise FileNotFoundError("Feature data not found. Run feature engineering first.")

        df = pd.read_csv(features_file)
        return df

    def prepare_features(self, df):
        """Prepare features and target for training"""
        print("Preparing features for training...")

        # Encode skill names
        self.skill_encoder = LabelEncoder()
        df['skill_encoded'] = self.skill_encoder.fit_transform(df['skill'])

        # Select feature columns
        feature_cols = [
            'skill_encoded', 'year', 'month',
            'rolling_avg_3m', 'rolling_avg_6m',
            'mom_growth', 'yoy_growth',
            'mean', 'std', 'normalized_count', 'trend_strength',
            'lag_1m', 'lag_2m', 'lag_3m', 'lag_6m'
        ]

        X = df[feature_cols]
        y = df['count']  # Predicting future count

        # Save feature names
        self.feature_names = feature_cols

        return X, y

    def train_model(self, X, y):
        """Train the prediction model"""
        print("\n=== Training Model ===\n")

        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=TEST_SIZE, random_state=RANDOM_STATE
        )

        print(f"Training samples: {len(X_train)}")
        print(f"Testing samples: {len(X_test)}")

        # Scale features
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)

        # Train Gradient Boosting model (better for time series)
        print("\nTraining Gradient Boosting model...")
        self.model = GradientBoostingRegressor(
            n_estimators=100,
            learning_rate=0.1,
            max_depth=5,
            random_state=RANDOM_STATE,
            verbose=0
        )

        self.model.fit(X_train_scaled, y_train)

        # Evaluate
        train_pred = self.model.predict(X_train_scaled)
        test_pred = self.model.predict(X_test_scaled)

        train_rmse = np.sqrt(mean_squared_error(y_train, train_pred))
        test_rmse = np.sqrt(mean_squared_error(y_test, test_pred))
        train_r2 = r2_score(y_train, train_pred)
        test_r2 = r2_score(y_test, test_pred)

        print(f"\n=== Model Performance ===")
        print(f"Train RMSE: {train_rmse:.2f}")
        print(f"Test RMSE: {test_rmse:.2f}")
        print(f"Train R²: {train_r2:.3f}")
        print(f"Test R²: {test_r2:.3f}")

        return self.model

    def save_model(self):
        """Save trained model and preprocessing objects"""
        print("\nSaving model...")

        # Save model
        model_path = self.models_path / MODEL_NAME
        joblib.dump(self.model, model_path)
        print(f"✓ Model saved to {model_path}")

        # Save scaler
        scaler_path = self.models_path / SCALER_NAME
        joblib.dump(self.scaler, scaler_path)
        print(f"✓ Scaler saved to {scaler_path}")

        # Save skill encoder
        encoder_path = self.models_path / 'skill_encoder.pkl'
        joblib.dump(self.skill_encoder, encoder_path)
        print(f"✓ Encoder saved to {encoder_path}")

        # Save feature names
        feature_path = self.models_path / 'feature_names.pkl'
        joblib.dump(self.feature_names, feature_path)
        print(f"✓ Feature names saved to {feature_path}")

    def train_pipeline(self):
        """Run complete training pipeline"""
        print("\n=== Starting Model Training Pipeline ===\n")

        # Load data
        df = self.load_data()

        # Prepare features
        X, y = self.prepare_features(df)

        # Train model
        self.train_model(X, y)

        # Save model
        self.save_model()

        print("\n✅ Model training complete!")

def main():
    """Run model training"""
    trainer = SkillTrendModel()
    trainer.train_pipeline()

if __name__ == "__main__":
    main()
