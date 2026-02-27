"""
Test Runner for Diet & Fitness Assistant Chatbot
Runs all test suites and generates a report.
"""

import unittest
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def run_tests(verbosity=2):
    """
    Run all test suites.
    
    Args:
        verbosity: Output verbosity level (0-2).
        
    Returns:
        True if all tests passed, False otherwise.
    """
    # Discover and run all tests
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add test modules
    test_dir = os.path.dirname(os.path.abspath(__file__))
    
    test_modules = [
        'test_classifier',
        'test_entities',
        'test_rules',
        'test_memory',
        'test_utils',
        'test_integration'
    ]
    
    for module in test_modules:
        try:
            tests = loader.loadTestsFromName(module)
            suite.addTests(tests)
            print(f"[OK] Loaded tests from {module}")
        except Exception as e:
            print(f"[FAIL] Failed to load {module}: {e}")
    
    print("\n" + "=" * 60)
    print("Running Diet & Fitness Chatbot Test Suite")
    print("=" * 60 + "\n")
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=verbosity)
    result = runner.run(suite)
    
    # Print summary
    print("\n" + "=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    
    if result.wasSuccessful():
        print("\n[PASSED] ALL TESTS PASSED!")
    else:
        print("\n[FAILED] SOME TESTS FAILED")
        
        if result.failures:
            print("\nFailed tests:")
            for test, traceback in result.failures:
                print(f"  - {test}")
        
        if result.errors:
            print("\nError tests:")
            for test, traceback in result.errors:
                print(f"  - {test}")
    
    print("=" * 60)
    
    return result.wasSuccessful()


def run_specific_suite(suite_name, verbosity=2):
    """
    Run a specific test suite.
    
    Args:
        suite_name: Name of the test module to run.
        verbosity: Output verbosity level.
    """
    loader = unittest.TestLoader()
    
    try:
        suite = loader.loadTestsFromName(suite_name)
        runner = unittest.TextTestRunner(verbosity=verbosity)
        result = runner.run(suite)
        return result.wasSuccessful()
    except Exception as e:
        print(f"Error running {suite_name}: {e}")
        return False


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Run chatbot tests')
    parser.add_argument(
        '-m', '--module',
        help='Specific test module to run (e.g., test_classifier)',
        default=None
    )
    parser.add_argument(
        '-v', '--verbosity',
        type=int,
        choices=[0, 1, 2],
        default=2,
        help='Test output verbosity (0=quiet, 1=normal, 2=verbose)'
    )
    
    args = parser.parse_args()
    
    if args.module:
        success = run_specific_suite(args.module, args.verbosity)
    else:
        success = run_tests(args.verbosity)
    
    sys.exit(0 if success else 1)
