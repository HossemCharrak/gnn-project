"""
Evaluation Module
Computes ranking metrics for recommendation quality.
"""

import torch
import numpy as np
from tqdm import tqdm


class Evaluator:
    """
    Evaluator for recommendation models.
    Computes Recall@K, Precision@K, and NDCG@K.
    """
    
    def __init__(self, model, train_data, test_data, num_users, num_items, device='cpu'):
        """
        Args:
            model: Trained LightGCN model
            train_data: Training data (to exclude from test recommendations)
            test_data: Test data
            num_users: Number of users
            num_items: Number of items
            device: Device for computation
        """
        self.model = model.to(device)
        self.train_data = train_data
        self.test_data = test_data
        self.num_users = num_users
        self.num_items = num_items
        self.device = device
        
        # Build interaction dictionaries
        self.train_user_items = self._build_interaction_dict(train_data, num_users)
        self.test_user_items = self._build_interaction_dict(test_data, num_users)
    
    def _build_interaction_dict(self, data, num_users):
        """Build dictionary of user -> set of items."""
        user_items = {i: set() for i in range(num_users)}
        
        for user, item in zip(data.user_indices, data.item_indices):
            user_items[user].add(item)
        
        return user_items
    
    @torch.no_grad()
    def evaluate(self, k_list=[10, 20], verbose=True):
        """
        Evaluate the model on test set.
        
        Args:
            k_list: List of K values for top-K metrics
            verbose: Whether to show progress bar
        
        Returns:
            Dictionary of metrics
        """
        self.model.eval()
        
        # Get embeddings
        user_emb, item_emb = self.model.get_embedding(self.train_data.edge_index.to(self.device))
        
        # Compute scores for all user-item pairs
        # For efficiency, we compute in batches
        all_scores = user_emb @ item_emb.T  # [num_users, num_items]
        
        metrics = {k: {'recall': [], 'precision': [], 'ndcg': []} for k in k_list}
        
        # Evaluate each user
        users_to_evaluate = [u for u in range(self.num_users) if len(self.test_user_items[u]) > 0]
        
        iterator = tqdm(users_to_evaluate, desc="Evaluating") if verbose else users_to_evaluate
        
        for user in iterator:
            # Get scores for this user
            scores = all_scores[user].cpu().numpy()
            
            # Mask out training items (don't recommend items user has already seen)
            train_items = self.train_user_items[user]
            scores[list(train_items)] = -np.inf
            
            # Get test items
            test_items = self.test_user_items[user]
            
            # Compute metrics for each K
            for k in k_list:
                # Get top-K items
                top_k_items = np.argsort(scores)[-k:][::-1]
                
                # Compute metrics
                hits = len(set(top_k_items) & test_items)
                
                recall = hits / len(test_items) if len(test_items) > 0 else 0
                precision = hits / k
                ndcg = self._compute_ndcg(top_k_items, test_items, k)
                
                metrics[k]['recall'].append(recall)
                metrics[k]['precision'].append(precision)
                metrics[k]['ndcg'].append(ndcg)
        
        # Average metrics across users
        results = {}
        for k in k_list:
            results[f'Recall@{k}'] = np.mean(metrics[k]['recall'])
            results[f'Precision@{k}'] = np.mean(metrics[k]['precision'])
            results[f'NDCG@{k}'] = np.mean(metrics[k]['ndcg'])
        
        return results
    
    def _compute_ndcg(self, ranked_list, ground_truth, k):
        """
        Compute Normalized Discounted Cumulative Gain.
        
        Args:
            ranked_list: List of recommended items (ranked)
            ground_truth: Set of relevant items
            k: Cut-off position
        
        Returns:
            NDCG@K score
        """
        dcg = 0.0
        for i, item in enumerate(ranked_list[:k]):
            if item in ground_truth:
                dcg += 1.0 / np.log2(i + 2)  # i+2 because index starts at 0
        
        # Ideal DCG
        idcg = sum([1.0 / np.log2(i + 2) for i in range(min(len(ground_truth), k))])
        
        return dcg / idcg if idcg > 0 else 0.0
    
    def print_metrics(self, metrics):
        """Pretty print evaluation metrics."""
        print("\n" + "=" * 50)
        print("EVALUATION RESULTS")
        print("=" * 50)
        
        for metric_name, value in metrics.items():
            print(f"{metric_name:15s}: {value:.4f}")
        
        print("=" * 50 + "\n")


if __name__ == "__main__":
    from data_loader import MovieLensLoader
    from model import LightGCN
    from train import Trainer
    
    print("Testing evaluation module...")
    
    # Load data
    loader = MovieLensLoader()
    dataset = loader.load_and_preprocess()
    
    # Create and train model briefly
    model = LightGCN(
        num_users=dataset['num_users'],
        num_items=dataset['num_items'],
        embedding_dim=32,
        num_layers=2
    )
    
    trainer = Trainer(
        model=model,
        train_data=dataset['train_data'],
        num_users=dataset['num_users'],
        num_items=dataset['num_items']
    )
    
    print("Quick training...")
    trainer.train(num_epochs=2, verbose=False)
    
    # Evaluate
    evaluator = Evaluator(
        model=model,
        train_data=dataset['train_data'],
        test_data=dataset['test_data'],
        num_users=dataset['num_users'],
        num_items=dataset['num_items']
    )
    
    metrics = evaluator.evaluate(k_list=[10, 20], verbose=True)
    evaluator.print_metrics(metrics)
    
    print("Evaluation test passed!")
