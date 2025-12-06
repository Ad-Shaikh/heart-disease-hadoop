#!/bin/bash
###############################################################################
# Heart Disease Prediction System - Automated Run Script
# This script automates the entire MapReduce pipeline
###############################################################################

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
HDFS_BASE="/user/hadoop/heart-disease"
HADOOP_STREAMING="$HADOOP_HOME/share/hadoop/tools/lib/hadoop-streaming-*.jar"
MAPREDUCE_DIR="/opt/mapreduce"

# Function to print colored messages
print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Function to check if HDFS directory exists
hdfs_dir_exists() {
    hdfs dfs -test -d "$1" 2>/dev/null
    return $?
}

# Function to clean HDFS output directory
clean_output_dir() {
    local dir=$1
    if hdfs_dir_exists "$dir"; then
        print_info "Cleaning output directory: $dir"
        hdfs dfs -rm -r "$dir" 2>/dev/null || true
    fi
}

# Function to run MapReduce job
run_mapreduce_job() {
    local job_name=$1
    local mapper=$2
    local reducer=$3
    local input=$4
    local output=$5
    
    print_info "Running MapReduce job: $job_name"
    
    # Clean output directory
    clean_output_dir "$output"
    
    # Run job
    hadoop jar $HADOOP_STREAMING \
        -files "$mapper","$reducer" \
        -mapper "$(basename $mapper)" \
        -reducer "$(basename $reducer)" \
        -input "$input" \
        -output "$output"
    
    if [ $? -eq 0 ]; then
        print_success "$job_name completed successfully"
        return 0
    else
        print_error "$job_name failed"
        return 1
    fi
}

# Function to display results
display_results() {
    local path=$1
    local title=$2
    
    print_info "Displaying results: $title"
    echo "----------------------------------------"
    hdfs dfs -cat "$path/part-00000" 2>/dev/null | head -20
    echo "----------------------------------------"
}

###############################################################################
# Main Execution
###############################################################################

echo "======================================================================="
echo "     Heart Disease Prediction System - MapReduce Pipeline"
echo "======================================================================="
echo ""

# Step 1: Verify HDFS setup
print_info "Step 1: Verifying HDFS setup..."

if ! hdfs_dir_exists "$HDFS_BASE/input/training"; then
    print_error "Training data directory not found: $HDFS_BASE/input/training"
    print_info "Please upload training data first"
    exit 1
fi

if ! hdfs_dir_exists "$HDFS_BASE/input/test"; then
    print_error "Test data directory not found: $HDFS_BASE/input/test"
    print_info "Please upload test data first"
    exit 1
fi

print_success "HDFS directories verified"
echo ""

# Step 2: Run Statistical Analysis
print_info "Step 2: Running Statistical Analysis..."
if run_mapreduce_job \
    "Statistical Analysis" \
    "$MAPREDUCE_DIR/statistics/mapper.py" \
    "$MAPREDUCE_DIR/statistics/reducer.py" \
    "$HDFS_BASE/input/training" \
    "$HDFS_BASE/output/statistics"; then
    
    display_results "$HDFS_BASE/output/statistics" "Statistics"
    echo ""
else
    exit 1
fi

# Step 3: Train Model
print_info "Step 3: Training Naive Bayes Model..."
if run_mapreduce_job \
    "Model Training" \
    "$MAPREDUCE_DIR/training/mapper.py" \
    "$MAPREDUCE_DIR/training/reducer.py" \
    "$HDFS_BASE/input/training" \
    "$HDFS_BASE/models/naive_bayes"; then
    
    display_results "$HDFS_BASE/models/naive_bayes" "Model Parameters"
    echo ""
else
    exit 1
fi

# Step 4: Make Predictions
print_info "Step 4: Making Predictions..."

# Set environment variable for model path
export MODEL_FILE="$HDFS_BASE/models/naive_bayes/part-00000"

if run_mapreduce_job \
    "Prediction" \
    "$MAPREDUCE_DIR/prediction/mapper.py" \
    "$MAPREDUCE_DIR/prediction/reducer.py" \
    "$HDFS_BASE/input/test" \
    "$HDFS_BASE/output/predictions"; then
    
    display_results "$HDFS_BASE/output/predictions" "Predictions"
    echo ""
else
    exit 1
fi

# Step 5: Extract and save results
print_info "Step 5: Extracting results to local filesystem..."

LOCAL_RESULTS_DIR="./results/$(date +%Y%m%d_%H%M%S)"
mkdir -p "$LOCAL_RESULTS_DIR"

# Download statistics
hdfs dfs -get "$HDFS_BASE/output/statistics/part-00000" \
    "$LOCAL_RESULTS_DIR/statistics.txt"

# Download model
hdfs dfs -get "$HDFS_BASE/models/naive_bayes/part-00000" \
    "$LOCAL_RESULTS_DIR/model.txt"

# Download predictions
hdfs dfs -get "$HDFS_BASE/output/predictions/part-00000" \
    "$LOCAL_RESULTS_DIR/predictions.txt"

print_success "Results saved to: $LOCAL_RESULTS_DIR"
echo ""

# Step 6: Generate summary report
print_info "Step 6: Generating summary report..."

REPORT_FILE="$LOCAL_RESULTS_DIR/summary_report.txt"

cat > "$REPORT_FILE" << EOF
================================================================================
Heart Disease Prediction System - Analysis Report
Generated: $(date)
================================================================================

1. STATISTICAL ANALYSIS
   - Training data analyzed for feature distributions
   - Results: $LOCAL_RESULTS_DIR/statistics.txt

2. MODEL TRAINING
   - Algorithm: Gaussian Naive Bayes
   - Training data: $HDFS_BASE/input/training
   - Model parameters: $LOCAL_RESULTS_DIR/model.txt

3. PREDICTIONS
   - Test data: $HDFS_BASE/input/test
   - Detailed results: $LOCAL_RESULTS_DIR/predictions.txt

4. PERFORMANCE METRICS
$(grep "METRICS" "$LOCAL_RESULTS_DIR/predictions.txt" | sed 's/METRICS\t/   /')

5. CONFUSION MATRIX
$(grep "CONFUSION" "$LOCAL_RESULTS_DIR/predictions.txt" | sed 's/CONFUSION\t/   /')

================================================================================
EOF

print_success "Summary report generated: $REPORT_FILE"
cat "$REPORT_FILE"
echo ""

# Step 7: Completion
echo "======================================================================="
print_success "Pipeline completed successfully!"
echo "======================================================================="
echo ""
print_info "Next steps:"
echo "  1. Review results in: $LOCAL_RESULTS_DIR"
echo "  2. Start the dashboard: python dashboard/app.py"
echo "  3. Access UI at: http://localhost:5000"
echo ""

exit 0