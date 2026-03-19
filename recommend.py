"""
Recommendation Module
Generate personalized recommendations for users.
"""

import torch
import numpy as np
import pandas as pd
import os


class Recommender:
    """
    Generates top-K item recommendations for users.
    """
    
    def __init__(self, model, train_data, num_users, num_items, device='cpu'):
        """
        Args:
            model: Trained LightGCN model
            train_data: Training data (to exclude already-seen items)
            num_users: Number of users
            num_items: Number of items
            device: Device for computation
        """
        self.model = model.to(device)
        self.train_data = train_data
        self.num_users = num_users
        self.num_items = num_items
        self.device = device
        
        # Build training interaction dict
        self.train_user_items = self._build_interaction_dict(train_data, num_users)
        
        # Load movie titles if available
        self.item_names = self._load_item_names()
    
    def _build_interaction_dict(self, data, num_users):
        """Build dictionary of user -> set of items."""
        user_items = {i: set() for i in range(num_users)}
        
        for user, item in zip(data.user_indices, data.item_indices):
            user_items[user].add(item)
        
        return user_items
    
    def _load_item_names(self):
        """Load movie titles from MovieLens dataset."""
        movies_file = "./data/ml-latest-small/movies.csv"
        
        if os.path.exists(movies_file):
            movies_df = pd.read_csv(movies_file)
            # Create mapping from item index to movie title
            # Note: This assumes item indices match movieIds, which may need adjustment
            return movies_df.set_index('movieId')['title'].to_dict()
        else:
            return {}
    
    @torch.no_grad()
    def recommend_for_user(self, user_id, top_k=10, exclude_seen=True):
        """
        Generate top-K recommendations for a specific user.
        
        Args:
            user_id: User index
            top_k: Number of recommendations
            exclude_seen: Whether to exclude items user has already interacted with
        
        Returns:
            List of recommended item indices
        """
        self.model.eval()
        
        # Get embeddings
        user_emb, item_emb = self.model.get_embedding(self.train_data.edge_index.to(self.device))
        
        # Compute scores for this user
        user_embedding = user_emb[user_id:user_id+1]  # [1, embedding_dim]
        scores = (user_embedding @ item_emb.T).squeeze(0)  # [num_items]
        scores = scores.cpu().numpy()
        
        # Exclude already-seen items
        if exclude_seen:
            seen_items = self.train_user_items[user_id]
            scores[list(seen_items)] = -np.inf
        
        # Get top-K items
        top_k_items = np.argsort(scores)[-top_k:][::-1]
        
        return top_k_items, scores[top_k_items]
    
    def print_recommendations(self, user_id, top_k=10):
        """
        Print recommendations for a user in a readable format.
        
        Args:
            user_id: User index
            top_k: Number of recommendations
        """
        recommendations, scores = self.recommend_for_user(user_id, top_k)
        
        print(f"\n{'=' * 70}")
        print(f"TOP-{top_k} RECOMMENDATIONS FOR USER {user_id}")
        print(f"{'=' * 70}")
        
        print(f"\n{'Rank':<6} {'Item ID':<10} {'Score':<10} {'Title'}")
        print("-" * 70)
        
        for rank, (item_id, score) in enumerate(zip(recommendations, scores), 1):
            # Try to get movie title
            title = self.item_names.get(item_id, "Unknown")
            print(f"{rank:<6} {item_id:<10} {score:<10.4f} {title}")
        
        print(f"{'=' * 70}\n")
    
    def demo_recommendations(self, num_users=3, top_k=10):
        """
        Demonstrate recommendations for multiple users.
        
        Args:
            num_users: Number of users to show recommendations for
            top_k: Number of recommendations per user
        """
        print("\n" + "=" * 70)
        print("RECOMMENDATION DEMO")
        print("=" * 70)
        
        # Select random users who have interactions
        users_with_interactions = [u for u in range(self.num_users) if len(self.train_user_items[u]) > 0]
        demo_users = np.random.choice(users_with_interactions, size=min(num_users, len(users_with_interactions)), replace=False)
        
        for user_id in demo_users:
            self.print_recommendations(user_id, top_k)
            
            # Show what user has already watched
            print(f"User {user_id} has previously interacted with {len(self.train_user_items[user_id])} items.")
            print()


if __name__ == "__main__":
    from data_loader import MovieLensLoader
    from model import LightGCN
    from train import Trainer
    
    print("Testing recommendation module...")
    
    # Load data
    loader = MovieLensLoader()
    dataset = loader.load_and_preprocess()
    
    # Create and train model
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
    trainer.train(num_epochs=3, verbose=False)
    
    # Create recommender
    recommender = Recommender(
        model=model,
        train_data=dataset['train_data'],
        num_users=dataset['num_users'],
        num_items=dataset['num_items']
    )
    
    # Demo recommendations
    recommender.demo_recommendations(num_users=3, top_k=10)
    
    print("Recommendation test passed!")
