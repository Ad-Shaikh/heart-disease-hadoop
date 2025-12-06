#!/usr/bin/env python3
"""
Naive Bayes Training Reducer
Calculates class priors and feature likelihoods for Gaussian Naive Bayes
"""

import sys
import math
from collections import defaultdict

def main():
    """
    Reduce function: Calculates Naive Bayes model parameters
    """
    class_data = defaultdict(list)
    
    # Collect all data by class
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        try:
            target, features = line.split('\t')
            target = int(target)
            feature_values = [float(x) for x in features.split(',')]
            class_data[target].append(feature_values)
            
        except Exception as e:
            sys.stderr.write("Error processing line: {}\n".format(str(e)))
            continue
    
    # Calculate model parameters
    calculate_model_parameters(class_data)

def calculate_model_parameters(class_data):
    """
    Calculate and output Naive Bayes model parameters
    
    Args:
        class_data: Dictionary of class -> list of feature vectors
    """
    total_instances = sum(len(instances) for instances in class_data.values())
    num_features = len(class_data[0][0]) if 0 in class_data and class_data[0] else 0
    
    # Output: MODEL_INFO \t total_instances,num_features,num_classes
    num_classes = len(class_data)
    print("MODEL_INFO\t{},{},{}".format(total_instances, num_features, num_classes))
    
    # For each class, calculate prior and feature statistics
    for target_class, instances in class_data.items():
        n_instances = len(instances)
        prior = n_instances / total_instances
        
        # Output class prior: PRIOR \t class,probability
        print("PRIOR\t{},{:.6f}".format(target_class, prior))
        
        # Calculate mean and std for each feature
        if n_instances > 0 and instances:
            num_features = len(instances[0])
            
            for feature_idx in range(num_features):
                # Extract values for this feature
                feature_values = [inst[feature_idx] for inst in instances]
                
                mean = sum(feature_values) / n_instances
                
                # Calculate standard deviation
                variance = sum((x - mean) ** 2 for x in feature_values) / n_instances
                std = math.sqrt(variance) if variance > 0 else 0.001  # Avoid zero std
                
                # Output: LIKELIHOOD \t class,feature_idx,mean,std
                print("LIKELIHOOD\t{},{},{:.6f},{:.6f}".format(target_class, feature_idx, mean, std))

if __name__ == "__main__":
    main()