#!/usr/bin/env python3
"""
Test Script for Mapping Tables Automation Tool

This script tests the basic functionality of the tool components.
"""

import sys
import os
import tempfile
import pandas as pd
from pathlib import Path

# Add src directory to Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

def test_excel_parser():
    """Test Excel parsing functionality."""
    print("🧪 Testing Excel Parser...")
    
    try:
        from src.parsers.excel_parser import ExcelMappingParser
        
        # Create a simple test Excel file
        test_data = [
            {
                'Source Table': 'test_source',
                'Target Table': 'test_target',
                'Source Column': 'id',
                'Target Column': 'key',
                'Data Type': 'INT',
                'Transformation': 'Direct mapping'
            }
        ]
        
        # Create temporary Excel file
        with tempfile.NamedTemporaryFile(suffix='.xlsx', delete=False) as tmp_file:
            df = pd.DataFrame(test_data)
            df.to_excel(tmp_file.name, index=False)
            
            # Test parsing
            parser = ExcelMappingParser()
            mapping_data = parser.parse(Path(tmp_file.name))
            
            if mapping_data and len(mapping_data) > 0:
                print("✓ Excel parser working correctly")
                return True
            else:
                print("❌ Excel parser returned no data")
                return False
                
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Excel parser error: {e}")
        return False


def test_ollama_connection():
    """Test Ollama connection."""
    print("🧪 Testing Ollama Connection...")
    
    try:
        from src.ai.ollama_client import OllamaClient
        
        client = OllamaClient()
        
        if client.check_model_availability():
            print("✓ Ollama connection working")
            return True
        else:
            print("⚠️  Ollama model not available")
            return False
            
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Ollama connection error: {e}")
        return False


def test_config_manager():
    """Test configuration manager."""
    print("🧪 Testing Configuration Manager...")
    
    try:
        from src.utils.config_manager import ConfigManager
        
        # Test with default config
        config_manager = ConfigManager('nonexistent_config.yaml')
        config = config_manager.load_config()
        
        if config and 'excel' in config:
            print("✓ Configuration manager working")
            return True
        else:
            print("❌ Configuration manager failed")
            return False
            
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Configuration manager error: {e}")
        return False


def test_logger():
    """Test logging functionality."""
    print("🧪 Testing Logger...")
    
    try:
        from src.utils.logger import setup_logger
        
        logger = setup_logger()
        logger.info("Test log message")
        
        print("✓ Logger working correctly")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False
    except Exception as e:
        print(f"❌ Logger error: {e}")
        return False


def main():
    """Run all tests."""
    print("🚀 Running Mapping Tables Automation Tool Tests\n")
    
    # Test dependencies
    print("📦 Checking Dependencies...")
    try:
        import pandas
        print("✓ pandas available")
    except ImportError:
        print("❌ pandas not available - install with: pip install pandas")
    
    try:
        import requests
        print("✓ requests available")
    except ImportError:
        print("❌ requests not available - install with: pip install requests")
    
    try:
        import openpyxl
        print("✓ openpyxl available")
    except ImportError:
        print("❌ openpyxl not available - install with: pip install openpyxl")
    
    print()
    
    # Run component tests
    tests = [
        ("Configuration Manager", test_config_manager),
        ("Logger", test_logger),
        ("Excel Parser", test_excel_parser),
        ("Ollama Connection", test_ollama_connection),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} test failed with exception: {e}")
            results.append((test_name, False))
        print()
    
    # Summary
    print("📋 Test Summary:")
    passed = 0
    for test_name, result in results:
        status = "✓ PASS" if result else "❌ FAIL"
        print(f"  {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\nTests passed: {passed}/{len(results)}")
    
    if passed == len(results):
        print("🎉 All tests passed! The tool is ready to use.")
        return True
    else:
        print("⚠️  Some tests failed. Check the issues above.")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)