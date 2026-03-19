# Quick Start Guide

## ⚡ Get Started in 3 Steps

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**Troubleshooting PyTorch Geometric:**

If the above doesn't work, try:

```bash
# For CPU-only (most laptops)
pip install torch torchvision torchaudio
pip install torch-geometric

# For CUDA 11.8 (if you have NVIDIA GPU)
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu118
pip install torch-geometric
```

### 2. Run the Project

```bash
python main.py
```

That's it! The script will:

- ✅ Download MovieLens dataset automatically
- ✅ Train the model for 20 epochs (~5-10 minutes)
- ✅ Evaluate performance
- ✅ Show example recommendations
- ✅ Generate plots and save results

### 3. Check Results

Look in the `results/` folder for:

- `training_loss.png` - Training progress
- `metrics_progression.png` - Evaluation metrics
- `results.txt` - Detailed text report
- `lightgcn_model.pt` - Saved model

---

## 🎯 Expected Output

```
LIGHTGCN RECOMMENDER SYSTEM
======================================================================

Step 1: Loading MovieLens dataset...
Total ratings: 100836
Positive interactions (rating >= 4.0): 55375
Number of users: 610
Number of items: 9724

Step 2: Creating LightGCN model...
Total parameters: 628,096

Step 3: Training model...
Epoch 1/20
  Loss: 0.6234
  ...

EVALUATION RESULTS
======================================================================
Recall@10       : 0.1543
Precision@10    : 0.0932
NDCG@10         : 0.1876
======================================================================

TOP-10 RECOMMENDATIONS FOR USER 42
======================================================================
Rank   Item ID    Score      Title
----------------------------------------------------------------------
1      318        0.8234     Shawshank Redemption, The (1994)
2      858        0.7891     Godfather, The (1972)
...
```

---

## ⚙️ Customization

Edit configuration in `main.py`:

```python
config = {
    'embedding_dim': 64,      # Size of embeddings
    'num_layers': 3,          # GNN layers
    'learning_rate': 0.001,   # Adam LR
    'num_epochs': 20,         # Training epochs
    'batch_size': 1024,       # Batch size
    'num_negatives': 1,       # Negatives per positive
    'reg_lambda': 1e-5,       # L2 regularization
    'min_rating': 4.0         # Minimum rating = positive
}
```

---

## 🐛 Common Issues

**Issue**: `ModuleNotFoundError: No module named 'torch_geometric'`

**Solution**: Install PyTorch Geometric properly:

```bash
pip install torch-geometric
```

**Issue**: Training is very slow

**Solution**: Reduce epochs or batch size in `main.py`

**Issue**: Out of memory

**Solution**: Reduce `embedding_dim` or `batch_size`

---

## 📚 Learn More

See [README.md](README.md) for:

- Detailed explanation of LightGCN
- Mathematical formulation
- Architecture details
- Academic references
