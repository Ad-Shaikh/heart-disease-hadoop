#!/usr/bin/env python3
"""
Statistical Analysis Reducer
Calculates mean, std, min, max for each feature by target class
"""

import sys
import math
from collections import defaultdict

def main():
    """
    Reduce function: Aggregates statistics for each feature
    """
    current_feature = None
    values_by_class = defaultdict(list)
    
    # Process each line from mapper
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        try:
            feature, value_target = line.split('\t')
            value, target = value_target.split(',')
            value = float(value)
            target = int(target)
            
            # If we've moved to a new feature, output stats for previous
            if current_feature and current_feature != feature:
                output_statistics(current_feature, values_by_class)
                values_by_class = defaultdict(list)
            
            current_feature = feature
            values_by_class[target].append(value)
            
        except Exception as e:
            sys.stderr.write("Error processing line: {}\n".format(str(e)))
            continue
    
    # Output final feature statistics
    if current_feature:
        output_statistics(current_feature, values_by_class)

def output_statistics(feature, values_by_class):
    """
    Calculate and output statistics for a feature
    
    Args:
        feature: Feature name
        values_by_class: Dictionary of target class -> list of values
    """
    for target_class, values in values_by_class.items():
        if not values:
            continue
        
        n = len(values)
        mean = sum(values) / n
        
        # Calculate standard deviation
        variance = sum((x - mean) ** 2 for x in values) / n
        std = math.sqrt(variance)
        
        min_val = min(values)
        max_val = max(values)
        
        # Output format: feature \t class,count,mean,std,min,max
        print("{}\t{},{},{:.4f},{:.4f},{:.4f},{:.4f}".format(feature, target_class, n, mean, std, min_val, max_val))

if __name__ == "__main__":
    main()