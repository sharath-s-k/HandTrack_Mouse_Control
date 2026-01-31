"""
Quick Start Script
Helps users get started with the Virtual Mouse project
"""

import os
import sys

def print_banner():
    print("="*60)
    print("  Virtual Mouse - Hand Gesture Recognition")
    print("="*60)
    print()

def check_dependencies():
    """Check if required packages are installed"""
    print("Checking dependencies...")
    required_packages = [
        'cv2', 'mediapipe', 'tensorflow', 
        'numpy', 'sklearn', 'matplotlib'
    ]
    
    missing = []
    for package in required_packages:
        try:
            if package == 'cv2':
                import cv2
            elif package == 'mediapipe':
                import mediapipe
            elif package == 'tensorflow':
                import tensorflow
            elif package == 'numpy':
                import numpy
            elif package == 'sklearn':
                import sklearn
            elif package == 'matplotlib':
                import matplotlib
            print(f"  ✓ {package}")
        except ImportError:
            print(f"  ✗ {package} - MISSING")
            missing.append(package)
    
    if missing:
        print(f"\nPlease install missing packages:")
        print(f"  pip install -r requirements.txt")
        return False
    return True

def check_directories():
    """Check if required directories exist"""
    print("\nChecking directories...")
    dirs = ['data', 'data/raw', 'data/processed', 'data/landmarks', 'models']
    
    for dir_path in dirs:
        if not os.path.exists(dir_path):
            os.makedirs(dir_path, exist_ok=True)
            print(f"  ✓ Created {dir_path}/")
        else:
            print(f"  ✓ {dir_path}/ exists")

def check_model():
    """Check if model is trained"""
    print("\nChecking model...")
    model_path = os.path.join('models', 'gesture_model.h5')
    if os.path.exists(model_path):
        print(f"  ✓ Model found at {model_path}")
        return True
    else:
        print(f"  ✗ Model not found")
        print(f"    Run 'python src/train.py' to train the model")
        return False

def main():
    print_banner()
    
    print("Step 1: Dependency Check")
    print("-" * 60)
    deps_ok = check_dependencies()
    if not deps_ok:
        print("\nPlease install dependencies first!")
        return
    
    print("\nStep 2: Directory Setup")
    print("-" * 60)
    check_directories()
    
    print("\nStep 3: Model Check")
    print("-" * 60)
    model_exists = check_model()
    
    print("\n" + "="*60)
    print("Quick Start Guide")
    print("="*60)
    print()
    
    if not model_exists:
        print("1. Collect data:")
        print("   python src/data_collection.py")
        print()
        print("2. Train model:")
        print("   python src/train.py")
        print()
        print("3. Evaluate model:")
        print("   python src/evaluate.py")
        print()
        print("4. Run inference:")
        print("   python src/inference.py")
        print("   python src/inference.py --control  # With mouse control")
    else:
        print("Model is ready!")
        print()
        print("Run real-time inference:")
        print("  python src/inference.py")
        print("  python src/inference.py --control  # With mouse control")
        print()
        print("Or evaluate the model:")
        print("  python src/evaluate.py")
    
    print()
    print("For more information, see README.md and USAGE.md")
    print("="*60)

if __name__ == "__main__":
    main()

