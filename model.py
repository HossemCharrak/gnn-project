"""
LightGCN Model Implementation
A simplified Graph Convolutional Network for collaborative filtering.

Reference:
He et al., "LightGCN: Simplifying and Powering Graph Convolution Network for Recommendation", SIGIR 2020
"""

import torch
import torch.nn as nn
from torch_geometric.nn import MessagePassing
from torch_geometric.utils import degree


class LightGCNConv(MessagePassing):
    """
    LightGCN graph convolution layer.
    
    Simple message passing without feature transformation or nonlinearity.
    Aggregates neighbor embeddings with symmetric normalization.
    """
    
    def __init__(self):
        super(LightGCNConv, self).__init__(aggr='add')
    
    def forward(self, x, edge_index):
        """
        Args:
            x: Node feature matrix [num_nodes, embedding_dim]
            edge_index: Graph connectivity [2, num_edges]
        
        Returns:
            Updated node embeddings
        """
        # Compute normalization: 1/sqrt(deg(i)) * 1/sqrt(deg(j))
        row, col = edge_index
        deg = degree(col, x.size(0), dtype=x.dtype)
        deg_inv_sqrt = deg.pow(-0.5)
        deg_inv_sqrt[deg_inv_sqrt == float('inf')] = 0
        norm = deg_inv_sqrt[row] * deg_inv_sqrt[col]
        
        # Propagate messages
        return self.propagate(edge_index, x=x, norm=norm)
    
    def message(self, x_j, norm):
        """
        Construct messages from neighbors.
        
        Args:
            x_j: Neighbor node features
            norm: Normalization coefficients
        """
        return norm.view(-1, 1) * x_j


class LightGCN(nn.Module):
    """
    LightGCN model for recommendation.
    
    Key features:
    - Learnable user and item embeddings
    - K-layer graph convolution without transformation
    - Layer combination via weighted sum
    - No activation functions
    """
    
    def __init__(self, num_users, num_items, embedding_dim=64, num_layers=3):
        """
        Args:
            num_users: Number of users
            num_items: Number of items
            embedding_dim: Dimension of embeddings
            num_layers: Number of propagation layers
        """
        super(LightGCN, self).__init__()
        
        self.num_users = num_users
        self.num_items = num_items
        self.embedding_dim = embedding_dim
        self.num_layers = num_layers
        
        # Learnable embeddings for users and items
        self.user_embedding = nn.Embedding(num_users, embedding_dim)
        self.item_embedding = nn.Embedding(num_items, embedding_dim)
        
        # Graph convolution layers
        self.convs = nn.ModuleList([LightGCNConv() for _ in range(num_layers)])
        
        # Initialize embeddings with Xavier uniform
        nn.init.xavier_uniform_(self.user_embedding.weight)
        nn.init.xavier_uniform_(self.item_embedding.weight)
    
    def forward(self, edge_index):
        """
        Forward pass: compute final embeddings via graph convolution.
        
        Args:
            edge_index: Graph connectivity [2, num_edges]
        
        Returns:
            user_embeddings: [num_users, embedding_dim]
            item_embeddings: [num_items, embedding_dim]
        """
        # Initial embeddings (layer 0)
        user_emb = self.user_embedding.weight
        item_emb = self.item_embedding.weight
        
        # Combine user and item embeddings
        all_emb = torch.cat([user_emb, item_emb], dim=0)
        
        # Store embeddings from each layer
        emb_list = [all_emb]
        
        # Graph convolution
        for conv in self.convs:
            all_emb = conv(all_emb, edge_index)
            emb_list.append(all_emb)
        
        # Layer combination: average of all layers (including layer 0)
        final_emb = torch.stack(emb_list, dim=0).mean(dim=0)
        
        # Split back into user and item embeddings
        user_final = final_emb[:self.num_users]
        item_final = final_emb[self.num_users:]
        
        return user_final, item_final
    
    def get_embedding(self, edge_index):
        """
        Convenience method to get embeddings.
        
        Returns:
            user_embeddings, item_embeddings
        """
        return self.forward(edge_index)
    
    def predict(self, user_indices, item_indices, user_emb, item_emb):
        """
        Predict scores for user-item pairs.
        
        Args:
            user_indices: User indices [batch_size]
            item_indices: Item indices [batch_size]
            user_emb: User embeddings [num_users, embedding_dim]
            item_emb: Item embeddings [num_items, embedding_dim]
        
        Returns:
            Prediction scores [batch_size]
        """
        user_embed = user_emb[user_indices]
        item_embed = item_emb[item_indices]
        
        # Inner product
        scores = (user_embed * item_embed).sum(dim=1)
        return scores
    
    def bpr_loss(self, user_indices, pos_item_indices, neg_item_indices, user_emb, item_emb, reg_lambda=1e-5):
        """
        Bayesian Personalized Ranking loss.
        
        Args:
            user_indices: User indices [batch_size]
            pos_item_indices: Positive item indices [batch_size]
            neg_item_indices: Negative item indices [batch_size]
            user_emb: User embeddings
            item_emb: Item embeddings
            reg_lambda: L2 regularization weight
        
        Returns:
            BPR loss value
        """
        # Get embeddings
        user_embed = user_emb[user_indices]
        pos_item_embed = item_emb[pos_item_indices]
        neg_item_embed = item_emb[neg_item_indices]
        
        # Compute scores
        pos_scores = (user_embed * pos_item_embed).sum(dim=1)
        neg_scores = (user_embed * neg_item_embed).sum(dim=1)
        
        # BPR loss: -log(sigmoid(pos_score - neg_score))
        bpr_loss = -torch.log(torch.sigmoid(pos_scores - neg_scores) + 1e-10).mean()
        
        # L2 regularization
        reg_loss = reg_lambda * (
            user_embed.norm(2).pow(2) +
            pos_item_embed.norm(2).pow(2) +
            neg_item_embed.norm(2).pow(2)
        ) / len(user_indices)
        
        return bpr_loss + reg_loss


if __name__ == "__main__":
    # Test the model
    print("Testing LightGCN model...")
    
    num_users = 100
    num_items = 200
    embedding_dim = 32
    num_layers = 2
    
    model = LightGCN(num_users, num_items, embedding_dim, num_layers)
    
    # Create dummy edge index
    edge_index = torch.randint(0, num_users + num_items, (2, 1000))
    
    # Forward pass
    user_emb, item_emb = model.get_embedding(edge_index)
    
    print(f"User embeddings shape: {user_emb.shape}")
    print(f"Item embeddings shape: {item_emb.shape}")
    
    # Test prediction
    user_idx = torch.randint(0, num_users, (10,))
    item_idx = torch.randint(0, num_items, (10,))
    scores = model.predict(user_idx, item_idx, user_emb, item_emb)
    print(f"Prediction scores shape: {scores.shape}")
    
    # Test BPR loss
    neg_item_idx = torch.randint(0, num_items, (10,))
    loss = model.bpr_loss(user_idx, item_idx, neg_item_idx, user_emb, item_emb)
    print(f"BPR loss: {loss.item():.4f}")
    
    print("Model test passed!")
