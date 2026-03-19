# Graph Neural Networks for Recommender Systems using LightGCN

A complete implementation of a graph-based movie recommender system using LightGCN (Light Graph Convolutional Network) for academic purposes.

## 📚 Table of Contents

- [Overview](#overview)
- [What is LightGCN?](#what-is-lightgcn)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [How It Works](#how-it-works)
- [Results](#results)
- [References](#references)

## 🎯 Overview

This project implements a Graph Neural Network (GNN) based recommender system using the **LightGCN** architecture on the **MovieLens** dataset. It demonstrates how user-item interactions can be modeled as a bipartite graph and leveraged for personalized recommendations.

**Key Features:**

- Clean, modular, and well-documented code
- Automatic dataset downloading
- Training with Bayesian Personalized Ranking (BPR) loss
- Comprehensive evaluation metrics (Recall@K, Precision@K, NDCG@K)
- Visualization of training progress
- Example recommendations for users

## 🧠 What is LightGCN?

**LightGCN** (Light Graph Convolutional Network) is a simplified GNN architecture specifically designed for collaborative filtering in recommender systems.

### Key Characteristics:

1. **Simplicity**: Removes unnecessary components from traditional GCNs
   - No feature transformation matrices
   - No nonlinear activation functions
   - Only neighborhood aggregation

2. **Graph Structure**: Models user-item interactions as a bipartite graph
   - Nodes: Users + Items
   - Edges: Interactions (ratings, clicks, purchases)

3. **Layer Aggregation**: Combines embeddings from all layers
   - Layer 0: Initial learnable embeddings
   - Layers 1-K: Propagated embeddings via graph convolution
   - Final: Weighted average of all layer embeddings

4. **Training**: Uses Bayesian Personalized Ranking (BPR)
   - Learns from implicit feedback
   - Optimizes pairwise ranking between observed and unobserved items

### Mathematical Formulation:

**Graph Convolution (Layer k):**

```
e_u^(k) = Σ_{i ∈ N_u} 1/√(|N_u||N_i|) * e_i^(k-1)
e_i^(k) = Σ_{u ∈ N_i} 1/√(|N_u||N_i|) * e_u^(k-1)
```

**Final Embedding:**

```
e_u = 1/(K+1) * Σ_{k=0}^K e_u^(k)
e_i = 1/(K+1) * Σ_{k=0}^K e_i^(k)
```

**Prediction:**

```
ŷ_ui = e_u^T * e_i
```

## 📁 Project Structure

```
gnn-project/
│
├── data_loader.py      # Downloads and processes MovieLens dataset
├── model.py            # LightGCN model implementation
├── train.py            # Training loop with BPR loss
├── evaluate.py         # Evaluation metrics (Recall, Precision, NDCG)
├── recommend.py        # Recommendation generation
├── main.py             # Main pipeline orchestrator
├── requirements.txt    # Python dependencies
├── README.md           # This file
│
├── data/               # Dataset storage (auto-created)
│   └── ml-latest-small/
│
└── results/            # Outputs (auto-created)
    ├── training_loss.png
    ├── metrics_progression.png
    ├── results.txt
    └── lightgcn_model.pt
```

## 🔧 Installation

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Step 1: Clone or Download the Project

```bash
cd gnn-project
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: Installing PyTorch Geometric may require additional setup. If you encounter issues, refer to the [PyTorch Geometric Installation Guide](https://pytorch-geometric.readthedocs.io/en/latest/install/installation.html).

For a typical setup:

```bash
pip install torch torchvision torchaudio
pip install torch-geometric
```

## 🚀 Usage

### Run the Complete Pipeline

Simply execute the main script:

```bash
python main.py
```

This will:

1. Download the MovieLens dataset automatically
2. Preprocess and create the bipartite graph
3. Train the LightGCN model
4. Evaluate on the test set
5. Generate sample recommendations
6. Create visualizations
7. Save results to `results/`

### Expected Runtime

On a typical laptop CPU:

- Dataset download: ~30 seconds (first time only)
- Training (20 epochs): ~5-10 minutes
- Evaluation: ~1-2 minutes

### Run Individual Modules

You can also test individual components:

```bash
# Test data loader
python data_loader.py

# Test model
python model.py

# Test training
python train.py

# Test evaluation
python evaluate.py

# Test recommendations
python recommend.py
```

## 🔍 How It Works

### 1. Data Preparation

The MovieLens dataset contains user ratings for movies. We:

- Filter ratings ≥ 4.0 as positive interactions (implicit feedback)
- Map users and movies to continuous integer indices
- Split into train/validation/test sets (70%/10%/20%)

### 2. Graph Construction

We build a **bipartite graph**:

- **Nodes**: All users + all items
- **Edges**: Undirected connections between users and items they interacted with
- **Adjacency**: Stored as edge_index in PyTorch Geometric format

Example:

```
User 0 → Item 5, Item 12, Item 23
User 1 → Item 5, Item 7
```

### 3. Model Architecture

**LightGCN** with:

- **Embedding Dimension**: 64 (configurable)
- **Number of Layers**: 3 (configurable)
- **Aggregation**: Symmetric normalized neighborhood aggregation
- **Output**: Final embeddings from layer averaging

### 4. Training

**Objective**: Bayesian Personalized Ranking (BPR)

For each user:

- Sample a positive item (user interacted with)
- Sample a negative item (user did NOT interact with)
- Optimize: `max(ŷ_ui_pos - ŷ_ui_neg)`

**Loss Function**:

```
L_BPR = -Σ log(σ(ŷ_ui_pos - ŷ_ui_neg)) + λ||Θ||²
```

Where:

- σ is the sigmoid function
- λ is the L2 regularization weight
- Θ are the model parameters

### 5. Evaluation

We compute standard ranking metrics:

- **Recall@K**: What fraction of relevant items are in top-K?

  ```
  Recall@K = |relevant ∩ top-K| / |relevant|
  ```

- **Precision@K**: What fraction of top-K are relevant?

  ```
  Precision@K = |relevant ∩ top-K| / K
  ```

- **NDCG@K**: Normalized Discounted Cumulative Gain
  - Considers the position of relevant items
  - Higher ranking → more weight

### 6. Recommendation

For a given user:

1. Compute scores for all items: `score = user_embedding · item_embedding`
2. Exclude items user has already seen
3. Return top-K highest scoring items

## 📊 Results

### Expected Performance

After 20 epochs of training, you should see results similar to:

```
Recall@10    : 0.12 - 0.18
Precision@10 : 0.08 - 0.12
NDCG@10      : 0.15 - 0.22

Recall@20    : 0.18 - 0.25
Precision@20 : 0.06 - 0.10
NDCG@20      : 0.18 - 0.25
```

**Note**: Exact values depend on randomization and hardware.

### Output Files

After running, check the `results/` directory for:

1. **training_loss.png**: Loss curve over epochs
2. **metrics_progression.png**: Validation metrics over time
3. **results.txt**: Detailed text report
4. **lightgcn_model.pt**: Saved model weights

### Example Recommendations

```
TOP-10 RECOMMENDATIONS FOR USER 42
========================================
Rank   Item ID    Score      Title
----------------------------------------
1      318        0.8234     Shawshank Redemption, The (1994)
2      858        0.7891     Godfather, The (1972)
3      527        0.7654     Schindler's List (1993)
4      750        0.7432     Dr. Strangelove (1964)
5      912        0.7201     Casablanca (1942)
...
```

## 🎓 Educational Notes

### Why LightGCN for Recommendation?

1. **Graph Structure**: Naturally represents user-item relationships
2. **Collaborative Filtering**: Leverages high-order connectivity (friends of friends)
3. **Simplicity**: Easy to understand and implement
4. **Effectiveness**: State-of-the-art performance with minimal complexity

### Key Insights

- **Graph Convolution**: Smooths embeddings by aggregating neighbors
- **Multi-hop**: K layers capture K-hop neighborhood information
- **Cold Start**: New users/items with no edges get only their initial embeddings
- **Sparsity**: Works well even with sparse interaction data

### Limitations

- **Scalability**: O(n²) for inference on all user-item pairs
- **Cold Start**: Limited performance for brand-new users/items
- **Feature Ignorance**: Doesn't use side information (genres, demographics)
- **Implicit Feedback**: Assumes all interactions are positive signals

### Possible Extensions

1. Add side information (genres, tags) as node features
2. Implement attention mechanisms (e.g., GAT-based)
3. Use different loss functions (e.g., cross-entropy, ranking losses)
4. Experiment with sampling strategies (e.g., hard negative mining)
5. Apply to other domains (e-commerce, social networks)

## 📖 References

### Original Paper

```
He, X., Deng, K., Wang, X., Li, Y., Zhang, Y., & Wang, M. (2020).
LightGCN: Simplifying and Powering Graph Convolution Network for Recommendation.
In Proceedings of the 43rd International ACM SIGIR Conference on Research and
Development in Information Retrieval (SIGIR '20), pp. 639-648.
```

### Related Work

- **GCN**: Kipf & Welling (2017) - Semi-Supervised Classification with Graph Convolutional Networks
- **NGCF**: Wang et al. (2019) - Neural Graph Collaborative Filtering
- **BPR**: Rendle et al. (2009) - Bayesian Personalized Ranking from Implicit Feedback

### Datasets

- **MovieLens**: F. Maxwell Harper and Joseph A. Konstan. 2015. The MovieLens Datasets: History and Context. ACM Transactions on Interactive Intelligent Systems (TiiS) 5, 4: 19:1–19:19.

## 🙏 Acknowledgments

- GroupLens Research for the MovieLens dataset
- PyTorch Geometric team for the excellent graph learning library
- Original LightGCN authors for the elegant architecture

## 📝 License

This project is for academic and educational purposes. Feel free to use and modify for your university projects.

---

**Developed for Graph Neural Networks course project**

For questions or issues, please refer to the code comments or consult the original LightGCN paper.
