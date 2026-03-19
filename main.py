"""
Main Script
Orchestrates the complete pipeline: data loading, training, evaluation, and visualization.
"""

import os
import torch
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime

from data_loader import MovieLensLoader
from model import LightGCN
from train import Trainer
from evaluate import Evaluator
from recommend import Recommender


def plot_training_loss(losses, save_path='results/training_loss.png'):
    """
    Plot training loss over epochs.
    
    Args:
        losses: List of loss values per epoch
        save_path: Path to save the plot
    """
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    
    plt.figure(figsize=(10, 6))
    plt.plot(range(1, len(losses) + 1), losses, marker='o', linewidth=2, markersize=6)
    plt.xlabel('Epoch', fontsize=12)
    plt.ylabel('BPR Loss', fontsize=12)
    plt.title('Training Loss over Epochs', fontsize=14, fontweight='bold')
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Training loss plot saved to {save_path}")
    plt.close()


def plot_metrics_progression(metrics_history, save_path='results/metrics_progression.png'):
    """
    Plot evaluation metrics over epochs.
    
    Args:
        metrics_history: List of metric dictionaries
        save_path: Path to save the plot
    """
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    
    epochs = list(range(1, len(metrics_history) + 1))
    
    # Extract metrics
    recall_10 = [m.get('Recall@10', 0) for m in metrics_history]
    precision_10 = [m.get('Precision@10', 0) for m in metrics_history]
    ndcg_10 = [m.get('NDCG@10', 0) for m in metrics_history]
    
    plt.figure(figsize=(12, 6))
    
    plt.plot(epochs, recall_10, marker='o', label='Recall@10', linewidth=2, markersize=6)
    plt.plot(epochs, precision_10, marker='s', label='Precision@10', linewidth=2, markersize=6)
    plt.plot(epochs, ndcg_10, marker='^', label='NDCG@10', linewidth=2, markersize=6)
    
    plt.xlabel('Epoch', fontsize=12)
    plt.ylabel('Metric Value', fontsize=12)
    plt.title('Evaluation Metrics Progression', fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(save_path, dpi=300, bbox_inches='tight')
    print(f"Metrics progression plot saved to {save_path}")
    plt.close()


def save_results(metrics, losses, config, save_path='results/results.txt'):
    """
    Save experiment results to a text file.
    
    Args:
        metrics: Final evaluation metrics
        losses: Training losses
        config: Model configuration
        save_path: Path to save results
    """
    os.makedirs(os.path.dirname(save_path), exist_ok=True)
    
    with open(save_path, 'w') as f:
        f.write("=" * 70 + "\n")
        f.write("LIGHTGCN RECOMMENDER SYSTEM - EXPERIMENT RESULTS\n")
        f.write("=" * 70 + "\n\n")
        
        f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
        
        f.write("MODEL CONFIGURATION\n")
        f.write("-" * 70 + "\n")
        for key, value in config.items():
            f.write(f"{key:20s}: {value}\n")
        f.write("\n")
        
        f.write("TRAINING SUMMARY\n")
        f.write("-" * 70 + "\n")
        f.write(f"Initial Loss: {losses[0]:.4f}\n")
        f.write(f"Final Loss: {losses[-1]:.4f}\n")
        f.write(f"Loss Reduction: {(losses[0] - losses[-1]) / losses[0] * 100:.2f}%\n")
        f.write("\n")
        
        f.write("EVALUATION METRICS\n")
        f.write("-" * 70 + "\n")
        for metric_name, value in metrics.items():
            f.write(f"{metric_name:20s}: {value:.4f}\n")
        f.write("\n")
        
        f.write("=" * 70 + "\n")
    
    print(f"Results saved to {save_path}")


def main():
    """
    Main execution pipeline.
    """
    print("\n" + "=" * 70)
    print("LIGHTGCN RECOMMENDER SYSTEM")
    print("Graph Neural Networks for Movie Recommendation")
    print("=" * 70 + "\n")
    
    # Configuration
    config = {
        'embedding_dim': 64,
        'num_layers': 3,
        'learning_rate': 0.001,
        'num_epochs': 20,
        'batch_size': 1024,
        'num_negatives': 1,
        'reg_lambda': 1e-5,
        'min_rating': 4.0
    }
    
    print("Configuration:")
    for key, value in config.items():
        print(f"  {key:20s}: {value}")
    print()
    
    # Set device
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"Using device: {device}\n")
    
    # Step 1: Load Data
    print("Step 1: Loading MovieLens dataset...")
    print("-" * 70)
    loader = MovieLensLoader(min_rating=config['min_rating'])
    dataset = loader.load_and_preprocess()
    print()
    
    # Step 2: Create Model
    print("Step 2: Creating LightGCN model...")
    print("-" * 70)
    model = LightGCN(
        num_users=dataset['num_users'],
        num_items=dataset['num_items'],
        embedding_dim=config['embedding_dim'],
        num_layers=config['num_layers']
    )
    
    total_params = sum(p.numel() for p in model.parameters())
    print(f"Total parameters: {total_params:,}")
    print()
    
    # Step 3: Train Model
    print("Step 3: Training model...")
    print("-" * 70)
    trainer = Trainer(
        model=model,
        train_data=dataset['train_data'],
        num_users=dataset['num_users'],
        num_items=dataset['num_items'],
        device=device
    )
    
    # Train and track metrics periodically
    losses = []
    metrics_history = []
    eval_every = 5  # Evaluate every N epochs
    
    for epoch in range(1, config['num_epochs'] + 1):
        print(f"\nEpoch {epoch}/{config['num_epochs']}")
        loss = trainer.train_epoch(
            optimizer=torch.optim.Adam(model.parameters(), lr=config['learning_rate']),
            batch_size=config['batch_size'],
            num_negatives=config['num_negatives'],
            reg_lambda=config['reg_lambda']
        )
        losses.append(loss)
        print(f"  Loss: {loss:.4f}")
        
        # Periodic evaluation
        if epoch % eval_every == 0 or epoch == config['num_epochs']:
            print("  Evaluating...")
            evaluator = Evaluator(
                model=model,
                train_data=dataset['train_data'],
                test_data=dataset['val_data'],  # Use validation set during training
                num_users=dataset['num_users'],
                num_items=dataset['num_items'],
                device=device
            )
            metrics = evaluator.evaluate(k_list=[10], verbose=False)
            metrics_history.append(metrics)
            print(f"  Recall@10: {metrics['Recall@10']:.4f}, Precision@10: {metrics['Precision@10']:.4f}")
    
    print("\n" + "=" * 70)
    print("Training completed!")
    print("=" * 70 + "\n")
    
    # Step 4: Final Evaluation
    print("Step 4: Final evaluation on test set...")
    print("-" * 70)
    evaluator = Evaluator(
        model=model,
        train_data=dataset['train_data'],
        test_data=dataset['test_data'],
        num_users=dataset['num_users'],
        num_items=dataset['num_items'],
        device=device
    )
    
    final_metrics = evaluator.evaluate(k_list=[10, 20], verbose=True)
    evaluator.print_metrics(final_metrics)
    
    # Step 5: Generate Recommendations
    print("Step 5: Generating sample recommendations...")
    print("-" * 70)
    recommender = Recommender(
        model=model,
        train_data=dataset['train_data'],
        num_users=dataset['num_users'],
        num_items=dataset['num_items'],
        device=device
    )
    
    recommender.demo_recommendations(num_users=3, top_k=10)
    
    # Step 6: Visualizations
    print("Step 6: Creating visualizations...")
    print("-" * 70)
    plot_training_loss(losses)
    
    if len(metrics_history) > 1:
        plot_metrics_progression(metrics_history)
    
    # Step 7: Save Results
    print("\nStep 7: Saving results...")
    print("-" * 70)
    save_results(final_metrics, losses, config)
    
    # Save model
    model_path = 'results/lightgcn_model.pt'
    torch.save(model.state_dict(), model_path)
    print(f"Model saved to {model_path}")
    
    print("\n" + "=" * 70)
    print("EXPERIMENT COMPLETED SUCCESSFULLY!")
    print("=" * 70 + "\n")
    
    print("Summary:")
    print(f"  Final Loss: {losses[-1]:.4f}")
    print(f"  Recall@10: {final_metrics['Recall@10']:.4f}")
    print(f"  Precision@10: {final_metrics['Precision@10']:.4f}")
    print(f"  NDCG@10: {final_metrics['NDCG@10']:.4f}")
    print()


if __name__ == "__main__":
    main()
