#!/usr/bin/env python3
"""
Statistical Analysis Mapper
Extracts features and emits key-value pairs for statistical calculations
"""

import sys
import csv

def main():
    """
    Map function: Reads CSV data and emits (feature_name, value) pairs
    """
    # Read from standard input
    reader = csv.reader(sys.stdin)
    
    # Skip header if present
    header = next(reader, None)
    if header and header[0] == 'age':
        # This was the header row, continue
        pass
    else:
        # Process this row as data
        process_row(header)
    
    # Process each row
    for row in reader:
        process_row(row)

def process_row(row):
    """
    Process a single row and emit feature statistics
    
    Args:
        row: List of values from CSV row
    """
    if not row or len(row) < 14:
        return
    
    try:
        # Define feature names
        features = [
            'age', 'sex', 'cp', 'trestbps', 'chol', 'fbs', 
            'restecg', 'thalach', 'exang', 'oldpeak', 
            'slope', 'ca', 'thal', 'target'
        ]
        
        # Emit each feature with its value and target class
        target = int(float(row[13]))
        
        for i, feature_name in enumerate(features[:-1]):  # Exclude target from features
            try:
                value = float(row[i])
                # Emit: feature_name \t value,target
                print("{}\t{},{}".format(feature_name, value, target))
            except (ValueError, IndexError):
                continue
        
        # Also emit target class counts
        print("target_count\t{},1".format(target))
        
    except Exception as e:
        # Skip malformed rows
        sys.stderr.write("Error processing row: {}\n".format(str(e)))
        return

if __name__ == "__main__":
    main()