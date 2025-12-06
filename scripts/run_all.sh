#!/bin/bash
echo "Running Heart Disease Analysis Pipeline..."

###############################################################
# JOB 1: STATISTICAL ANALYSIS
###############################################################
echo "Job 1: Statistical Analysis..."
hdfs dfs -rm -r /user/hadoop/heart-disease/output/statistics 2>/dev/null

hadoop jar /opt/hadoop-3.2.1/share/hadoop/tools/lib/hadoop-streaming-*.jar \
    -files /opt/mapreduce/statistics/mapper.py,/opt/mapreduce/statistics/reducer.py \
    -mapper "python3 mapper.py" \
    -reducer "python3 reducer.py" \
    -input /user/hadoop/heart-disease/input/training/training_data.csv \
    -output /user/hadoop/heart-disease/output/statistics


###############################################################
# JOB 2: MODEL TRAINING
###############################################################
echo "Job 2: Model Training..."
hdfs dfs -rm -r /user/hadoop/heart-disease/models/naive_bayes 2>/dev/null

hadoop jar /opt/hadoop-3.2.1/share/hadoop/tools/lib/hadoop-streaming-*.jar \
    -files /opt/mapreduce/training/mapper.py,/opt/mapreduce/training/reducer.py \
    -mapper "python3 mapper.py" \
    -reducer "python3 reducer.py" \
    -input /user/hadoop/heart-disease/input/training/training_data.csv \
    -output /user/hadoop/heart-disease/models/naive_bayes


###############################################################
# JOB 3: PREDICTION
###############################################################
echo "Job 3: Prediction..."
hdfs dfs -rm -r /user/hadoop/heart-disease/output/predictions 2>/dev/null

hadoop jar /opt/hadoop-3.2.1/share/hadoop/tools/lib/hadoop-streaming-*.jar \
    -files /opt/mapreduce/prediction/mapper.py,/opt/mapreduce/prediction/reducer.py \
    -mapper "python3 mapper.py" \
    -reducer "python3 reducer.py" \
    -input /user/hadoop/heart-disease/input/test/test_data.csv \
    -output /user/hadoop/heart-disease/output/predictions


###############################################################
# SHOW RESULTS
###############################################################
echo "Results:"
hdfs dfs -cat /user/hadoop/heart-disease/output/predictions/part-00000

echo "Pipeline Complete!"
