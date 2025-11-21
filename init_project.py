#!/usr/bin/env python3
"""
Project Initialization Script
Creates the complete folder structure for Skill Trend Predictor
"""

import os
import json

def create_project_structure():
    """Create all necessary folders and files"""

    # Define the project structure
    structure = {
        'data': ['raw', 'processed', 'models'],
        'src': [],
        'ui': ['components', 'assets'],
        'notebooks': [],
        'config': [],
        'tests': []
    }

    # Create directories
    print("Creating project structure...")
    for main_dir, subdirs in structure.items():
        os.makedirs(main_dir, exist_ok=True)
        print(f"✓ Created {main_dir}/")

        for subdir in subdirs:
            path = os.path.join(main_dir, subdir)
            os.makedirs(path, exist_ok=True)
            print(f"  ✓ Created {path}/")

    # Create __init__.py files
    init_dirs = ['src', 'ui', 'ui/components', 'tests']
    for dir_name in init_dirs:
        init_file = os.path.join(dir_name, '__init__.py')
        with open(init_file, 'w') as f:
            f.write('"""Package initialization"""\n')
        print(f"✓ Created {init_file}")

    # Create placeholder files in data directories
    placeholder_files = [
        'data/raw/.gitkeep',
        'data/processed/.gitkeep',
        'data/models/.gitkeep'
    ]

    for file_path in placeholder_files:
        with open(file_path, 'w') as f:
            f.write('')
        print(f"✓ Created {file_path}")

    # Create data_sources.json config
    data_sources = {
        "job_portals": [
            {
                "name": "indeed",
                "url": "https://www.indeed.com",
                "enabled": True
            },
            {
                "name": "linkedin",
                "url": "https://www.linkedin.com/jobs",
                "enabled": True
            }
        ],
        "learning_platforms": [
            {
                "name": "coursera",
                "url": "https://www.coursera.org",
                "enabled": True
            }
        ],
        "update_frequency_days": 7
    }

    with open('config/data_sources.json', 'w') as f:
        json.dump(data_sources, f, indent=4)
    print("✓ Created config/data_sources.json")

    # Create UI config
    ui_config = {
        "app_name": "Skill Trend Predictor",
        "theme": "light",
        "default_forecast_years": 3,
        "chart_colors": {
            "rising": "#2ecc71",
            "declining": "#e74c3c",
            "stable": "#3498db"
        }
    }

    with open('ui/assets/config.json', 'w') as f:
        json.dump(ui_config, f, indent=4)
    print("✓ Created ui/assets/config.json")

    # Create basic CSS
    css_content = """/* Skill Trend Predictor Styles */
body {
    font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
}

.metric-card {
    background: white;
    padding: 20px;
    border-radius: 10px;
    box-shadow: 0 2px 4px rgba(0,0,0,0.1);
}

.trend-up {
    color: #2ecc71;
}

.trend-down {
    color: #e74c3c;
}

.trend-stable {
    color: #3498db;
}
"""

    with open('ui/assets/styles.css', 'w') as f:
        f.write(css_content)
    print("✓ Created ui/assets/styles.css")

    # Create essential Python files in 'src' folder
    src_files = [
        'src/data_collection.py',
        'src/data_cleaning.py',
        'src/feature_engineering.py',
        'src/model_training.py',
        'src/prediction.py',
        'src/visualization.py'
    ]
    for file_path in src_files:
        with open(file_path, 'w') as f:
            f.write(f"# {file_path.split('/')[-1]} - Placeholder file\n")
        print(f"✓ Created {file_path}")

    # Create the run.py file
    run_content = """#!/usr/bin/env python3
\"\"\"Main application launcher for Skill Trend Predictor\"\"\"

def main():
    print("Running Skill Trend Predictor...")

if __name__ == "__main__":
    main()
"""
    with open('run.py', 'w') as f:
        f.write(run_content)
    print("✓ Created run.py")

    # Create README.md
    readme_content = """# Skill Trend Predictor

This project predicts future skill trends by analyzing job postings, educational platforms, and skills data. It uses machine learning to predict which skills will be in demand in the future.

## Project Structure

- `data/`: Contains raw, processed data and saved models.
- `src/`: Source code for data collection, cleaning, model training, etc.
- `ui/`: Frontend application with dashboard and visualization components.
- `notebooks/`: Jupyter notebooks for data exploration and model testing.
- `config/`: Configuration files for the application.
- `tests/`: Unit tests for the project.

## Installation

1. Install dependencies: `pip install -r requirements.txt`
2. Run the application: `python run.py`

## Usage

1. Configure the data sources in `config/data_sources.json`.
2. Run the application with `python run.py`.

"""
    with open('README.md', 'w') as f:
        f.write(readme_content)
    print("✓ Created README.md")

    # Create basic test files
    test_files = [
        'tests/test_data_cleaning.py',
        'tests/test_model.py',
        'tests/test_prediction.py'
    ]
    for file_path in test_files:
        with open(file_path, 'w') as f:
            f.write(f"# {file_path.split('/')[-1]} - Placeholder test\n")
        print(f"✓ Created {file_path}")

    # Create a basic notebook for data exploration
    notebook_content = """# Data Exploration Notebook

This notebook will explore the dataset and provide insights for further analysis.

## Steps
1. Load and preview the data
2. Perform basic data cleaning
3. Visualize initial trends
"""
    with open('notebooks/data_exploration.ipynb', 'w') as f:
        f.write(notebook_content)
    print("✓ Created notebooks/data_exploration.ipynb")

    # Create a basic notebook for model testing
    model_testing_content = """# Model Testing Notebook

This notebook will evaluate different models and analyze their performance.

## Steps
1. Load processed data
2. Train models
3. Evaluate and compare models
"""
    with open('notebooks/model_testing.ipynb', 'w') as f:
        f.write(model_testing_content)
    print("✓ Created notebooks/model_testing.ipynb")

    print("\n✅ Project structure created successfully!")
    print("\nNext steps:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Run the application: python run.py")

if __name__ == "__main__":
    create_project_structure()
