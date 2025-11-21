# feature_engineering.py - Placeholder file
"""
Feature Engineering Module
Creates features for machine learning model
"""

import pandas as pd
import numpy as np
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))
from config.settings import PROCESSED_DATA_DIR

class FeatureEngineer:
    """Creates features for trend prediction"""

    def __init__(self):
        self.processed_data_path = PROCESSED_DATA_DIR

    def create_time_features(self, df):
        """Create time-based features"""
        df = df.copy()

        # Create rolling averages
        df = df.sort_values(['skill', 'date'])

        # 3-month rolling average
        df['rolling_avg_3m'] = df.groupby('skill')['count'].transform(
            lambda x: x.rolling(window=3, min_periods=1).mean()
        )

        # 6-month rolling average
        df['rolling_avg_6m'] = df.groupby('skill')['count'].transform(
            lambda x: x.rolling(window=6, min_periods=1).mean()
        )

        # Month-over-month growth rate
        df['mom_growth'] = df.groupby('skill')['count'].pct_change()

        # Year-over-year comparison
        df['yoy_growth'] = df.groupby('skill')['count'].pct_change(periods=12)

        return df

    def create_statistical_features(self, df):
        """Create statistical features per skill"""
        df = df.copy()

        # Calculate per-skill statistics
        skill_stats = df.groupby('skill')['count'].agg([
            ('mean', 'mean'),
            ('std', 'std'),
            ('max', 'max'),
            ('min', 'min')
        ]).reset_index()

        df = df.merge(skill_stats, on='skill', how='left')

        # Normalize current count
        df['normalized_count'] = (df['count'] - df['mean']) / (df['std'] + 1e-6)

        # Trend strength
        df['trend_strength'] = df['rolling_avg_3m'] / (df['mean'] + 1e-6)

        return df

    def create_lag_features(self, df, lags=[1, 2, 3, 6]):
        """Create lagged features"""
        df = df.copy()
        df = df.sort_values(['skill', 'date'])

        for lag in lags:
            df[f'lag_{lag}m'] = df.groupby('skill')['count'].shift(lag)

        return df

    def prepare_training_data(self):
        """Prepare complete feature set for training"""
        print("\n=== Starting Feature Engineering ===\n")

        # Load processed data
        monthly_file = self.processed_data_path / 'monthly_trends.csv'
        if not monthly_file.exists():
            raise FileNotFoundError(f"Processed data not found. Run data cleaning first.")

        df = pd.read_csv(monthly_file)
        df['date'] = pd.to_datetime(df['date'])

        print(f"Loaded {len(df)} monthly trend records")

        # Create features
        print("Creating time-based features...")
        df = self.create_time_features(df)

        print("Creating statistical features...")
        df = self.create_statistical_features(df)

        print("Creating lag features...")
        df = self.create_lag_features(df)

        # Remove rows with NaN (from rolling/lag operations)
        df_clean = df.dropna()

        print(f"\nFeature engineering complete:")
        print(f"  Total features: {len(df_clean.columns)}")
        print(f"  Training samples: {len(df_clean)}")

        # Save engineered features
        output_file = self.processed_data_path / 'features_engineered.csv'
        df_clean.to_csv(output_file, index=False)
        print(f"\n✓ Features saved to {output_file}")

        return df_clean

def main():
    """Run feature engineering"""
    engineer = FeatureEngineer()
    engineer.prepare_training_data()
    print("\n✅ Feature engineering complete!")

if __name__ == "__main__":
    main()
