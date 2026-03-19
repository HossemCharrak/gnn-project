"""
Test Script
Verifies that all dependencies are installed correctly and code runs.
"""

import sys


def test_imports():
    """Test if all required packages can be imported."""
    print("Testing imports...")
    
    required_packages = [
        ('torch', 'PyTorch'),
        ('torch_geometric', 'PyTorch Geometric'),
        ('pandas', 'Pandas'),
        ('numpy', 'NumPy'),
        ('matplotlib', 'Matplotlib'),
        ('sklearn', 'scikit-learn'),
        ('requests', 'Requests'),
    ]
    
    failed = []
    
    for package, name in required_packages:
        try:
            __import__(package)
            print(f"  ✓ {name}")
        except ImportError:
            print(f"  ✗ {name} - NOT FOUND")
            failed.append(name)
    
    if failed:
        print(f"\n❌ Missing packages: {', '.join(failed)}")
        print("\nInstall with: pip install -r requirements.txt")
        return False
    else:
        print("\n✅ All packages installed correctly!")
        return True


def test_modules():
    """Test if all project modules can be imported."""
    print("\nTesting project modules...")
    
    modules = [
        'data_loader',
        'model',
        'train',
        'evaluate',
        'recommend',
    ]
    
    failed = []
    
    for module in modules:
        try:
            __import__(module)
            print(f"  ✓ {module}.py")
        except Exception as e:
            print(f"  ✗ {module}.py - ERROR: {e}")
            failed.append(module)
    
    if failed:
        print(f"\n❌ Module errors: {', '.join(failed)}")
        return False
    else:
        print("\n✅ All modules load successfully!")
        return True


def test_basic_functionality():
    """Test basic model creation and forward pass."""
    print("\nTesting basic functionality...")
    
    try:
        import torch
        from model import LightGCN
        
        # Create a small model
        model = LightGCN(num_users=10, num_items=20, embedding_dim=8, num_layers=2)
        
        # Create dummy graph
        edge_index = torch.randint(0, 30, (2, 50))
        
        # Forward pass
        user_emb, item_emb = model.get_embedding(edge_index)
        
        assert user_emb.shape == (10, 8), "User embedding shape incorrect"
        assert item_emb.shape == (20, 8), "Item embedding shape incorrect"
        
        print("  ✓ Model creation")
        print("  ✓ Forward pass")
        print("  ✓ Embedding shapes")
        
        print("\n✅ Basic functionality works!")
        return True
        
    except Exception as e:
        print(f"\n❌ Functionality test failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 70)
    print("GNN RECOMMENDER SYSTEM - INSTALLATION TEST")
    print("=" * 70)
    print()
    
    results = []
    
    results.append(("Import Test", test_imports()))
    results.append(("Module Test", test_modules()))
    results.append(("Functionality Test", test_basic_functionality()))
    
    print("\n" + "=" * 70)
    print("TEST SUMMARY")
    print("=" * 70)
    
    for test_name, passed in results:
        status = "PASSED ✅" if passed else "FAILED ❌"
        print(f"{test_name:25s}: {status}")
    
    print("=" * 70)
    
    if all(result[1] for result in results):
        print("\n🎉 ALL TESTS PASSED! You're ready to run the project.")
        print("\nNext step: python main.py")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please fix the issues above.")
        print("\nTry: pip install -r requirements.txt")
        return 1


if __name__ == "__main__":
    sys.exit(main())
