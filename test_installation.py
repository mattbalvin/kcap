#!/usr/bin/env python3
"""
Test script to verify that all dependencies are properly installed
and basic functionality works.
"""

import sys
import importlib

def test_imports():
    """Test that all required modules can be imported."""
    required_modules = [
        'pygetwindow',
        'pyautogui', 
        'PIL',
        'cv2',
        'numpy',
        'skimage.metrics',
        'tkinter'
    ]
    
    print("Testing imports...")
    failed_imports = []
    
    for module in required_modules:
        try:
            importlib.import_module(module)
            print(f"✓ {module}")
        except ImportError as e:
            print(f"✗ {module}: {e}")
            failed_imports.append(module)
    
    if failed_imports:
        print(f"\nFailed to import: {', '.join(failed_imports)}")
        print("Please install missing dependencies with: pip install -r requirements.txt")
        return False
    else:
        print("\n✓ All imports successful!")
        return True

def test_basic_functionality():
    """Test basic functionality without GUI."""
    try:
        from remote_window_controller import WindowController
        
        print("\nTesting basic functionality...")
        controller = WindowController()
        
        # Test window enumeration
        windows = controller.get_available_windows()
        print(f"✓ Found {len(windows)} windows")
        
        if windows:
            print("Sample windows:")
            for i, (title, handle) in enumerate(windows[:3]):  # Show first 3
                print(f"  {i}: {title}")
        
        return True
        
    except Exception as e:
        print(f"✗ Basic functionality test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("Remote Window Controller - Installation Test")
    print("=" * 50)
    
    # Test imports
    imports_ok = test_imports()
    
    if imports_ok:
        # Test basic functionality
        functionality_ok = test_basic_functionality()
        
        if functionality_ok:
            print("\n✓ All tests passed! The application should work correctly.")
            print("\nTo run the application:")
            print("  uv run python -m remote_window_controller")
            print("  or")
            print("  run.bat")
        else:
            print("\n✗ Some functionality tests failed.")
    else:
        print("\n✗ Import tests failed. Please install missing dependencies.")
        print("Run: uv sync")
    
    print("\nPress Enter to exit...")
    input()

if __name__ == "__main__":
    main()
