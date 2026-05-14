#!/usr/bin/env python3
"""
Test Group Execution Wrapper for AURA Framework

This script mimics Jenkins behavior for executing test groups locally.
It reads test configurations from test_suite_matrix.json and executes them
sequentially or in batches.

Usage:
    python run_test_group.py --group smoke
    python run_test_group.py --group regression --max-parallel 5
    python run_test_group.py --group high_regression --build-number 123
    python run_test_group.py --list-groups
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime
from pathlib import Path


class TestGroupRunner:
    """Executes test groups similar to Jenkins pipeline behavior"""
    
    def __init__(self, matrix_file="test_flows_config/test_suite_matrix.json"):
        self.matrix_file = matrix_file
        self.matrix = self._load_matrix()
        self.results_root = ".aura-results"
        
    def _load_matrix(self):
        """Load test suite matrix from JSON file"""
        if not os.path.exists(self.matrix_file):
            print(f"Error: Matrix file not found: {self.matrix_file}")
            sys.exit(1)
            
        with open(self.matrix_file, 'r') as f:
            return json.load(f)
    
    def list_groups(self):
        """List all available test groups"""
        print("\nAvailable test groups:")
        print("-" * 50)
        for group_name in sorted(self.matrix.keys()):
            test_count = len(self.matrix[group_name])
            print(f"  {group_name:<30} ({test_count} tests)")
        print()
        
    def validate_test(self, test, index):
        """Validate required fields in test configuration"""
        # For yaml mode, STACK, LOCALE, and TARGET are embedded in the YAML file
        if test.get('MODE') == 'yaml':
            required_keys = ['FLOW', 'MODE']
        else:
            required_keys = ['FLOW', 'MODE', 'STACK', 'LOCALE', 'TARGET']
        
        missing = []
        
        for key in required_keys:
            if key not in test or test[key] is None or str(test[key]).strip() == "":
                missing.append(f"Test#{index+1} missing key: {key} (FLOW={test.get('FLOW', 'n/a')})")
        
        return missing
    
    def build_aura_command(self, test):
        """Build aura.py command from test configuration"""
        args = [
            sys.executable, "aura.py",
            "--flow", test['FLOW'],
            "--mode", test['MODE']
        ]
        
        # For yaml mode, STACK and LOCALE are in the YAML file, not required here
        if test.get('MODE') != 'yaml':
            args.extend(["--stack", test['STACK']])
            args.extend(["--locale", test['LOCALE']])
        
        # Add optional flags
        headless = test.get('HEADLESS', False)
        if isinstance(headless, bool):
            if headless:
                args.append("--headless")
        elif str(headless).lower() in ['true', '1', 'yes']:
            args.append("--headless")
        
        debug = test.get('DEBUG', False)
        if isinstance(debug, bool):
            if debug:
                args.append("--debug")
        elif str(debug).lower() in ['true', '1', 'yes']:
            args.append("--debug")
        
        # Add optional parameters
        if test.get('LANGUAGE'):
            args.extend(["--language", test['LANGUAGE']])
        
        if test.get('PRINTER_PROFILE'):
            args.extend(["--printer_profile", test['PRINTER_PROFILE']])
        
        if test.get('EASY_ENROLL'):
            args.extend(["--easy_enroll", test['EASY_ENROLL']])
        
        if test.get('BIZ_MODEL'):
            args.extend(["--biz_model", test['BIZ_MODEL']])
        
        # TARGET is only required for non-yaml mode
        if test.get('MODE') != 'yaml':
            if not test.get('TARGET'):
                raise ValueError(f"Missing TARGET for test (FLOW='{test['FLOW']}')")
            args.extend(["--target", test['TARGET']])
        
        if test.get('TCID'):
            args.extend(["--tcid", test['TCID']])
        
        if test.get('TCIDS'):
            # Convert list to comma-separated string if needed
            tcids = test['TCIDS']
            if isinstance(tcids, list):
                tcids = ','.join(tcids)
            args.extend(["--tcid", str(tcids)])
        
        if test.get('REQUIREMENTS'):
            args.extend(["--requirements", test['REQUIREMENTS']])
        
        if test.get('SIMULATOR_PLATFORM'):
            args.extend(["--simulator_platform", test['SIMULATOR_PLATFORM']])
        
        if test.get('PAYMENT_METHOD'):
            args.extend(["--payment_method", test['PAYMENT_METHOD']])
        
        return args
    
    def run_test(self, test, index, total):
        """Execute a single test"""
        print("\n" + "=" * 80)
        print(f"Test {index+1}/{total}: {test['FLOW']}")
        print("=" * 80)
        
        try:
            cmd = self.build_aura_command(test)
            print(f"Command: {' '.join(cmd)}")
            print("-" * 80)
            
            result = subprocess.run(cmd, check=False)
            
            if result.returncode != 0:
                print(f"\n[FAILED] Test {index+1} failed with return code {result.returncode}")
                return False
            else:
                print(f"\n[PASSED] Test {index+1} completed successfully")
                return True
                
        except Exception as e:
            print(f"\n[ERROR] Test {index+1} raised exception: {e}")
            return False
    
    def run_group(self, group_name, max_parallel=1, build_number=None):
        """Execute all tests in a group"""
        
        if group_name not in self.matrix:
            print(f"Error: Invalid test group '{group_name}'")
            print(f"Available groups: {', '.join(sorted(self.matrix.keys()))}")
            sys.exit(1)
        
        tests = self.matrix[group_name]
        
        if not tests:
            print(f"No tests found for group '{group_name}'")
            return
        
        # Validate all tests
        print(f"\nValidating {len(tests)} tests in group '{group_name}'...")
        all_errors = []
        for i, test in enumerate(tests):
            errors = self.validate_test(test, i)
            all_errors.extend(errors)
        
        if all_errors:
            print("Validation errors found:")
            for error in all_errors:
                print(f"  - {error}")
            sys.exit(1)
        
        # Set BUILD_NUMBER environment variable if provided
        if build_number:
            os.environ['BUILD_NUMBER'] = str(build_number)
            results_dir = os.path.join(self.results_root, str(build_number))
        else:
            # Use timestamp if no build number provided
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            os.environ['BUILD_NUMBER'] = timestamp
            results_dir = os.path.join(self.results_root, timestamp)
        
        os.makedirs(results_dir, exist_ok=True)
        
        print(f"\n{'='*80}")
        print(f"Starting test group: {group_name}")
        print(f"Total tests: {len(tests)}")
        print(f"Results directory: {results_dir}")
        print(f"BUILD_NUMBER: {os.environ['BUILD_NUMBER']}")
        print(f"{'='*80}\n")
        
        # Execute tests (sequential execution for now)
        passed = 0
        failed = 0
        
        for i, test in enumerate(tests):
            success = self.run_test(test, i, len(tests))
            if success:
                passed += 1
            else:
                failed += 1
        
        # Summary
        print("\n" + "=" * 80)
        print("EXECUTION SUMMARY")
        print("=" * 80)
        print(f"Total tests:  {len(tests)}")
        print(f"Passed:       {passed}")
        print(f"Failed:       {failed}")
        print(f"Success rate: {(passed/len(tests)*100):.1f}%")
        print(f"Results: {results_dir}")
        print("=" * 80)
        
        # Generate Allure report
        self._generate_allure_report(results_dir)
        
        return failed == 0
    
    def _generate_allure_report(self, results_dir):
        """Generate Allure HTML report from JSON results"""
        allure_results = os.path.join(results_dir, "allure-results")
        allure_results_gen = os.path.join(results_dir, "allure-results-generated")
        allure_report = os.path.join(results_dir, "allure-report")
        
        # Check which allure-results directory exists
        if os.path.exists(allure_results_gen) and os.listdir(allure_results_gen):
            source_dir = allure_results_gen
            report_type = "generated"
        elif os.path.exists(allure_results) and os.listdir(allure_results):
            source_dir = allure_results
            report_type = "standard"
        else:
            print(f"\nNo Allure results found in:")
            print(f"  {allure_results}")
            print(f"  {allure_results_gen}")
            return
        
        print(f"\n{'='*80}")
        print("GENERATING ALLURE REPORT")
        print("=" * 80)
        print(f"Results: {source_dir} ({report_type})")
        print(f"Report:  {allure_report}")
        
        try:
            # Check if allure is available
            check_cmd = ["allure", "--version"]
            subprocess.run(check_cmd, check=True, capture_output=True, text=True, shell=True)
            
            # Generate Allure report
            cmd = ["allure", "generate", source_dir, "--output", allure_report, "--clean", "--single-file",
                   "--name", "AURA Instant Ink Report"]
            result = subprocess.run(cmd, check=True, capture_output=True, text=True, shell=True)
            
            print(f"✓ Allure report generated successfully")
            
            # Adjust pass rate calculation to include SKIPPED tests
            adjust_script = os.path.join(os.path.dirname(__file__), "adjust_allure_pass_rate.py")
            if os.path.exists(adjust_script):
                try:
                    adjust_cmd = ["python3", adjust_script, allure_report]
                    subprocess.run(adjust_cmd, check=True, capture_output=True, text=True)
                    print(f"✓ Pass rate adjusted to include SKIPPED tests")
                except subprocess.CalledProcessError as adjust_err:
                    print(f"⚠️  Pass rate adjustment failed: {adjust_err}")
            
            # Check for index.html
            index_path = os.path.join(allure_report, "index.html")
            if os.path.exists(index_path):
                print(f"  Report: {index_path}")
                print(f"\nTo view the report, run:")
                print(f"  allure open {allure_report}")
            else:
                print(f"  Warning: index.html not found in {allure_report}")
            
        except subprocess.CalledProcessError as e:
            print(f"✗ Failed to generate Allure report")
            if e.stderr:
                print(f"  Error: {e.stderr}")
            print(f"\nTrying alternative method...")
            self._try_alternative_report_generation(source_dir, allure_report)
        except FileNotFoundError:
            print(f"✗ Allure command not found in PATH")
            print(f"\nPlease ensure Allure is installed and available in your PATH:")
            print(f"  - Windows: Download from https://github.com/allure-framework/allure2/releases")
            print(f"  - Or install via: scoop install allure")
            print(f"\nAlternatively, you can view results manually:")
            print(f"  allure serve {source_dir}")
        except Exception as e:
            print(f"✗ Unexpected error generating report: {e}")
        
        print("=" * 80)
    
    def _try_alternative_report_generation(self, source_dir, report_dir):
        """Try alternative methods to generate report"""
        try:
            # Try without shell=True
            cmd = ["allure", "generate", source_dir, "-o", report_dir, "--clean"]
            subprocess.run(cmd, check=True, capture_output=True, text=True)
            print(f"✓ Report generated using alternative method")
            print(f"  Report: {os.path.join(report_dir, 'index.html')}")
        except Exception as e:
            print(f"✗ Alternative method also failed: {e}")


def main():
    parser = argparse.ArgumentParser(
        description="Execute AURA test groups (mimics Jenkins behavior)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # List available test groups
  python run_test_group.py --list-groups
  
  # Run smoke tests
  python run_test_group.py --group smoke
  
  # Run regression with custom build number
  python run_test_group.py --group regression --build-number 123
  
  # Run with specific max parallel (future enhancement)
  python run_test_group.py --group high_regression --max-parallel 5
        """
    )
    
    parser.add_argument(
        '--group',
        type=str,
        help='Test group name to execute (e.g., smoke, regression, high_regression)'
    )
    
    parser.add_argument(
        '--max-parallel',
        type=int,
        default=1,
        help='Maximum parallel tests (default: 1, sequential execution)'
    )
    
    parser.add_argument(
        '--build-number',
        type=str,
        help='Build number for results directory (default: timestamp)'
    )
    
    parser.add_argument(
        '--list-groups',
        action='store_true',
        help='List all available test groups'
    )
    
    parser.add_argument(
        '--matrix-file',
        type=str,
        default='test_flows_config/test_suite_matrix.json',
        help='Path to test suite matrix JSON file'
    )
    
    args = parser.parse_args()
    
    # Create runner instance
    runner = TestGroupRunner(matrix_file=args.matrix_file)
    
    # List groups if requested
    if args.list_groups:
        runner.list_groups()
        return
    
    # Validate group parameter
    if not args.group:
        print("Error: --group parameter is required")
        print("Use --list-groups to see available groups")
        parser.print_help()
        sys.exit(1)
    
    # Run the test group
    success = runner.run_group(
        group_name=args.group,
        max_parallel=args.max_parallel,
        build_number=args.build_number
    )
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
