# data_cleaning.py - Placeholder file
"""
Data Cleaning Module
Cleans and preprocesses raw job posting data
"""

import pandas as pd
import numpy as np
from datetime import datetime
from pathlib import Path
import sys
import re

sys.path.append(str(Path(__file__).parent.parent))
from config.settings import RAW_DATA_DIR, PROCESSED_DATA_DIR, MIN_SKILL_FREQUENCY

class DataCleaner:
    """Cleans and preprocesses job posting data"""

    def __init__(self):
        self.raw_data_path = RAW_DATA_DIR
        self.processed_data_path = PROCESSED_DATA_DIR

    def clean_job_data(self, df):
        """Clean and standardize job posting data"""
        print("Cleaning job data...")

        # Remove duplicates
        initial_count = len(df)
        df = df.drop_duplicates(subset=['job_id'])
        print(f"  Removed {initial_count - len(df)} duplicate records")

        # Handle missing values
        df = df.dropna(subset=['job_title', 'skills', 'posted_date'])

        # Standardize skills (lowercase, trim)
        df['skills'] = df['skills'].str.lower().str.strip()

        # Parse posted_date
        df['posted_date'] = pd.to_datetime(df['posted_date'])
        df['year'] = df['posted_date'].dt.year
        df['month'] = df['posted_date'].dt.month
        df['quarter'] = df['posted_date'].dt.quarter

        return df

    def extract_skills(self, df):
        """Extract individual skills from comma-separated lists"""
        print("Extracting skills...")

        skill_records = []

        for _, row in df.iterrows():
            skills = [s.strip() for s in row['skills'].split(',')]

            for skill in skills:
                if skill:  # Skip empty strings
                    skill_records.append({
                        'skill': skill,
                        'job_id': row['job_id'],
                        'date': row['posted_date'],
                        'year': row['year'],
                        'month': row['month'],
                        'quarter': row['quarter'],
                        'job_title': row['job_title'],
                        'experience_required': row.get('experience_required', 'Unknown')
                    })

        skills_df = pd.DataFrame(skill_records)
        print(f"  Extracted {len(skills_df)} skill instances")

        return skills_df

    def filter_rare_skills(self, skills_df):
        """Remove skills that appear less than MIN_SKILL_FREQUENCY times"""
        print(f"Filtering skills with frequency < {MIN_SKILL_FREQUENCY}...")

        skill_counts = skills_df['skill'].value_counts()
        valid_skills = skill_counts[skill_counts >= MIN_SKILL_FREQUENCY].index

        filtered_df = skills_df[skills_df['skill'].isin(valid_skills)]

        removed = len(skills_df) - len(filtered_df)
        print(f"  Removed {removed} instances of rare skills")
        print(f"  Retained {len(valid_skills)} unique skills")

        return filtered_df

    def aggregate_skill_trends(self, skills_df):
        """Aggregate skills by time period"""
        print("Aggregating skill trends...")

        # Monthly aggregation
        monthly_trends = skills_df.groupby(['skill', 'year', 'month']).size().reset_index(name='count')
        monthly_trends['date'] = pd.to_datetime(
            monthly_trends[['year', 'month']].assign(day=1)
        )

        # Quarterly aggregation
        quarterly_trends = skills_df.groupby(['skill', 'year', 'quarter']).size().reset_index(name='count')

        return monthly_trends, quarterly_trends

    def process_all_data(self):
        """Run complete data cleaning pipeline"""
        print("\n=== Starting Data Cleaning Pipeline ===\n")

        # Load raw data
        raw_file = self.raw_data_path / 'job_postings.csv'
        if not raw_file.exists():
            raise FileNotFoundError(f"Raw data not found at {raw_file}. Run data collection first.")

        df = pd.read_csv(raw_file)
        print(f"Loaded {len(df)} raw job postings")

        # Clean data
        df_clean = self.clean_job_data(df)

        # Extract skills
        skills_df = self.extract_skills(df_clean)

        # Filter rare skills
        skills_df = self.filter_rare_skills(skills_df)

        # Aggregate trends
        monthly_trends, quarterly_trends = self.aggregate_skill_trends(skills_df)

        # Save processed data
        df_clean.to_csv(self.processed_data_path / 'cleaned_jobs.csv', index=False)
        skills_df.to_csv(self.processed_data_path / 'skills_extracted.csv', index=False)
        monthly_trends.to_csv(self.processed_data_path / 'monthly_trends.csv', index=False)
        quarterly_trends.to_csv(self.processed_data_path / 'quarterly_trends.csv', index=False)

        print(f"\n✓ Cleaned data saved to {self.processed_data_path}")
        print(f"✓ Total unique skills: {skills_df['skill'].nunique()}")
        print(f"✓ Date range: {skills_df['date'].min()} to {skills_df['date'].max()}")

        return df_clean, skills_df, monthly_trends

def main():
    """Run data cleaning"""
    cleaner = DataCleaner()
    cleaner.process_all_data()
    print("\n✅ Data cleaning complete!")

if __name__ == "__main__":
    main()
