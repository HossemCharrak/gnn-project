"""
Data Loader for MovieLens Dataset
Constructs a bipartite user-item graph for GNN-based recommendation.
"""

import os
import zipfile
import requests
import pandas as pd
import numpy as np
import torch
from torch_geometric.data import Data
from sklearn.model_selection import train_test_split


class MovieLensLoader:
    """
    Loads MovieLens dataset and constructs a bipartite graph.
    """
    
    def __init__(self, data_dir='./data', min_rating=4.0):
        """
        Args:
            data_dir: Directory to store/load data
            min_rating: Minimum rating to consider as positive interaction (implicit feedback)
        """
        self.data_dir = data_dir
        self.min_rating = min_rating
        os.makedirs(data_dir, exist_ok=True)
        
    def download_movielens(self):
        """Download MovieLens 100k dataset if not already present."""
        url = "https://files.grouplens.org/datasets/movielens/ml-latest-small.zip"
        zip_path = os.path.join(self.data_dir, "ml-latest-small.zip")
        extract_path = os.path.join(self.data_dir, "ml-latest-small")
        
        if os.path.exists(extract_path):
            print(f"Dataset already exists at {extract_path}")
            return extract_path
        
        print("Downloading MovieLens dataset...")
        response = requests.get(url, stream=True)
        response.raise_for_status()
        
        with open(zip_path, 'wb') as f:
            for chunk in response.iter_content(chunk_size=8192):
                f.write(chunk)
        
        print("Extracting dataset...")
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            zip_ref.extractall(self.data_dir)
        
        os.remove(zip_path)
        print("Dataset ready!")
        return extract_path
    
    def load_and_preprocess(self):
        """
        Load ratings and convert to bipartite graph.
        
        Returns:
            dict containing:
                - edge_index: PyG edge index
                - num_users: number of users
                - num_items: number of items
                - train_data: training Data object
                - val_data: validation Data object
                - test_data: test Data object
                - user_mapping: original user ID to index
                - item_mapping: original item ID to index
        """
        # Download dataset
        extract_path = self.download_movielens()
        ratings_file = os.path.join(extract_path, "ratings.csv")
        
        # Load ratings
        print("Loading ratings...")
        df = pd.read_csv(ratings_file)
        print(f"Total ratings: {len(df)}")
        
        # Filter for implicit feedback (ratings >= min_rating = positive interaction)
        df = df[df['rating'] >= self.min_rating].copy()
        print(f"Positive interactions (rating >= {self.min_rating}): {len(df)}")
        
        # Create user and item mappings to continuous indices
        unique_users = df['userId'].unique()
        unique_items = df['movieId'].unique()
        
        user_mapping = {uid: idx for idx, uid in enumerate(unique_users)}
        item_mapping = {iid: idx for idx, iid in enumerate(unique_items)}
        
        df['user_idx'] = df['userId'].map(user_mapping)
        df['item_idx'] = df['movieId'].map(item_mapping)
        
        num_users = len(unique_users)
        num_items = len(unique_items)
        
        print(f"Number of users: {num_users}")
        print(f"Number of items: {num_items}")
        print(f"Sparsity: {len(df) / (num_users * num_items) * 100:.4f}%")
        
        # Split data into train/val/test
        train_df, test_df = train_test_split(df, test_size=0.2, random_state=42)
        train_df, val_df = train_test_split(train_df, test_size=0.1, random_state=42)
        
        print(f"Train: {len(train_df)}, Val: {len(val_df)}, Test: {len(test_df)}")
        
        # Create PyG Data objects
        train_data = self._create_graph_data(train_df, num_users, num_items)
        val_data = self._create_graph_data(val_df, num_users, num_items)
        test_data = self._create_graph_data(test_df, num_users, num_items)
        
        return {
            'num_users': num_users,
            'num_items': num_items,
            'train_data': train_data,
            'val_data': val_data,
            'test_data': test_data,
            'user_mapping': user_mapping,
            'item_mapping': item_mapping,
            'train_df': train_df,
            'val_df': val_df,
            'test_df': test_df
        }
    
    def _create_graph_data(self, df, num_users, num_items):
        """
        Create a bipartite graph from user-item interactions.
        
        In the graph:
        - Node indices [0, num_users) are users
        - Node indices [num_users, num_users + num_items) are items
        - Edges connect users to items (undirected)
        
        Args:
            df: DataFrame with user_idx and item_idx columns
            num_users: Number of users
            num_items: Number of items
            
        Returns:
            PyG Data object
        """
        # User indices stay as is, item indices offset by num_users
        user_indices = df['user_idx'].values
        item_indices = df['item_idx'].values + num_users
        
        # Create undirected edges (user->item and item->user)
        edge_index_user_to_item = torch.stack([
            torch.LongTensor(user_indices),
            torch.LongTensor(item_indices)
        ], dim=0)
        
        edge_index_item_to_user = torch.stack([
            torch.LongTensor(item_indices),
            torch.LongTensor(user_indices)
        ], dim=0)
        
        # Combine both directions
        edge_index = torch.cat([edge_index_user_to_item, edge_index_item_to_user], dim=1)
        
        # Create Data object
        data = Data(
            edge_index=edge_index,
            num_nodes=num_users + num_items
        )
        
        # Store user-item pairs for easy access
        data.user_indices = user_indices
        data.item_indices = item_indices - num_users  # Convert back to 0-indexed items
        
        return data


if __name__ == "__main__":
    # Test the data loader
    loader = MovieLensLoader()
    dataset = loader.load_and_preprocess()
    
    print("\n=== Dataset Summary ===")
    print(f"Users: {dataset['num_users']}")
    print(f"Items: {dataset['num_items']}")
    print(f"Train edges: {dataset['train_data'].edge_index.shape[1]}")
    print(f"Val edges: {dataset['val_data'].edge_index.shape[1]}")
    print(f"Test edges: {dataset['test_data'].edge_index.shape[1]}")
