#!/usr/bin/env python3
"""
Prediction Reducer
Aggregates predictions and calculates accuracy metrics
"""

import sys
from collections import defaultdict

def main():
    """
    Reduce function: Calculates accuracy and other metrics
    """
    predictions = []
    
    # Collect all predictions
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        
        try:
            key, values = line.split('\t')
            if key == 'PREDICTION':
                actual, predicted, confidence = values.split(',')
                predictions.append({
                    'actual': int(actual),
                    'predicted': int(predicted),
                    'confidence': float(confidence)
                })
        except Exception as e:
            sys.stderr.write("Error processing line: {}\n".format(str(e)))
            continue
    
    # Calculate metrics
    calculate_metrics(predictions)

def calculate_metrics(predictions):
    """
    Calculate and output performance metrics
    
    Args:
        predictions: List of prediction dictionaries
    """
    if not predictions:
        print("ERROR\tNo predictions available")
        return
    
    # Calculate confusion matrix
    true_positives = 0
    true_negatives = 0
    false_positives = 0
    false_negatives = 0
    correct = 0
    
    for pred in predictions:
        actual = pred['actual']
        predicted = pred['predicted']
        
        if actual == predicted:
            correct += 1
            if actual == 1:
                true_positives += 1
            else:
                true_negatives += 1
        else:
            if predicted == 1:
                false_positives += 1
            else:
                false_negatives += 1
    
    total = len(predictions)
    
    # Calculate metrics
    accuracy = correct / total if total > 0 else 0
    
    precision = true_positives / (true_positives + false_positives) if (true_positives + false_positives) > 0 else 0
    recall = true_positives / (true_positives + false_negatives) if (true_positives + false_negatives) > 0 else 0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
    
    # Output metrics
    print("METRICS\tTotal Predictions: {}".format(total))
    print("METRICS\tAccuracy: {:.4f}".format(accuracy))
    print("METRICS\tPrecision: {:.4f}".format(precision))
    print("METRICS\tRecall: {:.4f}".format(recall))
    print("METRICS\tF1 Score: {:.4f}".format(f1_score))
    print("CONFUSION\tTrue Positives: {}".format(true_positives))
    print("CONFUSION\tTrue Negatives: {}".format(true_negatives))
    print("CONFUSION\tFalse Positives: {}".format(false_positives))
    print("CONFUSION\tFalse Negatives: {}".format(false_negatives))
    
    # Output individual predictions for analysis
    for i, pred in enumerate(predictions[:20]):  # First 20 for sample
        print("SAMPLE\t{},{},{},{:.4f}".format(i, pred['actual'], pred['predicted'], pred['confidence']))

if __name__ == "__main__":
    main()