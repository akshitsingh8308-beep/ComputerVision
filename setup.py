"""
Install and setup instructions for the Object Detection project.
"""

import os
import sys
from pathlib import Path

def setup_directories():
    """Create necessary project directories."""
    directories = [
        'data',
        'results',
        'models',
        'src',
        'config'
    ]
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✓ Created/verified directory: {directory}")


def verify_installation():
    """Verify that all dependencies are installed correctly."""
    print("\nVerifying installation...")
    
    try:
        import cv2
        print(f"✓ OpenCV {cv2.__version__} installed")
    except ImportError:
        print("✗ OpenCV not installed. Run: pip install opencv-python")
        return False
    
    try:
        import numpy
        print(f"✓ NumPy {numpy.__version__} installed")
    except ImportError:
        print("✗ NumPy not installed. Run: pip install numpy")
        return False
    
    try:
        import PIL
        print(f"✓ Pillow installed")
    except ImportError:
        print("✗ Pillow not installed. Run: pip install Pillow")
        return False
    
    return True


def main():
    """Main setup function."""
    print("=" * 60)
    print("Object Detection Project Setup")
    print("=" * 60)
    
    # Create directories
    print("\nSetting up directories...")
    setup_directories()
    
    # Verify installation
    if verify_installation():
        print("\n" + "=" * 60)
        print("✓ Setup completed successfully!")
        print("=" * 60)
        print("\nNext steps:")
        print("1. Run demo: python src/main.py --demo")
        print("2. Process image: python src/main.py --image data/test.jpg")
        print("3. Read documentation: cat README.md")
        return 0
    else:
        print("\n✗ Setup failed. Please install missing dependencies.")
        return 1


if __name__ == '__main__':
    sys.exit(main())
