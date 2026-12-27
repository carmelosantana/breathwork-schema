#!/usr/bin/env python3
"""
Simple test runner for Breathwork Schema validation.

This script runs all tests and provides a summary of results.
"""

import sys
import subprocess
from pathlib import Path

def check_dependencies():
    """Check if required dependencies are installed."""
    try:
        import jsonschema
        print("✓ jsonschema library found")
        return True
    except ImportError:
        print("✗ jsonschema library not found")
        print("Install with: pip install jsonschema")
        return False

def run_schema_validation():
    """Run the schema validation tests."""
    print("=" * 60)
    print("BREATHWORK SCHEMA VALIDATION TESTS")
    print("=" * 60)
    
    if not check_dependencies():
        return False
    
    # Get the project root and test file
    project_root = Path(__file__).parent
    test_file = project_root / "tests" / "test_schema.py"
    
    if not test_file.exists():
        print(f"✗ Test file not found: {test_file}")
        return False
    
    print(f"Running tests from: {test_file}")
    print("-" * 60)
    
    # Run the tests
    try:
        result = subprocess.run([
            sys.executable, str(test_file)
        ], capture_output=False, text=True)
        
        success = result.returncode == 0
        
        print("-" * 60)
        if success:
            print("✓ All tests passed!")
        else:
            print("✗ Some tests failed!")
        
        return success
        
    except Exception as e:
        print(f"✗ Error running tests: {e}")
        return False

def validate_example_files():
    """Quick validation of example files."""
    print("\nQuick validation of example files:")
    print("-" * 30)
    
    try:
        import json
        from jsonschema import Draft202012Validator
        
        project_root = Path(__file__).parent
        schema_path = project_root / "schema.json"
        examples_path = project_root / "examples"
        
        # Load schema
        with open(schema_path) as f:
            schema = json.load(f)
        
        validator = Draft202012Validator(schema)
        
        # Validate examples
        if examples_path.exists():
            example_files = list(examples_path.glob("*.breath"))
            for example_file in example_files:
                try:
                    with open(example_file) as f:
                        example_data = json.load(f)
                    validator.validate(example_data)
                    print(f"✓ {example_file.name}")
                except Exception as e:
                    print(f"✗ {example_file.name}: {e}")
                    return False
            
            if example_files:
                print(f"\n✓ All {len(example_files)} example files are valid!")
            else:
                print("No example files found")
        else:
            print("Examples directory not found")
        
        return True
        
    except Exception as e:
        print(f"✗ Error validating examples: {e}")
        return False

def main():
    """Main function to run all validations."""
    print("Breathwork Schema Test Runner v0.2.0")
    print()
    
    # Run comprehensive tests
    tests_passed = run_schema_validation()
    
    # Quick example validation
    examples_valid = validate_example_files()
    
    # Final summary
    print("\n" + "=" * 60)
    print("SUMMARY")
    print("=" * 60)
    
    if tests_passed and examples_valid:
        print("✓ All validations passed!")
        print("✓ Schema is valid and ready for use")
        return 0
    else:
        print("✗ Some validations failed")
        print("✗ Please check the errors above")
        return 1

if __name__ == "__main__":
    sys.exit(main())
