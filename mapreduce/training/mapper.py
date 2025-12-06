#!/usr/bin/env python3
"""
Naive Bayes Training Mapper
Groups training data by target class for probability calculations
"""

import sys
import csv

def main():
    """
    Map function: Emits (target_class, feature_vector) pairs
    """
    reader = csv.reader(sys.stdin)
    
    # Skip header
    header = next(reader, None)
    if header and header[0] == 'age':
        pass
    else:
        process_row(header)
    
    for row in reader:
        process_row(row)

def process_row(row):
    """
    Process a single training instance
    
    Args:
        row: List of values from CSV row
    """
    if not row or len(row) < 14:
        return
    
    try:
        # Extract target class
        target = int(float(row[13]))
        
        # Extract features (all except target)
        features = row[:13]
        
        # Emit: target_class \t feature_vector
        feature_str = ','.join(str(f) for f in features)
        print("{}\t{}".format(target, feature_str))
        
    except Exception as e:
        sys.stderr.write("Error processing row: {}\n".format(str(e)))
        return

if __name__ == "__main__":
    main()