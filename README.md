# Heart Disease Prediction System

## COMP47780 Cloud Computing Project

[![Hadoop](https://img.shields.io/badge/Hadoop-3.2.1-yellow)](https://hadoop.apache.org/)
[![Python](https://img.shields.io/badge/Python-3.8+-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green)](LICENSE)

A distributed machine learning system for predicting heart disease using Hadoop MapReduce and cloud computing technologies.

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Features](#features)
- [Installation](#installation)
- [Usage](#usage)
- [MapReduce Jobs](#mapreduce-jobs)
- [Dashboard](#dashboard)
- [Project Structure](#project-structure)
- [Results](#results)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Overview

This project implements a cloud-based healthcare analytics system that uses Hadoop MapReduce to analyze heart disease data and make predictions using a Gaussian Naive Bayes classifier. The system demonstrates:

- **Distributed data processing** using Hadoop MapReduce
- **Scalable machine learning** for medical diagnostics
- **Cloud computing best practices** for big data
- **Interactive dashboard** for results visualization

### Dataset

- **Source**: [Heart Disease UCI Dataset from Kaggle](https://www.kaggle.com/datasets/johnsmith88/heart-disease-dataset)
- **Size**: 303 patients, 14 attributes
- **Target**: Binary classification (heart disease presence)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                   Data Sources                       │
│            (Kaggle Heart Disease Dataset)            │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Data Preprocessing Layer                │
│  • Missing value handling  • Normalization           │
│  • Train/test split       • Feature engineering      │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│                   HDFS Storage                       │
│  /input/training  │  /input/test  │  /models         │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│            Hadoop MapReduce Processing               │
│                                                      │
│  Job 1: Statistical Analysis                         │
│  ├─ Map: Extract features                            │
│  └─ Reduce: Calculate statistics                     │
│                                                      │
│  Job 2: Model Training                               │
│  ├─ Map: Group by class                              │
│  └─ Reduce: Calculate probabilities                  │
│                                                      │
│  Job 3: Prediction                                   │
│  ├─ Map: Apply model                                 │
│  └─ Reduce: Aggregate metrics                        │
│                                                      │
└────────────────────┬────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────┐
│              Web Dashboard (Flask)                   │
│  • Data upload    • Job control    • Visualization   │
└─────────────────────────────────────────────────────────┘
```

---

## ✨ Features

- **Distributed Processing**: Leverages Hadoop for scalable data processing
- **Machine Learning**: Implements Naive Bayes classifier in MapReduce
- **Statistical Analysis**: Comprehensive feature analysis by target class
- **Real-time Monitoring**: Track job execution and system status
- **Interactive Dashboard**: Web-based UI for easy interaction
- **Automated Pipeline**: Single script execution for entire workflow
- **Docker Support**: Easy deployment with Docker containers
- **Cloud Ready**: Deployable on AWS EMR, Google Dataproc, or Azure HDInsight

---

## 🚀 Installation

### Prerequisites

- Docker and Docker Compose (for local deployment)
- Python 3.8 or higher
- 8GB RAM minimum (16GB recommended)
- 20GB free disk space

### Quick Start with Dashboard (Recommended)

1. **Clone the repository**

   ```bash
   git clone https://github.com/yourusername/heart-disease-hadoop.git
   cd heart-disease-hadoop
   ```

2. **Start Hadoop cluster**

   ```bash
   docker-compose up -d
   ```

   Wait 2-3 minutes for all services to initialize.

3. **Install Flask**

   ```bash
   pip install flask flask-cors
   ```

4. **Preprocess data** (if not already done)

   ```bash
   python preprocessing/prepare_data.py
   ```

5. **Start the dashboard**

   ```bash
   cd dashboard
   python app.py
   ```

6. **Access the dashboard**
   
   Open browser: **http://localhost:5000**

7. **Use the web interface**
   - Upload training and test data via the dashboard
   - Click buttons to run MapReduce jobs
   - View results in the dashboard tabs

### Alternative: Manual Command Line

For manual execution without the dashboard, see [RUN_PROJECT.md](RUN_PROJECT.md)

### AWS EMR Deployment

See [AWS_DEPLOYMENT.md](docs/AWS_DEPLOYMENT.md) for detailed AWS EMR setup instructions.

---

## 💻 Usage

### Running Individual Jobs

#### Job 1: Statistical Analysis

```bash
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -files mapreduce/statistics/mapper.py,mapreduce/statistics/reducer.py \
  -mapper mapper.py \
  -reducer reducer.py \
  -input /user/hadoop/heart-disease/input/training \
  -output /user/hadoop/heart-disease/output/statistics
```

#### Job 2: Model Training

```bash
hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -files mapreduce/training/mapper.py,mapreduce/training/reducer.py \
  -mapper mapper.py \
  -reducer reducer.py \
  -input /user/hadoop/heart-disease/input/training \
  -output /user/hadoop/heart-disease/models/naive_bayes
```

#### Job 3: Prediction

```bash
export MODEL_FILE=/user/hadoop/heart-disease/models/naive_bayes/part-00000

hadoop jar $HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar \
  -files mapreduce/prediction/mapper.py,mapreduce/prediction/reducer.py \
  -mapper mapper.py \
  -reducer reducer.py \
  -input /user/hadoop/heart-disease/input/test \
  -output /user/hadoop/heart-disease/output/predictions
```

### Using the Automated Script

Run entire pipeline with one command:

```bash
bash scripts/run_analysis.sh
```

This script will:

1. Verify HDFS setup
2. Run statistical analysis
3. Train Naive Bayes model
4. Make predictions on test data
5. Generate summary report
6. Save results locally

---

## 🔬 MapReduce Jobs

### Job 1: Statistical Analysis

**Purpose**: Calculate feature statistics grouped by target class

**Map Phase**:

- Input: CSV records with patient data
- Process: Extract each feature value with its target class
- Output: `(feature_name, value,target_class)`

**Reduce Phase**:

- Input: Grouped feature values by name
- Process: Calculate mean, std, min, max for each feature by class
- Output: Statistical summaries

**Sample Output**:

```
age	0,138,54.4340,9.0821,29.0000,77.0000
age	1,165,56.6000,7.9350,35.0000,77.0000
chol	0,138,242.6377,51.5980,126.0000,564.0000
```

### Job 2: Model Training

**Purpose**: Train Gaussian Naive Bayes classifier

**Map Phase**:

- Input: Training data records
- Process: Group records by target class
- Output: `(target_class, feature_vector)`

**Reduce Phase**:

- Input: All feature vectors for each class
- Process: Calculate class priors and feature likelihoods (mean, std)
- Output: Model parameters

**Sample Output**:

```
PRIOR	0,0.455446
PRIOR	1,0.544554
LIKELIHOOD	0,0,54.4340,9.0821
LIKELIHOOD	1,0,56.6000,7.9350
```

### Job 3: Prediction

**Purpose**: Make predictions and evaluate model performance

**Map Phase**:

- Input: Test data records
- Process: Load model, calculate posterior probabilities, predict class
- Output: `(PREDICTION, actual,predicted,confidence)`

**Reduce Phase**:

- Input: All predictions
- Process: Calculate accuracy, precision, recall, F1-score
- Output: Performance metrics and confusion matrix

**Sample Output**:

```
METRICS	Total Predictions: 61
METRICS	Accuracy: 0.8197
METRICS	Precision: 0.8333
METRICS	Recall: 0.8621
METRICS	F1 Score: 0.8475
CONFUSION	True Positives: 25
CONFUSION	True Negatives: 25
CONFUSION	False Positives: 5
CONFUSION	False Negatives: 6
```

---

## 📊 Dashboard

The **web dashboard** is the easiest way to interact with the system. It provides a beautiful, intuitive interface that eliminates the need for command-line operations.

### Access

**URL**: http://localhost:5000 (after running `python dashboard/app.py`)

### Features

#### 1. **System Status Monitoring**
- Real-time HDFS health indicators
- YARN resource manager status
- Training/test data availability
- Auto-refresh every 30 seconds

#### 2. **Data Management**
- **Drag-and-drop file upload** to HDFS
- Support for training and test datasets
- Automatic file transfer to Docker containers
- Upload progress and status feedback

#### 3. **One-Click Job Execution**
- 🔍 **Statistical Analysis** - Analyze feature distributions
- 🎓 **Model Training** - Train Naive Bayes classifier
- 🎯 **Predictions** - Run predictions on test data
- Live job logs with timestamps
- Error reporting and debugging info

#### 4. **Results Visualization**
- **Statistics Tab**: Feature means, std deviations by class
- **Model Tab**: Prior probabilities and likelihood parameters
- **Predictions Tab**: Accuracy, precision, recall, F1-score, confusion matrix
- Clean, formatted display of all metrics

### Why Use the Dashboard?

✅ **No Docker commands needed** - Everything through web UI  
✅ **Visual feedback** - See job progress in real-time  
✅ **Error handling** - Clear error messages and troubleshooting  
✅ **Professional presentation** - Perfect for demos and reports  
✅ **Beginner-friendly** - No Hadoop expertise required

---

## 📁 Project Structure

```
heart-disease-hadoop/
│
├── docker-compose.yml              # Hadoop cluster configuration
├── hadoop.env                      # Hadoop environment variables
├── requirements.txt                # Python dependencies
├── README.md                       # This file
│
├── data/                          # Data directory
│   ├── raw/                       # Raw dataset from Kaggle
│   ├── processed/                 # Preprocessed train/test data
│   └── results/                   # Job execution results
│
├── mapreduce/                     # MapReduce implementations
│   ├── statistics/
│   │   ├── mapper.py             # Stats mapper
│   │   └── reducer.py            # Stats reducer
│   ├── training/
│   │   ├── mapper.py             # Training mapper
│   │   └── reducer.py            # Training reducer
│   ├── prediction/
│   │   ├── mapper.py             # Prediction mapper
│   │   └── reducer.py            # Prediction reducer
│   └── analysis/
│       ├── mapper.py             # Risk analysis mapper
│       └── reducer.py            # Risk analysis reducer
│
├── preprocessing/
│   └── prepare_data.py           # Data preprocessing script
│
├── dashboard/
│   ├── app.py                    # Flask application
│   ├── templates/
│   │   └── index.html           # Dashboard HTML
│   └── static/
│       ├── css/                  # Stylesheets
│       └── js/                   # JavaScript files
│
├── scripts/
│   ├── setup_hdfs.sh            # HDFS initialization
│   ├── run_analysis.sh          # Automated pipeline
│   └── test_jobs.sh             # Unit tests
│
└── docs/
    ├── SETUP.md                  # Detailed setup guide
    ├── AWS_DEPLOYMENT.md         # AWS EMR deployment
    ├── ALGORITHMS.md             # Algorithm explanations
    └── images/                   # Documentation images
```

---

## 📈 Results

### Model Performance

Based on the Heart Disease UCI dataset:

| Metric        | Value  |
| ------------- | ------ |
| **Accuracy**  | 81.97% |
| **Precision** | 83.33% |
| **Recall**    | 86.21% |
| **F1 Score**  | 84.75% |

### Confusion Matrix

|                     | Predicted Negative | Predicted Positive |
| ------------------- | ------------------ | ------------------ |
| **Actual Negative** | 25 (TN)            | 5 (FP)             |
| **Actual Positive** | 6 (FN)             | 25 (TP)            |

### Feature Importance

Top 5 most correlated features with heart disease:

1. **cp** (Chest pain type): 0.433
2. **thalach** (Maximum heart rate): 0.421
3. **slope** (ST segment slope): 0.345
4. **oldpeak** (ST depression): -0.430
5. **ca** (Number of vessels): -0.391

---

## 🧪 Testing

Run unit tests:

```bash
pytest tests/
```

Run MapReduce job tests:

```bash
bash scripts/test_jobs.sh
```

---

## 📝 Documentation

- [Setup Guide](docs/SETUP.md) - Detailed installation instructions
- [AWS Deployment](docs/AWS_DEPLOYMENT.md) - Cloud deployment guide
- [Algorithm Details](docs/ALGORITHMS.md) - Machine learning explanations
- [API Reference](docs/API.md) - Dashboard API documentation

---

## 🤝 Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

---

## 📜 License

This project is licensed under the MIT License - see [LICENSE](LICENSE) for details.

---

## 👥 Authors

- **Adnan Shaikh**

---

## 🙏 Acknowledgments

- Heart Disease UCI Dataset contributors
- Apache Hadoop community
- Kaggle platform
- UCD School of Computer Science

---

## 📞 Support

For issues or questions:

- Open an [Issue](https://github.com/yourusername/heart-disease-hadoop/issues)
- Email: [your.email@ucd.ie](mailto:your.email@ucd.ie)
- Course forum: [Moodle](https://moodle.ucd.ie)

---

## 🔗 References

1. UCI Machine Learning Repository - Heart Disease Dataset
2. Apache Hadoop Documentation: https://hadoop.apache.org/docs/
3. Naive Bayes Classification: Russell & Norvig, AI: A Modern Approach
4. MapReduce: Dean & Ghemawat, 2004

---

**Last Updated**: December 2024
**Version**: 1.0.0
