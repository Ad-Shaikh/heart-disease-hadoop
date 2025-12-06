#!/usr/bin/env python3
"""
Heart Disease Prediction Dashboard
Flask web application for interacting with Hadoop MapReduce system
"""

from flask import Flask, render_template, request, jsonify, send_file
import subprocess
import pandas as pd
import json
import os
from datetime import datetime

app = Flask(__name__)

# Configuration
HDFS_BASE = '/user/hadoop/heart-disease'
UPLOAD_FOLDER = 'uploads'
RESULTS_FOLDER = 'results'

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(RESULTS_FOLDER, exist_ok=True)

def run_hdfs_command(command):
    """
    Execute HDFS command inside Docker namenode container
    
    Args:
        command: HDFS command to execute
        
    Returns:
        Command output
    """
    try:
        # Execute command inside namenode container
        docker_cmd = f'docker exec namenode {command}'
        result = subprocess.run(
            docker_cmd,
            shell=True,
            capture_output=True,
            text=True,
            timeout=60
        )
        return {
            'success': result.returncode == 0,
            'output': result.stdout,
            'error': result.stderr
        }
    except Exception as e:
        return {
            'success': False,
            'output': '',
            'error': str(e)
        }

def run_mapreduce_job(job_name, mapper, reducer, input_path, output_path):
    """
    Submit a MapReduce job to Hadoop inside Docker container
    
    Args:
        job_name: Name of the job
        mapper: Path to mapper script (relative to project root)
        reducer: Path to reducer script (relative to project root)
        input_path: HDFS input path
        output_path: HDFS output path
        
    Returns:
        Job execution result
    """
    # Remove output directory if exists
    run_hdfs_command(f'hdfs dfs -rm -r {output_path}')
    
    # Get absolute paths for mapper and reducer
    import os
    project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    mapper_abs = os.path.join(project_root, mapper)
    reducer_abs = os.path.join(project_root, reducer)
    
    # Copy scripts to namenode container
    subprocess.run(f'docker cp "{mapper_abs}" namenode:/tmp/mapper.py', shell=True)
    subprocess.run(f'docker cp "{reducer_abs}" namenode:/tmp/reducer.py', shell=True)
    
    # Make scripts executable inside container
    run_hdfs_command('chmod +x /tmp/mapper.py /tmp/reducer.py')
    
    # Construct Hadoop streaming command to run inside container
    # Use python3 explicitly instead of relying on shebang
    cmd = f"""hadoop jar /opt/hadoop-3.2.1/share/hadoop/tools/lib/hadoop-streaming-3.2.1.jar \
      -files /tmp/mapper.py,/tmp/reducer.py \
      -mapper "python3 mapper.py" \
      -reducer "python3 reducer.py" \
      -input {input_path} \
      -output {output_path}"""
    
    print(f"Running MapReduce job: {job_name}")
    
    # Execute inside namenode container
    docker_cmd = f'docker exec namenode {cmd}'
    result = subprocess.run(
        docker_cmd,
        shell=True,
        capture_output=True,
        text=True,
        timeout=300
    )
    
    return {
        'success': result.returncode == 0,
        'job_name': job_name,
        'output': result.stdout,
        'error': result.stderr
    }

@app.route('/')
def index():
    """
    Main dashboard page
    """
    return render_template('index.html')

@app.route('/api/status')
def get_status():
    """
    Get system status
    """
    # Check HDFS status
    hdfs_status = run_hdfs_command('hdfs dfsadmin -report')
    
    # Check YARN status
    yarn_status = run_hdfs_command('yarn node -list')
    
    # Get data statistics
    data_stats = {}
    for data_type in ['training', 'test']:
        path = f'{HDFS_BASE}/input/{data_type}/'
        result = run_hdfs_command(f'hdfs dfs -count {path}')
        if result['success']:
            data_stats[data_type] = result['output']
    
    return jsonify({
        'hdfs_status': 'online' if hdfs_status['success'] else 'offline',
        'yarn_status': 'online' if yarn_status['success'] else 'offline',
        'data_stats': data_stats,
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/upload', methods=['POST'])
def upload_data():
    """
    Upload data file to HDFS via Docker container
    """
    if 'file' not in request.files:
        return jsonify({'success': False, 'error': 'No file provided'}), 400
    
    file = request.files['file']
    data_type = request.form.get('type', 'training')
    
    if file.filename == '':
        return jsonify({'success': False, 'error': 'No file selected'}), 400
    
    # Save file locally in dashboard/uploads
    local_path = os.path.join(UPLOAD_FOLDER, file.filename)
    file.save(local_path)
    
    try:
        # Copy file to namenode container
        container_path = f'/tmp/{file.filename}'
        copy_cmd = f'docker cp "{local_path}" namenode:{container_path}'
        copy_result = subprocess.run(copy_cmd, shell=True, capture_output=True, text=True)
        
        if copy_result.returncode != 0:
            return jsonify({
                'success': False,
                'error': f'Failed to copy to container: {copy_result.stderr}'
            })
        
        # Upload to HDFS from within container
        hdfs_path = f'{HDFS_BASE}/input/{data_type}/{file.filename}'
        result = run_hdfs_command(f'hdfs dfs -put -f {container_path} {hdfs_path}')
        
        # Clean up container temp file
        run_hdfs_command(f'rm {container_path}')
        
        return jsonify({
            'success': result['success'],
            'hdfs_path': hdfs_path,
            'message': 'File uploaded successfully' if result['success'] else result['error']
        })
    finally:
        # Clean up local file
        if os.path.exists(local_path):
            os.remove(local_path)


@app.route('/api/run/statistics', methods=['POST'])
def run_statistics():
    """
    Run statistical analysis MapReduce job
    """
    result = run_mapreduce_job(
        job_name='Statistical Analysis',
        mapper='mapreduce/statistics/mapper.py',
        reducer='mapreduce/statistics/reducer.py',
        input_path=f'{HDFS_BASE}/input/training/',
        output_path=f'{HDFS_BASE}/output/statistics'
    )
    
    if result['success']:
        # Fetch results
        stats_result = run_hdfs_command(f'hdfs dfs -cat {HDFS_BASE}/output/statistics/part-00000')
        result['data'] = parse_statistics(stats_result['output'])
    
    return jsonify(result)

@app.route('/api/run/training', methods=['POST'])
def run_training():
    """
    Run model training MapReduce job
    """
    result = run_mapreduce_job(
        job_name='Model Training',
        mapper='mapreduce/training/mapper.py',
        reducer='mapreduce/training/reducer.py',
        input_path=f'{HDFS_BASE}/input/training/',
        output_path=f'{HDFS_BASE}/models/naive_bayes'
    )
    
    if result['success']:
        # Fetch model parameters
        model_result = run_hdfs_command(f'hdfs dfs -cat {HDFS_BASE}/models/naive_bayes/part-00000')
        result['model'] = parse_model(model_result['output'])
    
    return jsonify(result)

@app.route('/api/run/prediction', methods=['POST'])
def run_prediction():
    """
    Run prediction MapReduce job
    """
    result = run_mapreduce_job(
        job_name='Prediction',
        mapper='mapreduce/prediction/mapper.py',
        reducer='mapreduce/prediction/reducer.py',
        input_path=f'{HDFS_BASE}/input/test/',
        output_path=f'{HDFS_BASE}/output/predictions'
    )
    
    if result['success']:
        # Fetch predictions
        pred_result = run_hdfs_command(f'hdfs dfs -cat {HDFS_BASE}/output/predictions/part-00000')
        result['predictions'] = parse_predictions(pred_result['output'])
    
    return jsonify(result)

@app.route('/api/results/<job_type>')
def get_results(job_type):
    """
    Fetch results for a specific job type
    """
    path_mapping = {
        'statistics': f'{HDFS_BASE}/output/statistics/part-00000',
        'model': f'{HDFS_BASE}/models/naive_bayes/part-00000',
        'predictions': f'{HDFS_BASE}/output/predictions/part-00000'
    }
    
    if job_type not in path_mapping:
        return jsonify({'success': False, 'error': 'Invalid job type'}), 400
    
    result = run_hdfs_command(f'hdfs dfs -cat {path_mapping[job_type]}')
    
    if not result['success']:
        return jsonify({'success': False, 'error': result['error']}), 500
    
    # Parse based on job type
    if job_type == 'statistics':
        data = parse_statistics(result['output'])
    elif job_type == 'model':
        data = parse_model(result['output'])
    elif job_type == 'predictions':
        data = parse_predictions(result['output'])
    
    return jsonify({'success': True, 'data': data})

def parse_statistics(output):
    """
    Parse statistical analysis output
    """
    stats = {}
    for line in output.strip().split('\n'):
        if '\t' in line:
            feature, values = line.split('\t')
            parts = values.split(',')
            if len(parts) == 6:
                stats[feature] = {
                    'class': int(parts[0]),
                    'count': int(parts[1]),
                    'mean': float(parts[2]),
                    'std': float(parts[3]),
                    'min': float(parts[4]),
                    'max': float(parts[5])
                }
    return stats

def parse_model(output):
    """
    Parse model training output
    """
    model = {'priors': {}, 'likelihoods': {}}
    
    for line in output.strip().split('\n'):
        if '\t' in line:
            key, values = line.split('\t')
            
            if key == 'PRIOR':
                class_label, prob = values.split(',')
                model['priors'][int(class_label)] = float(prob)
            
            elif key == 'LIKELIHOOD':
                parts = values.split(',')
                class_label = int(parts[0])
                feature_idx = int(parts[1])
                mean = float(parts[2])
                std = float(parts[3])
                
                if class_label not in model['likelihoods']:
                    model['likelihoods'][class_label] = {}
                
                model['likelihoods'][class_label][feature_idx] = {
                    'mean': mean,
                    'std': std
                }
    
    return model

def parse_predictions(output):
    """
    Parse prediction output
    """
    predictions = {
        'metrics': {},
        'confusion_matrix': {},
        'samples': []
    }
    
    for line in output.strip().split('\n'):
        if '\t' in line:
            key, values = line.split('\t')
            
            if key == 'METRICS':
                # Parse metrics like "Accuracy: 0.85"
                if ':' in values:
                    metric_name, metric_value = values.split(':')
                    predictions['metrics'][metric_name.strip()] = metric_value.strip()
            
            elif key == 'CONFUSION':
                # Parse confusion matrix values
                if ':' in values:
                    cm_name, cm_value = values.split(':')
                    predictions['confusion_matrix'][cm_name.strip()] = int(cm_value.strip())
            
            elif key == 'SAMPLE':
                # Parse sample predictions
                parts = values.split(',')
                if len(parts) == 4:
                    predictions['samples'].append({
                        'id': int(parts[0]),
                        'actual': int(parts[1]),
                        'predicted': int(parts[2]),
                        'confidence': float(parts[3])
                    })
    
    return predictions

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)