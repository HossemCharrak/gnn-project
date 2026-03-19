# Model Architecture Definition
"""
This module defines the model architecture.
Adapt this to match your trained LightGCN model.
"""
import torch
import torch.nn as nn
from torch_geometric.nn import MessagePassing
from torch_geometric.utils import degree


class LightGCNConv(MessagePassing):
    """LightGCN graph convolution layer"""
    
    def __init__(self):
        super().__init__(aggr='add')
    
    def forward(self, x, edge_index):
        row, col = edge_index
        deg = degree(col, x.size(0), dtype=x.dtype)
        deg_inv_sqrt = deg.pow(-0.5)
        deg_inv_sqrt[deg_inv_sqrt == float('inf')] = 0
        norm = deg_inv_sqrt[row] * deg_inv_sqrt[col]
        return self.propagate(edge_index, x=x, norm=norm)
    
    def message(self, x_j, norm):
        return norm.view(-1, 1) * x_j


class LightGCN(nn.Module):
    """
    LightGCN model for recommendation.
    This should match your trained model architecture.
    """
    
    def __init__(
        self,
        num_users: int = 610,
        num_items: int = 9724,
        embedding_dim: int = 64,
        num_layers: int = 3
    ):
        super().__init__()
        
        self.num_users = num_users
        self.num_items = num_items
        self.embedding_dim = embedding_dim
        self.num_layers = num_layers
        
        self.user_embedding = nn.Embedding(num_users, embedding_dim)
        self.item_embedding = nn.Embedding(num_items, embedding_dim)
        self.convs = nn.ModuleList([LightGCNConv() for _ in range(num_layers)])
        
        nn.init.xavier_uniform_(self.user_embedding.weight)
        nn.init.xavier_uniform_(self.item_embedding.weight)
    
    def forward(self, edge_index):
        user_emb = self.user_embedding.weight
        item_emb = self.item_embedding.weight
        all_emb = torch.cat([user_emb, item_emb], dim=0)
        
        emb_list = [all_emb]
        for conv in self.convs:
            all_emb = conv(all_emb, edge_index)
            emb_list.append(all_emb)
        
        final_emb = torch.stack(emb_list, dim=0).mean(dim=0)
        user_final = final_emb[:self.num_users]
        item_final = final_emb[self.num_users:]
        
        return user_final, item_final


def create_model(config: dict = None) -> nn.Module:
    """
    Factory function to create model instance.
    Modify parameters to match your trained model.
    """
    if config is None:
        # Default config (from actual trained model)
        config = {
            'num_users': 609,
            'num_items': 6298,
            'embedding_dim': 64,
            'num_layers': 3
        }
    
    model = LightGCN(
        num_users=config['num_users'],
        num_items=config['num_items'],
        embedding_dim=config['embedding_dim'],
        num_layers=config['num_layers']
    )
    return model
