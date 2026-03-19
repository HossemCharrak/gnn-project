# Complete Execution Guide

## 📋 Step-by-Step Instructions

### Prerequisites Check

Before starting, ensure you have:

- ✅ Python 3.8 or higher (`python --version`)
- ✅ pip installed (`pip --version`)
- ✅ At least 2GB free disk space
- ✅ Internet connection (for dataset download)

---

## 🚀 Installation & Execution

### Step 1: Navigate to Project Directory

```bash
cd C:\Users\houss\Desktop\gnn-project
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

**This will install:**

- PyTorch (deep learning framework)
- PyTorch Geometric (graph neural networks)
- Pandas (data manipulation)
- NumPy (numerical computing)
- Matplotlib (visualization)
- scikit-learn (metrics)
- Requests (HTTP library)

**⏱ Expected time:** 2-5 minutes

### Step 3: Verify Installation

```bash
python test_installation.py
```

**Expected output:**

```
GNN RECOMMENDER SYSTEM - INSTALLATION TEST
======================================================================

Testing imports...
  ✓ PyTorch
  ✓ PyTorch Geometric
  ✓ Pandas
  ✓ NumPy
  ✓ Matplotlib
  ✓ scikit-learn
  ✓ Requests

✅ All packages installed correctly!

🎉 ALL TESTS PASSED! You're ready to run the project.
```

### Step 4: Run the Complete Pipeline

```bash
python main.py
```

**What happens:**

1. **Data Download** (~30 seconds first time)
   - Downloads MovieLens dataset from GroupLens
   - Extracts to `data/ml-latest-small/`
   - ~1MB download size

2. **Data Processing** (~10 seconds)
   - Loads ratings
   - Filters positive interactions
   - Creates bipartite graph
   - Splits train/val/test

3. **Model Training** (~5-10 minutes)
   - 20 epochs of training
   - Shows progress bar
   - Prints loss after each epoch
   - Periodic validation

4. **Evaluation** (~1-2 minutes)
   - Computes Recall@10, Recall@20
   - Computes Precision@10, Precision@20
   - Computes NDCG@10, NDCG@20

5. **Recommendations** (~5 seconds)
   - Generates recommendations for 3 random users
   - Shows top-10 movies for each

6. **Visualization** (~2 seconds)
   - Creates training loss plot
   - Creates metrics progression plot
   - Saves to `results/`

7. **Save Results** (~1 second)
   - Saves metrics to text file
   - Saves trained model

**⏱ Total time:** ~7-15 minutes (first run)

---

## 📊 Expected Output

### Console Output

```
======================================================================
LIGHTGCN RECOMMENDER SYSTEM
Graph Neural Networks for Movie Recommendation
======================================================================

Configuration:
  embedding_dim       : 64
  num_layers          : 3
  learning_rate       : 0.001
  num_epochs          : 20
  batch_size          : 1024
  num_negatives       : 1
  reg_lambda          : 1e-05
  min_rating          : 4.0

Using device: cpu

Step 1: Loading MovieLens dataset...
----------------------------------------------------------------------
Downloading MovieLens dataset...
Extracting dataset...
Dataset ready!
Loading ratings...
Total ratings: 100836
Positive interactions (rating >= 4.0): 55375
Number of users: 610
Number of items: 9724
Sparsity: 0.9333%
Train: 38811, Val: 4313, Test: 10834

Step 2: Creating LightGCN model...
----------------------------------------------------------------------
Total parameters: 628,096

Step 3: Training model...
----------------------------------------------------------------------

Epoch 1/20
  Loss: 0.6234
  Evaluating...
  Recall@10: 0.0234, Precision@10: 0.0156

Epoch 5/20
  Loss: 0.4123
  Evaluating...
  Recall@10: 0.0821, Precision@10: 0.0512

...

Epoch 20/20
  Loss: 0.2345
  Evaluating...
  Recall@10: 0.1543, Precision@10: 0.0932

======================================================================
Training completed!
======================================================================

Step 4: Final evaluation on test set...
----------------------------------------------------------------------
Evaluating: 100%|████████████████████| 610/610 [00:23<00:00, 25.87it/s]

==================================================
EVALUATION RESULTS
==================================================
Recall@10      : 0.1543
Precision@10   : 0.0932
NDCG@10        : 0.1876
Recall@20      : 0.2134
Precision@20   : 0.0687
NDCG@20        : 0.2089
==================================================

Step 5: Generating sample recommendations...
----------------------------------------------------------------------

======================================================================
RECOMMENDATION DEMO
======================================================================

======================================================================
TOP-10 RECOMMENDATIONS FOR USER 42
======================================================================

Rank   Item ID    Score      Title
----------------------------------------------------------------------
1      318        0.8234     Shawshank Redemption, The (1994)
2      858        0.7891     Godfather, The (1972)
3      527        0.7654     Schindler's List (1993)
4      750        0.7432     Dr. Strangelove (1964)
5      912        0.7201     Casablanca (1942)
6      1221       0.7098     Godfather: Part II, The (1974)
7      2019       0.6987     Seven Samurai (1954)
8      904        0.6876     Rear Window (1954)
9      923        0.6765     Citizen Kane (1941)
10     2959       0.6654     Fight Club (1999)
======================================================================

User 42 has previously interacted with 87 items.

...

Step 6: Creating visualizations...
----------------------------------------------------------------------
Training loss plot saved to results/training_loss.png
Metrics progression plot saved to results/metrics_progression.png

Step 7: Saving results...
----------------------------------------------------------------------
Results saved to results/results.txt
Model saved to results/lightgcn_model.pt

======================================================================
EXPERIMENT COMPLETED SUCCESSFULLY!
======================================================================

Summary:
  Final Loss: 0.2345
  Recall@10: 0.1543
  Precision@10: 0.0932
  NDCG@10: 0.1876
```

### Generated Files

After running, you'll find:

```
gnn-project/
│
├── data/
│   └── ml-latest-small/
│       ├── movies.csv
│       ├── ratings.csv
│       ├── tags.csv
│       └── links.csv
│
└── results/
    ├── training_loss.png          # Loss curve
    ├── metrics_progression.png    # Metrics over time
    ├── results.txt                # Detailed report
    └── lightgcn_model.pt          # Trained model (5-10 MB)
```

---

## 🧪 Testing Individual Components

You can test each module independently:

### Test Data Loader

```bash
python data_loader.py
```

### Test Model

```bash
python model.py
```

### Test Training

```bash
python train.py
```

### Test Evaluation

```bash
python evaluate.py
```

### Test Recommendations

```bash
python recommend.py
```

Each script includes a `__main__` block with basic tests.

---

## ⚙️ Customization

### Modify Hyperparameters

Edit `main.py`, lines 18-27:

```python
config = {
    'embedding_dim': 64,      # Try: 32, 64, 128
    'num_layers': 3,          # Try: 2, 3, 4
    'learning_rate': 0.001,   # Try: 0.0001, 0.001, 0.01
    'num_epochs': 20,         # Try: 10, 20, 50
    'batch_size': 1024,       # Try: 512, 1024, 2048
    'num_negatives': 1,       # Try: 1, 2, 4
    'reg_lambda': 1e-5,       # Try: 1e-6, 1e-5, 1e-4
    'min_rating': 4.0         # Try: 3.5, 4.0, 4.5
}
```

### Quick Test (Faster Runtime)

For quick testing, use fewer epochs:

```python
config = {
    'num_epochs': 5,     # Instead of 20
    'batch_size': 2048,  # Larger batches = fewer iterations
}
```

This reduces runtime to ~2-3 minutes.

---

## 🐛 Troubleshooting

### Issue 1: PyTorch Geometric Installation Error

**Error:**

```
ERROR: Could not find a version that satisfies torch-geometric
```

**Solution:**

```bash
pip install torch torchvision torchaudio
pip install torch-scatter torch-sparse torch-cluster torch-spline-conv -f https://data.pyg.org/whl/torch-2.0.0+cpu.html
pip install torch-geometric
```

### Issue 2: Dataset Download Fails

**Error:**

```
requests.exceptions.ConnectionError
```

**Solution:**

- Check internet connection
- Or manually download from: https://files.grouplens.org/datasets/movielens/ml-latest-small.zip
- Extract to `data/ml-latest-small/`

### Issue 3: Out of Memory

**Error:**

```
RuntimeError: CUDA out of memory
```

**Solution:**
Reduce memory usage in `main.py`:

```python
config = {
    'embedding_dim': 32,   # Reduced from 64
    'batch_size': 512,     # Reduced from 1024
}
```

### Issue 4: Slow Training

**Symptom:** Takes more than 15 minutes

**Solution:**

- Reduce `num_epochs` to 10
- Increase `batch_size` to 2048
- Or use GPU if available (see below)

### Enable GPU (If Available)

The code automatically uses GPU if available. To verify:

```python
import torch
print(torch.cuda.is_available())  # Should print True
```

---

## 📈 Interpreting Results

### Good Performance Indicators

✅ **Loss decreases steadily**

- Should drop from ~0.6 to ~0.2-0.3

✅ **Recall@10 > 0.10**

- Means top-10 captures 10%+ of relevant items

✅ **NDCG@10 > 0.15**

- Indicates reasonable ranking quality

### Performance Benchmarks

| Metric       | Poor  | Okay      | Good      | Excellent |
| ------------ | ----- | --------- | --------- | --------- |
| Recall@10    | <0.08 | 0.08-0.12 | 0.12-0.18 | >0.18     |
| Precision@10 | <0.05 | 0.05-0.08 | 0.08-0.12 | >0.12     |
| NDCG@10      | <0.10 | 0.10-0.15 | 0.15-0.22 | >0.22     |

**Note:** These are for MovieLens-small. Results vary with randomization.

---

## 🎓 For Your University Report

Include:

1. **Results Summary** (from `results/results.txt`)
2. **Training Loss Plot** (from `results/training_loss.png`)
3. **Metrics Plot** (from `results/metrics_progression.png`)
4. **Sample Recommendations** (copy from console output)
5. **Code Snippets** (e.g., model architecture from `model.py`)
6. **Methodology** (explain from README.md)

---

## 📚 Next Steps

After successful execution:

1. ✅ Examine the code in each module
2. ✅ Read the README.md for theory
3. ✅ Experiment with different hyperparameters
4. ✅ Try different evaluation metrics
5. ✅ Extend with your own features

---

## 💡 Pro Tips

- **First run**: Let it complete fully (~10 mins) to verify everything works
- **Experimentation**: Then modify config and run again
- **Version control**: Use git to track your changes
- **Documentation**: Take notes on what works best
- **Reproducibility**: Set random seeds for consistent results

---

**Ready to start? Run:**

```bash
python main.py
```

**Good luck with your project! 🚀**
