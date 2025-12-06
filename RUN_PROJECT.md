# 🚀 How to Run the Heart Disease Prediction System

This guide provides two methods to run the project:
1. **Web Dashboard** (Recommended) - Easy-to-use web interface
2. **Manual Commands** - Direct Docker/Hadoop commands

---

## Method 1: Web Dashboard (Recommended) 🎯

### Prerequisites
- Docker and Docker Compose running
- Python 3.8+ installed locally
- Flask installed (`pip install flask flask-cors`)

### Step 1: Start Hadoop Cluster

```powershell
# Start the Docker containers
docker-compose up -d

# Wait 2-3 minutes for services to initialize
# Verify all containers are healthy
docker ps
```

### Step 2: Start the Dashboard

```powershell
# Navigate to dashboard directory
cd dashboard

# Start Flask server
python app.py
```

The dashboard will start on **http://localhost:5000**

### Step 3: Use the Dashboard

1. **Open Browser**: Navigate to http://localhost:5000

2. **Check System Status**: 
   - Verify HDFS and YARN show "Online" (green indicators)
   - Check if training/test data is loaded

3. **Upload Data** (if not already loaded):
   - Click the upload area
   - Select `data/processed/training_data.csv`
   - Choose "Training Data" from dropdown
   - Click upload
   - Repeat for `test_data.csv` (select "Test Data")

4. **Run MapReduce Jobs**:
   - Click **🔍 Run Statistical Analysis**
   - Wait for completion (watch the log area)
   - Click **🎓 Train Naive Bayes Model**
   - Wait for completion
   - Click **🎯 Make Predictions**
   - Wait for completion

5. **View Results**:
   - Switch between tabs: Statistics, Model, Predictions
   - View performance metrics, confusion matrix, and model parameters

### Dashboard Features

- ✅ **Real-time Status Monitoring** - HDFS/YARN health checks
- ✅ **One-Click Job Execution** - No command-line needed
- ✅ **Live Job Logs** - See execution progress
- ✅ **Visual Results** - Formatted metrics and statistics
- ✅ **File Upload** - Easy data management

---

## Method 2: Manual Docker Commands

### Step 1: Start Cluster

```powershell
docker-compose up -d
```

### Step 2: Initialize HDFS

```powershell
# Create HDFS directories
docker exec namenode hdfs dfs -mkdir -p /user/hadoop/heart-disease/input/training
docker exec namenode hdfs dfs -mkdir -p /user/hadoop/heart-disease/input/test
docker exec namenode hdfs dfs -mkdir -p /user/hadoop/heart-disease/models
docker exec namenode hdfs dfs -mkdir -p /user/hadoop/heart-disease/output

# Copy data to container
docker cp data/processed/training_data.csv namenode:/tmp/
docker cp data/processed/test_data.csv namenode:/tmp/

# Upload to HDFS
docker exec namenode hdfs dfs -put -f /tmp/training_data.csv /user/hadoop/heart-disease/input/training/
docker exec namenode hdfs dfs -put -f /tmp/test_data.csv /user/hadoop/heart-disease/input/test/

# Verify
docker exec namenode hdfs dfs -ls /user/hadoop/heart-disease/input/training/
docker exec namenode hdfs dfs -ls /user/hadoop/heart-disease/input/test/
```

### Step 3: Run MapReduce Jobs

#### Job 1: Statistical Analysis

```powershell
docker exec namenode bash -c "hdfs dfs -rm -r /user/hadoop/heart-disease/output/statistics 2>/dev/null; hadoop jar /opt/hadoop-3.2.1/share/hadoop/tools/lib/hadoop-streaming-*.jar -files /opt/mapreduce/statistics/mapper.py,/opt/mapreduce/statistics/reducer.py -mapper 'python3 mapper.py' -reducer 'python3 reducer.py' -input /user/hadoop/heart-disease/input/training/training_data.csv -output /user/hadoop/heart-disease/output/statistics"
```

#### Job 2: Model Training

```powershell
docker exec namenode bash -c "hdfs dfs -rm -r /user/hadoop/heart-disease/models/naive_bayes 2>/dev/null; hadoop jar /opt/hadoop-3.2.1/share/hadoop/tools/lib/hadoop-streaming-*.jar -files /opt/mapreduce/training/mapper.py,/opt/mapreduce/training/reducer.py -mapper 'python3 mapper.py' -reducer 'python3 reducer.py' -input /user/hadoop/heart-disease/input/training/training_data.csv -output /user/hadoop/heart-disease/models/naive_bayes"
```

#### Job 3: Prediction

```powershell
docker exec namenode bash -c "hdfs dfs -rm -r /user/hadoop/heart-disease/output/predictions 2>/dev/null; hadoop jar /opt/hadoop-3.2.1/share/hadoop/tools/lib/hadoop-streaming-*.jar -files /opt/mapreduce/prediction/mapper.py,/opt/mapreduce/prediction/reducer.py -mapper 'python3 mapper.py' -reducer 'python3 reducer.py' -input /user/hadoop/heart-disease/input/test/test_data.csv -output /user/hadoop/heart-disease/output/predictions"
```

### Step 4: View Results

```powershell
# Statistics
docker exec namenode hdfs dfs -cat /user/hadoop/heart-disease/output/statistics/part-00000 | head -20

# Model
docker exec namenode hdfs dfs -cat /user/hadoop/heart-disease/models/naive_bayes/part-00000 | head -20

# Predictions and Metrics
docker exec namenode hdfs dfs -cat /user/hadoop/heart-disease/output/predictions/part-00000
```

### Step 5: Download Results (Optional)

```powershell
mkdir -p data/results

docker exec namenode hdfs dfs -get /user/hadoop/heart-disease/output/statistics/part-00000 /tmp/statistics.txt
docker exec namenode hdfs dfs -get /user/hadoop/heart-disease/models/naive_bayes/part-00000 /tmp/model.txt
docker exec namenode hdfs dfs -get /user/hadoop/heart-disease/output/predictions/part-00000 /tmp/predictions.txt

docker cp namenode:/tmp/statistics.txt data/results/
docker cp namenode:/tmp/model.txt data/results/
docker cp namenode:/tmp/predictions.txt data/results/
```

---

## Quick Reference

### Web UIs

- **Dashboard**: http://localhost:5000
- **HDFS NameNode**: http://localhost:9870
- **YARN ResourceManager**: http://localhost:8088

### Useful Commands

```powershell
# Check cluster status
docker ps

# View container logs
docker logs namenode
docker logs nodemanager

# Stop cluster
docker-compose down

# Restart cluster
docker-compose restart

# Stop dashboard (Ctrl+C in terminal)
```

---

## Troubleshooting

### Dashboard Issues

**Dashboard won't start**
```powershell
pip install flask flask-cors
cd dashboard
python app.py
```

**"Offline" status in dashboard**
- Wait 2-3 minutes after starting Docker containers
- Check: `docker ps` - all containers should be "healthy"
- Restart containers: `docker-compose restart`

**File upload fails**
- Ensure `dashboard/uploads` directory exists
- Check Docker containers are running
- Verify HDFS is accessible: `docker exec namenode hdfs dfs -ls /`

**MapReduce jobs fail**
- Check job logs in dashboard log area
- Verify Python is available: `docker exec nodemanager python3 --version`
- Ensure data is uploaded to HDFS

### Container Issues

**Containers won't start**
```powershell
docker-compose down -v
docker-compose up -d
```

**Port conflicts**
- Ensure ports 5000, 8088, 9870 are not in use
- Change dashboard port in `app.py` if needed

---

## Expected Results

| Metric | Value |
|--------|-------|
| **Accuracy** | ~82% |
| **Precision** | ~83% |
| **Recall** | ~86% |
| **F1 Score** | ~85% |

### Sample Output

**Statistics**: Feature means and standard deviations by class  
**Model**: Naive Bayes prior probabilities and likelihoods  
**Predictions**: Confusion matrix and performance metrics

---

## Tips

💡 **Use the dashboard** for easier interaction and better visualization  
💡 **Monitor job progress** in the YARN UI (http://localhost:8088)  
💡 **Check HDFS files** in the NameNode UI (http://localhost:9870)  
💡 **Save results** using the download commands for reporting

---

**Last Updated**: December 2024  
**Dashboard Version**: 1.0
