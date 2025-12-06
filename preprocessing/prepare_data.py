#!/usr/bin/env python3
"""
Data Preprocessing Script
Prepares heart disease data for MapReduce processing
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import os

def load_data(input_path):
    """
    Load the raw heart disease dataset
    
    Args:
        input_path: Path to raw CSV file
        
    Returns:
        DataFrame with loaded data
    """
    print(f"Loading data from {input_path}...")
    
    # Try different common names for the dataset
    possible_files = [
        'heart.csv',
        'heart_disease.csv',
        'heart_disease_uci.csv'
    ]
    
    df = None
    for filename in possible_files:
        filepath = os.path.join(input_path, filename)
        if os.path.exists(filepath):
            df = pd.read_csv(filepath)
            print(f"Loaded {filename}")
            break
    
    if df is None:
        raise FileNotFoundError(f"Could not find heart disease dataset in {input_path}")
    
    print(f"Dataset shape: {df.shape}")
    print(f"Columns: {list(df.columns)}")
    
    return df

def handle_missing_values(df):
    """
    Handle missing values in the dataset
    
    Args:
        df: Input DataFrame
        
    Returns:
        DataFrame with missing values handled
    """
    print("\nHandling missing values...")
    
    # Check for missing values
    missing_counts = df.isnull().sum()
    if missing_counts.sum() > 0:
        print(f"Missing values found:\n{missing_counts[missing_counts > 0]}")
        
        # Fill numeric columns with median
        numeric_columns = df.select_dtypes(include=[np.number]).columns
        for col in numeric_columns:
            if df[col].isnull().any():
                median_value = df[col].median()
                df[col].fillna(median_value, inplace=True)
                print(f"Filled {col} with median: {median_value}")
    else:
        print("No missing values found")
    
    return df

def normalize_features(df, target_column='target'):
    """
    Normalize feature values (except target)
    
    Args:
        df: Input DataFrame
        target_column: Name of target column
        
    Returns:
        DataFrame with normalized features
    """
    print("\nNormalizing features...")
    
    # Separate features and target
    X = df.drop(columns=[target_column])
    y = df[target_column]
    
    # Standardize features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Create new DataFrame
    df_normalized = pd.DataFrame(X_scaled, columns=X.columns)
    df_normalized[target_column] = y.values
    
    print("Feature normalization complete")
    print(f"Feature means: {df_normalized.drop(columns=[target_column]).mean().to_dict()}")
    
    return df_normalized

def split_data(df, test_size=0.2, random_state=42):
    """
    Split data into training and test sets
    
    Args:
        df: Input DataFrame
        test_size: Proportion of data for testing
        random_state: Random seed
        
    Returns:
        Tuple of (train_df, test_df)
    """
    print(f"\nSplitting data (train: {1-test_size:.0%}, test: {test_size:.0%})...")
    
    # Stratified split to maintain class distribution
    train_df, test_df = train_test_split(
        df,
        test_size=test_size,
        random_state=random_state,
        stratify=df['target']
    )
    
    print(f"Training set size: {len(train_df)}")
    print(f"Test set size: {len(test_df)}")
    print(f"Training class distribution:\n{train_df['target'].value_counts()}")
    print(f"Test class distribution:\n{test_df['target'].value_counts()}")
    
    return train_df, test_df

def save_data(train_df, test_df, output_path):
    """
    Save processed data to CSV files
    
    Args:
        train_df: Training DataFrame
        test_df: Test DataFrame
        output_path: Output directory path
    """
    print(f"\nSaving processed data to {output_path}...")
    
    # Create output directory if it doesn't exist
    os.makedirs(output_path, exist_ok=True)
    
    # Save without index, with header
    train_file = os.path.join(output_path, 'training_data.csv')
    test_file = os.path.join(output_path, 'test_data.csv')
    
    train_df.to_csv(train_file, index=False)
    test_df.to_csv(test_file, index=False)
    
    print(f"Saved training data to: {train_file}")
    print(f"Saved test data to: {test_file}")

def generate_statistics_report(df, output_path):
    """
    Generate a statistics report for the dataset
    
    Args:
        df: Input DataFrame
        output_path: Output directory path
    """
    print("\nGenerating statistics report...")
    
    report_file = os.path.join(output_path, 'data_statistics.txt')
    
    with open(report_file, 'w') as f:
        f.write("Heart Disease Dataset Statistics Report\n")
        f.write("=" * 50 + "\n\n")
        
        f.write(f"Total Records: {len(df)}\n")
        f.write(f"Total Features: {len(df.columns) - 1}\n\n")
        
        f.write("Class Distribution:\n")
        f.write(df['target'].value_counts().to_string())
        f.write("\n\n")
        
        f.write("Feature Statistics:\n")
        f.write(df.describe().to_string())
        f.write("\n\n")
        
        f.write("Correlation with Target:\n")
        correlations = df.corr()['target'].sort_values(ascending=False)
        f.write(correlations.to_string())
        f.write("\n")
    
    print(f"Statistics report saved to: {report_file}")

def main():
    """
    Main preprocessing pipeline
    """
    print("Heart Disease Data Preprocessing")
    print("=" * 50)
    
    # Define paths
    base_path = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(base_path)
    
    input_path = os.path.join(project_root, 'data', 'raw')
    output_path = os.path.join(project_root, 'data', 'processed')
    
    try:
        # Load data
        df = load_data(input_path)
        
        # Handle missing values
        df = handle_missing_values(df)
        
        # Normalize features
        df_normalized = normalize_features(df)
        
        # Split data
        train_df, test_df = split_data(df_normalized)
        
        # Save processed data
        save_data(train_df, test_df, output_path)
        
        # Generate statistics report
        generate_statistics_report(df, output_path)
        
        print("\n" + "=" * 50)
        print("Preprocessing complete!")
        print("=" * 50)
        
    except Exception as e:
        print(f"\nError during preprocessing: {str(e)}")
        raise

if __name__ == "__main__":
    main()