"""
Training Module
Handles model training with BPR loss and negative sampling.
"""

import torch
import numpy as np
from tqdm import tqdm


class Trainer:
    """
    Trainer for LightGCN model with BPR loss.
    """
    
    def __init__(self, model, train_data, num_users, num_items, device='cpu'):
        """
        Args:
            model: LightGCN model
            train_data: PyG Data object with training edges
            num_users: Number of users
            num_items: Number of items
            device: Device to train on
        """
        self.model = model.to(device)
        self.train_data = train_data.to(device)
        self.num_users = num_users
        self.num_items = num_items
        self.device = device
        
        # Build user-item interaction set for negative sampling
        self.user_item_dict = self._build_interaction_dict(train_data)
    
    def _build_interaction_dict(self, data):
        """
        Build a dictionary of user -> set of interacted items.
        """
        user_item_dict = {i: set() for i in range(self.num_users)}
        
        for user, item in zip(data.user_indices, data.item_indices):
            user_item_dict[user].add(item)
        
        return user_item_dict
    
    def negative_sampling(self, user_indices, num_negatives=1):
        """
        Sample negative items for each user.
        
        Args:
            user_indices: User indices [batch_size]
            num_negatives: Number of negative samples per user
        
        Returns:
            Negative item indices [batch_size * num_negatives]
        """
        neg_items = []
        
        for user in user_indices:
            user = user.item() if torch.is_tensor(user) else user
            pos_items = self.user_item_dict[user]
            
            # Sample negatives
            for _ in range(num_negatives):
                neg_item = np.random.randint(0, self.num_items)
                while neg_item in pos_items:
                    neg_item = np.random.randint(0, self.num_items)
                neg_items.append(neg_item)
        
        return torch.LongTensor(neg_items).to(self.device)
    
    def train_epoch(self, optimizer, batch_size=1024, num_negatives=1, reg_lambda=1e-5):
        """
        Train for one epoch.
        
        Args:
            optimizer: PyTorch optimizer
            batch_size: Batch size for training
            num_negatives: Number of negative samples per positive
            reg_lambda: L2 regularization weight
        
        Returns:
            Average loss for the epoch
        """
        self.model.train()
        
        # Get all user-item pairs from training data
        user_indices = torch.LongTensor(self.train_data.user_indices).to(self.device)
        item_indices = torch.LongTensor(self.train_data.item_indices).to(self.device)
        
        num_samples = len(user_indices)
        indices = torch.randperm(num_samples)
        
        total_loss = 0
        num_batches = 0
        
        # Mini-batch training
        for start_idx in range(0, num_samples, batch_size):
            end_idx = min(start_idx + batch_size, num_samples)
            batch_indices = indices[start_idx:end_idx]
            
            batch_users = user_indices[batch_indices]
            batch_pos_items = item_indices[batch_indices]
            
            # Negative sampling
            batch_neg_items = self.negative_sampling(batch_users.cpu().numpy(), num_negatives)
            
            # Get embeddings
            user_emb, item_emb = self.model.get_embedding(self.train_data.edge_index)
            
            # Compute BPR loss
            loss = self.model.bpr_loss(
                batch_users, 
                batch_pos_items, 
                batch_neg_items,
                user_emb,
                item_emb,
                reg_lambda
            )
            
            # Backward pass
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            num_batches += 1
        
        return total_loss / num_batches
    
    def train(self, num_epochs=20, lr=0.001, batch_size=1024, num_negatives=1, reg_lambda=1e-5, verbose=True):
        """
        Full training loop.
        
        Args:
            num_epochs: Number of training epochs
            lr: Learning rate
            batch_size: Batch size
            num_negatives: Number of negative samples per positive
            reg_lambda: L2 regularization weight
            verbose: Whether to print progress
        
        Returns:
            List of losses per epoch
        """
        optimizer = torch.optim.Adam(self.model.parameters(), lr=lr)
        losses = []
        
        iterator = tqdm(range(num_epochs), desc="Training") if verbose else range(num_epochs)
        
        for epoch in iterator:
            loss = self.train_epoch(optimizer, batch_size, num_negatives, reg_lambda)
            losses.append(loss)
            
            if verbose:
                iterator.set_postfix({'loss': f'{loss:.4f}'})
        
        return losses


if __name__ == "__main__":
    from data_loader import MovieLensLoader
    from model import LightGCN
    
    print("Testing training module...")
    
    # Load data
    loader = MovieLensLoader()
    dataset = loader.load_and_preprocess()
    
    # Create model
    model = LightGCN(
        num_users=dataset['num_users'],
        num_items=dataset['num_items'],
        embedding_dim=32,
        num_layers=2
    )
    
    # Create trainer
    trainer = Trainer(
        model=model,
        train_data=dataset['train_data'],
        num_users=dataset['num_users'],
        num_items=dataset['num_items']
    )
    
    # Train for a few epochs
    print("Training for 3 epochs...")
    losses = trainer.train(num_epochs=3, lr=0.001, batch_size=512, verbose=True)
    
    print(f"Final loss: {losses[-1]:.4f}")
    print("Training test passed!")
