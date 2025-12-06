#!/usr/bin/env python3
"""
Prediction Mapper
Loads trained model and makes predictions on test data
"""

import sys
import csv
import math
import os

# Global variables to store model parameters
MODEL_PARAMS = {
    'priors': {},
    'likelihoods': {},
    'num_features': 0
}

def load_model():
    """
    Load the trained Naive Bayes model from HDFS
    This should be called once before processing data
    """
    # In a real implementation, you would read from HDFS
    # For now, we'll use command line or environment variables
    model_file = os.environ.get('MODEL_FILE', '/models/naive_bayes/part-00000')
    
    try:
        # Read model from HDFS using hdfs dfs -cat command
        # In production, use HDFS API or read from distributed cache
        import subprocess
        result = subprocess.run(
            ['hdfs', 'dfs', '-cat', model_file],
            capture_output=True,
            text=True
        )
        
        if result.returncode == 0:
            parse_model(result.stdout)
        else:
            sys.stderr.write("Warning: Could not load model from {}\n".format(model_file))
            # Use default parameters for demo
            use_default_model()
            
    except Exception as e:
        sys.stderr.write("Error loading model: {}\n".format(str(e)))
        use_default_model()

def use_default_model():
    """
    Use a simple default model for demonstration
    """
    # Simple model: 50/50 priors
    MODEL_PARAMS['priors'] = {0: 0.5, 1: 0.5}
    MODEL_PARAMS['num_features'] = 13
    
    # Initialize empty likelihoods
    for class_label in [0, 1]:
        for feature_idx in range(13):
            key = (class_label, feature_idx)
            MODEL_PARAMS['likelihoods'][key] = (0.0, 1.0)  # mean, std

def parse_model(model_text):
    """
    Parse model parameters from text
    
    Args:
        model_text: String containing model parameters
    """
    for line in model_text.split('\n'):
        line = line.strip()
        if not line:
            continue
        
        try:
            key, values = line.split('\t')
            
            if key == 'MODEL_INFO':
                parts = values.split(',')
                MODEL_PARAMS['num_features'] = int(parts[1])
                
            elif key == 'PRIOR':
                class_label, prob = values.split(',')
                MODEL_PARAMS['priors'][int(class_label)] = float(prob)
                
            elif key == 'LIKELIHOOD':
                parts = values.split(',')
                class_label = int(parts[0])
                feature_idx = int(parts[1])
                mean = float(parts[2])
                std = float(parts[3])
                MODEL_PARAMS['likelihoods'][(class_label, feature_idx)] = (mean, std)
                
        except Exception as e:
            sys.stderr.write("Error parsing model line: {}\n".format(str(e)))
            continue

def gaussian_probability(x, mean, std):
    """
    Calculate Gaussian probability density
    
    Args:
        x: Value
        mean: Mean of distribution
        std: Standard deviation
        
    Returns:
        Probability density
    """
    if std == 0:
        std = 0.001
    
    exponent = math.exp(-((x - mean) ** 2) / (2 * std ** 2))
    return (1 / (math.sqrt(2 * math.pi) * std)) * exponent

def predict(features):
    """
    Make prediction using Naive Bayes
    
    Args:
        features: List of feature values
        
    Returns:
        Tuple of (predicted_class, confidence)
    """
    class_probabilities = {}
    
    for class_label, prior in MODEL_PARAMS['priors'].items():
        # Start with log prior
        log_prob = math.log(prior)
        
        # Add log likelihoods for each feature
        for feature_idx, feature_value in enumerate(features):
            key = (class_label, feature_idx)
            if key in MODEL_PARAMS['likelihoods']:
                mean, std = MODEL_PARAMS['likelihoods'][key]
                prob = gaussian_probability(feature_value, mean, std)
                
                # Avoid log(0)
                if prob > 0:
                    log_prob += math.log(prob)
                else:
                    log_prob += -100  # Very small probability
        
        class_probabilities[class_label] = log_prob
    
    # Get class with highest probability
    predicted_class = max(class_probabilities, key=class_probabilities.get)
    
    # Calculate confidence (normalize probabilities)
    max_log_prob = class_probabilities[predicted_class]
    confidence = math.exp(max_log_prob - max(class_probabilities.values()))
    
    return predicted_class, confidence

def main():
    """
    Map function: Makes predictions on test data
    """
    # Load model once
    load_model()
    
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
    Process a single test instance and emit prediction
    
    Args:
        row: List of values from CSV row
    """
    if not row or len(row) < 14:
        return
    
    try:
        # Extract features and actual label
        features = [float(x) for x in row[:13]]
        actual = int(float(row[13]))
        
        # Make prediction
        predicted, confidence = predict(features)
        
        # Emit: prediction_result \t actual,predicted,confidence
        print("PREDICTION\t{},{},{:.4f}".format(actual, predicted, confidence))
        
    except Exception as e:
        sys.stderr.write("Error processing row: {}\n".format(str(e)))
        return

if __name__ == "__main__":
    main()