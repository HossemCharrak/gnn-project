# LightGCN Architecture Diagram

## System Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                    GNN RECOMMENDER SYSTEM PIPELINE                  │
└─────────────────────────────────────────────────────────────────────┘

┌──────────────┐
│  MovieLens   │
│   Dataset    │
│  (100K rows) │
└──────┬───────┘
       │
       ▼
┌──────────────────────────┐
│   Data Processing        │
│   - Filter ratings ≥4.0  │
│   - User/Item mapping    │
│   - Train/Val/Test split │
└──────────┬───────────────┘
           │
           ▼
┌────────────────────────────────────┐
│     Bipartite Graph                │
│                                    │
│   Users         Items              │
│   [0...609]     [610...10333]      │
│      │             │                │
│      └─────┬───────┘                │
│            │                        │
│       Edges (55K)                   │
└──────────┬─────────────────────────┘
           │
           ▼
┌────────────────────────────────────────────────┐
│              LightGCN Model                    │
│                                                │
│  ┌──────────────────────────────────────────┐ │
│  │  Initial Embeddings (Layer 0)            │ │
│  │  - User Embeddings: [610, 64]            │ │
│  │  - Item Embeddings: [9724, 64]           │ │
│  └─────────────────┬────────────────────────┘ │
│                    │                           │
│  ┌─────────────────▼────────────────────────┐ │
│  │  Graph Conv Layer 1                      │ │
│  │  - Aggregate neighbors                   │ │
│  │  - Symmetric normalization               │ │
│  └─────────────────┬────────────────────────┘ │
│                    │                           │
│  ┌─────────────────▼────────────────────────┐ │
│  │  Graph Conv Layer 2                      │ │
│  └─────────────────┬────────────────────────┘ │
│                    │                           │
│  ┌─────────────────▼────────────────────────┐ │
│  │  Graph Conv Layer 3                      │ │
│  └─────────────────┬────────────────────────┘ │
│                    │                           │
│  ┌─────────────────▼────────────────────────┐ │
│  │  Layer Combination                       │ │
│  │  Final = Mean(Layer0, Layer1, ..., K)    │ │
│  └─────────────────┬────────────────────────┘ │
│                    │                           │
│  ┌─────────────────▼────────────────────────┐ │
│  │  Output Embeddings                       │ │
│  │  - User: [610, 64]                       │ │
│  │  - Item: [9724, 64]                      │ │
│  └──────────────────────────────────────────┘ │
└────────────────────────────────────────────────┘
           │
           ▼
┌────────────────────────────────────────────────┐
│              Training (BPR Loss)               │
│                                                │
│  For each user:                                │
│    1. Sample positive item (observed)          │
│    2. Sample negative item (unobserved)        │
│    3. Compute scores:                          │
│       score_pos = user_emb · pos_item_emb      │
│       score_neg = user_emb · neg_item_emb      │
│    4. Optimize: -log(σ(score_pos - score_neg)) │
│                                                │
│  Optimizer: Adam (lr=0.001)                    │
│  Epochs: 20                                    │
└────────────────┬───────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────┐
│             Evaluation (Test Set)              │
│                                                │
│  For each user:                                │
│    1. Compute scores for all items             │
│    2. Exclude training items                   │
│    3. Rank items by score                      │
│    4. Compare with test items                  │
│                                                │
│  Metrics:                                      │
│    - Recall@10, Recall@20                      │
│    - Precision@10, Precision@20                │
│    - NDCG@10, NDCG@20                          │
└────────────────┬───────────────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────────────┐
│              Recommendation                    │
│                                                │
│  For a given user:                             │
│    1. score_i = user_emb · item_i_emb          │
│    2. Filter out seen items                    │
│    3. Top-K = argsort(scores)[-K:]             │
│                                                │
│  Output: List of K recommended movies          │
└────────────────────────────────────────────────┘
```

---

## Graph Structure Example

```
Users                    Items
  U₀ ────────┬────────── I₀ (Movie: Toy Story)
             │
  U₁ ────────┼────────── I₁ (Movie: Jumanji)
      │      │      │
      │      └──────┼─── I₂ (Movie: Heat)
      │             │
  U₂ ───────────────┴─── I₃ (Movie: Sabrina)
      │
      └─────────────────── I₄ (Movie: Apollo 13)

Edges = User-Item interactions (ratings ≥ 4.0)
Bidirectional (undirected graph)
```

---

## LightGCN Propagation

```
Layer 0 (Initial):
┌─────┐
│ e₀ᵤ │  User embedding
└─────┘
┌─────┐
│ e₀ᵢ │  Item embedding
└─────┘

         ↓ Propagate

Layer 1:
┌─────────────────────────────┐
│ e₁ᵤ = Σ 1/√(|Nᵤ||Nᵢ|) × e₀ᵢ │
└─────────────────────────────┘
         i ∈ neighbors of u

┌─────────────────────────────┐
│ e₁ᵢ = Σ 1/√(|Nᵤ||Nᵢ|) × e₀ᵤ │
└─────────────────────────────┘
         u ∈ neighbors of i

         ↓ Repeat K times

Final Embedding:
┌──────────────────────────────┐
│ eᵤ = 1/(K+1) × Σ eᵏᵤ         │
│              k=0..K          │
└──────────────────────────────┘
```

---

## Training Loop Visualization

```
For epoch in 1..20:

    For each batch:
        ┌────────────┐
        │   Sample   │
        │  Triplets  │
        │ (u,i⁺,i⁻)  │
        └─────┬──────┘
              │
        ┌─────▼──────┐
        │  Forward   │
        │   Pass     │
        │ (Get embs) │
        └─────┬──────┘
              │
        ┌─────▼──────────────┐
        │  Compute BPR Loss  │
        │ -log σ(s⁺ - s⁻)    │
        └─────┬──────────────┘
              │
        ┌─────▼──────┐
        │ Backward   │
        │   Pass     │
        └─────┬──────┘
              │
        ┌─────▼──────┐
        │  Update    │
        │ Weights    │
        └────────────┘
```

---

## File Organization Flow

```
main.py  ──┬──> data_loader.py  ──> MovieLens dataset
           │
           ├──> model.py         ──> LightGCN class
           │
           ├──> train.py         ──> Trainer class
           │                          ├─> BPR loss
           │                          └─> Negative sampling
           │
           ├──> evaluate.py      ──> Evaluator class
           │                          ├─> Recall@K
           │                          ├─> Precision@K
           │                          └─> NDCG@K
           │
           ├──> recommend.py     ──> Recommender class
           │                          └─> Top-K items
           │
           └──> results/
                    ├─> training_loss.png
                    ├─> metrics_progression.png
                    ├─> results.txt
                    └─> lightgcn_model.pt
```

---

## Data Flow

```
CSV File
   │
   ▼
Pandas DataFrame
   │
   ▼
Filter & Map
   │
   ▼
User-Item Pairs
   │
   ▼
Edge Index (PyG format)
[[ u₀, u₁, u₂, ... ],
 [ i₀, i₁, i₂, ... ]]
   │
   ▼
Data Object
   │
   ▼
Model Training
   │
   ▼
Embeddings
   │
   ▼
Recommendations
```

---

## Metric Computation

```
For each user u in test set:

    ground_truth = {items user actually liked in test}

    predictions = model.score(u, all_items)

    predictions = exclude_training_items(predictions)

    top_k = argsort(predictions)[-K:]

    hits = len(set(top_k) ∩ ground_truth)

    Recall@K    = hits / |ground_truth|
    Precision@K = hits / K
    NDCG@K      = DCG(top_k, ground_truth) / IDCG
```

---

## Model Architecture Details

```
LightGCN(
  (user_embedding): Embedding(610, 64)      # 39,040 params
  (item_embedding): Embedding(9724, 64)     # 622,336 params
  (convs): ModuleList(
    (0): LightGCNConv()                     # 0 params (no weights!)
    (1): LightGCNConv()                     # 0 params
    (2): LightGCNConv()                     # 0 params
  )
)

Total parameters: ~660K
Trainable parameters: ~660K (only embeddings)
```

Key insight: GCN layers have NO parameters!
They only aggregate neighbor information.

---

## Memory Layout

```
Embeddings:
┌──────────────────────────────┐
│  User Embeddings             │
│  Shape: [610, 64]            │
│  Memory: ~150 KB             │
└──────────────────────────────┘

┌──────────────────────────────┐
│  Item Embeddings             │
│  Shape: [9724, 64]           │
│  Memory: ~2.5 MB             │
└──────────────────────────────┘

Graph:
┌──────────────────────────────┐
│  Edge Index                  │
│  Shape: [2, ~110K]           │
│  Memory: ~880 KB             │
└──────────────────────────────┘

Total Model Size: ~5-10 MB
```

---

## Execution Timeline

```
Time 0:00  │ Start main.py
           │
Time 0:05  │ Download dataset (first time only)
           │
Time 0:15  │ Load & preprocess data
           │ Build graph
           │ Create model
           │
Time 0:20  │ Start training
           │ ┌─ Epoch 1  (loss: 0.62)
           │ ├─ Epoch 5  (loss: 0.41)
           │ ├─ Epoch 10 (loss: 0.31)
Time 5:00  │ ├─ Epoch 15 (loss: 0.26)
           │ └─ Epoch 20 (loss: 0.23)
           │
Time 6:00  │ Evaluation on test set
           │ Compute Recall, Precision, NDCG
           │
Time 7:00  │ Generate recommendations
           │ Create visualizations
           │ Save results
           │
Time 7:30  │ Complete! ✅
```

---

## Key Components Interaction

```
┌─────────────┐
│ DataLoader  │ ──────┐
└─────────────┘       │
                      ▼
                 ┌─────────┐
                 │  Graph  │
                 │  (PyG)  │
                 └────┬────┘
                      │
                      ▼
┌─────────────┐  ┌─────────┐  ┌──────────────┐
│   Trainer   │──│ LightGCN│──│  Evaluator   │
└─────────────┘  └─────────┘  └──────────────┘
                      │
                      ▼
                 ┌─────────────┐
                 │ Recommender │
                 └─────────────┘
```

All components share the same graph and model!

---

This visual guide should help understand the architecture and flow! 🎨
