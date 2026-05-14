import time 

# The initial version of the AURA Framework has been started with 0.0.1.
# The version history will be maintained in seperate approach going forward.
aura_version = "0.0.1"

"""
AURA (Automated UI Regression Automation) Framework - Main Entry Point

This module serves as the command-line interface and orchestrator for the AURA test automation framework,
designed for HP Instant Ink end-to-end testing across multiple platforms.

Key Features:
- Multi-platform support: Web browsers (Chrome, Safari, Firefox), Desktop apps (Windows, Mac), Mobile apps (Android, iOS)
- Multiple execution modes: scrape (data collection), validate (test execution), noop (dry run), yaml (batch execution)
- Flexible configuration: Command-line arguments with locale, printer profiles, payment methods, and dynamic requirements
- Test flow management: Create, configure, and execute test flows with comprehensive test data
- YAML-based batch execution: Run multiple test configurations from YAML files
- Simulator integration: Support for various HP Smart simulators including onboarding variants

Architecture:
- FlowConfigError: Custom exception for configuration errors
- AURA: Main framework class handling argument parsing, configuration, and execution

    # Check framework version
    python aura.py --version

Version History:
    0.0.1 - Initial version with core framework capabilities
"""
import subprocess
import sys, os

import shutil

# Note: allure-results cleanup moved to Jenkinsfile.controller (runs once per batch, not per test)

try:
    subprocess.check_call(["dpkg", "-i", "allure_2.35.1-1_all.deb"])
except:
    None



import argparse
import subprocess
import sys
import os
import traceback
import json
import logging
from typing import Any, Dict, Optional
import openpyxl
import yaml

import re
from core.settings import Constants, framework_logger, set_framework_log_level
from core.utils import run_scrape_mode, run_validate_mode, run_noop_mode
from core.utils import (
    load_locale_data,
    load_printer_profiles,
    get_printer_details_for_country,
    load_address_for_country,
)

# try:
#     subprocess.check_call(["apt-get", "install", "-f", "-y"])
#     subprocess.check_call(["dpkg", "-i", "allure_2.35.1-1_all.deb"])
#     subprocess.check_call([sys.executable, "-m", "pip", "install", "allure-pytest"])
# except Exception as e:
#     framework_logger.error(f"Error installing allure dependencies: {e}")


class FlowConfigError(Exception):
    """
    Custom exception class for flow configuration errors.
    
    Raised when there are issues with test flow configuration such as:
    - Missing flow directories
    - Invalid locale or country settings
    - Missing address data for a country
    - Printer profile resolution errors
    """
    pass



class AURA():
    """
    AURA (Automated UI Regression Automation) Framework main class.
    
    This class serves as the central orchestrator for the Instant Ink test automation framework.
    It handles:
    - Command-line argument parsing and validation
    - Platform and simulator configuration management
    - Test flow execution across multiple platforms (web browsers, desktop apps, mobile apps)
    - Test data loading and configuration
    - YAML-based batch test execution
    
    Supports multiple execution modes:
    - scrape: Collect test data from UI elements
    - validate: Execute test validation against expected results
    - noop: Dry run mode for testing configuration
    - yaml: Execute tests defined in YAML batch files
    
    Supported platforms:
    - Web browsers: Chrome, Safari, Firefox
    - Desktop apps: Windows (Gotham/HPX), Mac (Gotham/HPX)
    - Mobile apps: Android, iOS (including onboarding variants)
    """

    def __init__(self):
        """
        Initialize the AURA framework with platform configurations.
        
        Sets up:
        - Web platform identifiers
        - Simulator platform mappings for app testing
        - Simulator configurations with platform-specific settings
        - Resolution configurations for different target platforms
        """
        self.WEB_PLATFORMS = ["web_chrome", "web_safari", "web_firefox"]

        self.SIMULATOR_PLATFORM_MAPPING: Dict[str, list] = {
            "windows_app": ["wingotham", "hpxwindows", "wingotham-od", "hpxwindows-od"],
            "mac_app": ["macgotham", "hpxmac", "macgotham-od", "hpxmac-od"],
            "android_app": ["android", "hpxandroid", "android-od", "hpxandroid-od"],
            "ios_app": ["ios", "hpxios", "ios-od", "hpxios-od"],
        }

        self.SIMULATOR_CONFIGS: Dict[str, Dict[str, Any]] = {
            "wingotham":        {"simulator_platform": "GothamDesktop"},
            "macgotham":        {"simulator_platform": "GothamMac"},
            "android":          {"simulator_platform": "Android"},
            "ios":              {"simulator_platform": "IOS"},
            "hpxwindows":       {"simulator_platform": "HpxWindows"},
            "hpxmac":           {"simulator_platform": "HpxMac"},
            "hpxandroid":       {"simulator_platform": "HpxAndroid"},
            "hpxios":           {"simulator_platform": "HpxIos"},
            "wingotham-od":     {"simulator_platform": "hpSmartWinOnboardingAgent"},
            "macgotham-od":     {"simulator_platform": "hpSmartMacOsOnboardingAgent"},
            "android-od":       {"simulator_platform": "hpSmartAndroidOnboardingAgent"},
            "ios-od":           {"simulator_platform": "hpSmartIosOnboardingAgent"},
            "hpxwindows-od":    {"simulator_platform": "hpxwindows"},
            "hpxmac-od":        {"simulator_platform": "hpxmac"},
            "hpxandroid-od":    {"simulator_platform": "hpxandroid"},
            "hpxios-od":        {"simulator_platform": "hpxios"},
        }

        self.RESOLUTION_CONFIGS: Dict[str, Dict[str, int]] = {
            "web_chrome": {"width": 1920, "height": 1080},
            "web_safari": {"width": 1920, "height": 1080},
            "web_firefox": {"width": 1920, "height": 1080},
            "windows_app": {"width": 1280, "height": 720}, # OOBE
            "mac_app": {"width": 1280, "height": 720}, # OOBE
            "android_app": {"width": 412, "height": 915}, # MOBE
            "ios_app": {"width": 430, "height": 932}, # MOBE
        }



    def parse_args(self) -> argparse.Namespace:
        """
        Parse and validate command-line arguments for AURA framework execution.
        
        Returns:
            argparse.Namespace: Parsed and validated arguments
            
        Raises:
            SystemExit: If validation fails or version/addflow flags are used
        """
        if any(arg.startswith('--version') for arg in sys.argv):
            print ("The version of the code is : ",aura_version)
            sys.exit(1)
        print ("************************* AURA Framework - Version:",aura_version,"*************************")

        if any(arg.startswith('--addflow') for arg in sys.argv):
            parser = argparse.ArgumentParser(description="Instant Ink Aura Framework")
            parser.add_argument("--addflow", help="Add a new test flow with the given name", required=True)
            return parser.parse_args()
        parser = argparse.ArgumentParser(description="Instant Ink Aura Framework")
        group = parser.add_mutually_exclusive_group(required=False)
        group.add_argument("--addflow", help="Add a new test flow with the given name")
        parser.add_argument("--tcid", required=False, help="Test Case ID for reporting purposes")
        parser.add_argument("--flow", required=False, help="Name of the test flow (folder inside test_flows/)")
        parser.add_argument("--mode", required=True, choices=["scrape", "validate", "noop", "yaml"], help="Execution mode")
        parser.add_argument("--env_config", required=False, help="Environment variables yaml file")
        parser.add_argument("--ii_config", required=False, help="Instant Ink variables yaml file")
        parser.add_argument("--stack", required=False, choices=["stage", "pie", "production"], help="Stack to target")
        parser.add_argument("--locale", required=False, help="Country name (e.g., United States, Germany, Singapore)")
        parser.add_argument("--language", help="Language code (optional, fallback to default for locale)")
        parser.add_argument("--printer_profile", help="Printer profile name (optional)")
        parser.add_argument("--easy_enroll", choices=["yes", "no"], default="no", help="Filter SKU by easy enroll flag (optional, default: no)")
        parser.add_argument("--headless", action="store_true", help="Run browser in headless mode")
        parser.add_argument("--biz_model", choices=["Flex", "E2E"], default="Flex", help="Business model: Flex (default) or E2E")
        parser.add_argument("--target", required=False, choices=["web_chrome", "web_safari", "web_firefox", "windows_app", "mac_app", "android_app", "ios_app"], help="Target platform")
        parser.add_argument("--simulator_platform", choices=self.SIMULATOR_CONFIGS.keys(), help="Simulator platform (required for app targets)")
        parser.add_argument("--debug", action="store_true", help="Enable debug logging")
        parser.add_argument("--payment_method", help="Payment method to use (e.g., credit_card_visa, credit_card_amex, paypal, paypal_2, google_pay, apple_pay, direct_debit, direct_debit_2). Defaults to credit_card_master")
        parser.add_argument("--collect_logs", nargs='?', const='both', choices=['har', 'video', 'both'], help="Collect logs: 'har' for HAR logs only, 'video' for video only, 'both' for both (default when flag is used without value)")
        parser.add_argument("--requirements", help="Dynamic requirements list e.g. --requirements [plan_pages:50,hpplus:activate,flip_shipping:skip]", default=None)
        
        # Command Line argument specific to YAML based tests execution. This is a part of YAML to Aura merge effort.
        parser.add_argument("--base_yaml", required=False, help="Name of the file where the batch run yaml's are provided")
        parser.add_argument("--batch_name", required=False, help="Name of the batch within Batch YAML") 

        args = parser.parse_args()
        
        if args.mode=="yaml":
            missing = ["--"+arg for arg in ["flow"] if getattr(args, arg) is None]
            if missing:
                parser.error(f"The following arguments are required when mode is 'yaml': {', '.join(missing)}")
        else:
            print ("No Base YAML file provided. Test will be executed from native Aura.")
            missing = ["--"+arg for arg in ["flow", "stack", "locale", "target"] if getattr(args, arg) is None]
            if missing:
                parser.error(f"The following arguments are required when mode is not 'yaml': {', '.join(missing)}")

            if args.target in self.WEB_PLATFORMS:
                if args.simulator_platform:
                    parser.error(f"--simulator_platform cannot be used with web platform '{args.target}'")
            else:
                if not args.simulator_platform:
                    parser.error(f"--simulator_platform is required for app platform '{args.target}'")
                allowed_simulators = self.SIMULATOR_PLATFORM_MAPPING.get(args.target, [])
                if args.simulator_platform not in allowed_simulators:
                    parser.error(f"--simulator_platform '{args.simulator_platform}' is not valid for '{args.target}'. Allowed: {', '.join(allowed_simulators)}")
        return args

    def build_flow_args(self, args: argparse.Namespace) -> Dict[str, Any]:
        """
        Build comprehensive flow arguments dictionary from parsed command-line arguments.
        
        This method:
        1. Validates flow directory exists
        2. Loads locale and language configuration
        3. Resolves printer profile details (if provided)
        4. Loads address data for the specified country
        5. Determines resolution configuration based on target platform
        6. Resolves simulator platform configuration for app testing
        7. Parses dynamic requirements
        
        Args:
            args: Parsed command-line arguments namespace
            
        Raises:
            FlowConfigError: If flow folder, country, or address data not found
        """
        tcid = args.tcid if hasattr(args, "tcid") and args.tcid else None

        if isinstance(tcid, str):
            tcid = tcid.strip()
            # Check if it's in list format like "[111,222,333]"
            if tcid.startswith("[") and tcid.endswith("]"):
                # Try parsing as list literal first (e.g., ["C123", "C456"])
                try:
                    import ast
                    tcid = ast.literal_eval(tcid)
                    
                    # Convert elements to strings, but preserve nested list structure
                    def convert_to_strings(lst):
                        result = []
                        for item in lst:
                            if isinstance(item, (list, tuple)):
                                # Keep nested lists as lists, but convert their elements to strings
                                result.append([str(x).strip() for x in item])
                            else:
                                result.append(str(item).strip())
                        return result
                    
                    tcid = convert_to_strings(tcid)
                except (ValueError, SyntaxError):
                    # If literal_eval fails, treat content inside brackets as comma-separated values
                    # Handles formats like [C38471735] or [C123, C456]
                    inner = tcid[1:-1].strip()
                    if inner:
                        tcid = [item.strip() for item in inner.split(",")]
                    else:
                        tcid = []
            else:
                # Parse as comma-separated string
                tcid = tcid.split(",")
                tcid = [each_tcid.strip() for each_tcid in tcid]

        flow_dir = os.path.join(Constants.TEST_FLOWS_PATH, args.flow)
        if not os.path.isdir(flow_dir):
            raise FlowConfigError(f"Flow folder not found: {flow_dir}")
        locale_map = load_locale_data()
        printer_profiles = load_printer_profiles()
        country = args.locale
        if country not in locale_map:
            raise FlowConfigError(f"Country '{country}' not in locale_map.json")
        region = locale_map[country]["region"]
        languages = locale_map[country]["languages"]
        short_code = locale_map[country]["code"]
        card_payment_gateway = locale_map[country].get("card_payment_gateway")
        language = args.language or languages[0]
        locale_code = f"{language}-{short_code}"
        framework_logger.debug(f"Resolved locale: country={country}, region={region}, lang={language}, code={locale_code}, card_payment_gateway={card_payment_gateway}")
        address = load_address_for_country(country)
        if not address:
            raise FlowConfigError(f"No address found for country: {country}")
        framework_logger.debug(f"Loaded address for {country}: {json.dumps(address)}")
        profile: Optional[str] = None
        derivative_model: Optional[str] = None
        biz_model_param: str = args.biz_model
        supplyvariant: Optional[str] = None
        if args.printer_profile:
            profile, derivative_model, supplyvariant, biz_model_param = get_printer_details_for_country(
                args.printer_profile, region, printer_profiles, args.easy_enroll, args.biz_model
            )
            framework_logger.debug(f"Printer profile resolved: profile={profile}, derivative_model={derivative_model}, supplyvariant={supplyvariant}, biz_model={biz_model_param}")
        
        # Get resolution config
        resolution_config = self.RESOLUTION_CONFIGS.get(args.target)
        
        # Get simulator platform
        simulator_platform = ""
        if args.simulator_platform:
            simulator_platform = self.SIMULATOR_CONFIGS[args.simulator_platform]["simulator_platform"]
        
        flow_args = {
            "stack":                           args.stack,
            "locale":                          country,
            "language":                        language,
            "profile":                         profile,
            "derivative_model":                derivative_model,
            "biz_model":                       biz_model_param,
            "supplyvariant":                   supplyvariant,
            "easy_enroll":                     args.easy_enroll,
            "tenant_country":                  country,
            "tenant_country_short":            short_code,
            "tenant_country_language_code":    locale_code,
            "card_payment_gateway":            card_payment_gateway,
            "payment_method":                  args.payment_method,
            "tenant_address":                  address,
            "headless":                        args.headless,
            "target":                          args.target,
            "simulator_platform":              simulator_platform,
            "target_width":                    resolution_config["width"],
            "target_height":                   resolution_config["height"],
            "collect_logs":                    args.collect_logs,
            "tcid":                            tcid,
            "requirements":                    self.parse_requirements(args.requirements) if getattr(args, 'requirements', None) else {},
        }
        framework_logger.debug(f"Flow args JSON: {json.dumps(flow_args)}")
        return flow_args

    def parse_requirements(self, req_str: Optional[str]) -> Dict[str, Any]:
        """
        Parse the --requirements command-line argument into a structured dictionary.
         
        Args: 
            req_str: Requirements string from command line (can be None)
            
        Returns:
            Dict[str, Any]: Dictionary of parsed requirements with snake_case keys
                           Empty dict if req_str is None or empty
        """
        if not req_str:
            return {}
        text = req_str.strip()
        if text.startswith('[') and text.endswith(']'):
            text = text[1:-1]
        parts = [p.strip() for p in text.split(',') if p.strip()]
        result: Dict[str, Any] = {}
        for part in parts:
            if ':' not in part:
                framework_logger.debug(f"Ignoring requirement entry without colon: {part}")
                continue
            key, value = part.split(':', 1)
            key = self.to_snake_case(key.strip())
            value = value.strip()
            if re.fullmatch(r"-?\d+", value):
                try:
                    num = int(value)
                    value = num
                except ValueError:
                    pass
            if key:
                result[key] = value
        framework_logger.debug(f"Parsed requirements: {result}")
        return result

    def to_snake_case(self, name: str) -> str:
        """
        Convert a string from camelCase or PascalCase to snake_case.
        
        Conversion rules:
        - Inserts underscore before uppercase letters that follow lowercase letters
        - Inserts underscore before uppercase letters that follow digits
        - Converts entire string to lowercase
        
        Args:
            name: String in camelCase or PascalCase format
            
        Returns:
            str: String converted to snake_case
        """
        s1 = re.sub(r'(.)([A-Z][a-z]+)', r'\1_\2', name)
        s2 = re.sub(r'([a-z0-9])([A-Z])', r'\1_\2', s1)
        return s2.lower()

    def add_flow(self, flow_name: str) -> None:
        """
        Create a new test flow directory structure with template files.
        
        Args:
            flow_name: Name of the test flow to create (will be converted to snake_case for files)
        """
        base_dir = os.path.join(Constants.TEST_FLOWS_PATH, flow_name)
        test_data_dir = os.path.join(base_dir, "test_data")
        sample_dir = os.path.join(test_data_dir, "zSample")
        os.makedirs(sample_dir, exist_ok=True)
        snake_file = self.to_snake_case(flow_name)
        flow_file = os.path.join(base_dir, f"{snake_file}.py")
        rel_path = f"test_flows/{flow_name}/{snake_file}.py"
        if not os.path.exists(flow_file):
            with open(flow_file, "w", encoding="utf-8") as f:
                f.write(f"# {rel_path}\n\n")
        init_file = os.path.join(base_dir, "__init__.py")
        if not os.path.exists(init_file):
            with open(init_file, "w", encoding="utf-8") as f:
                f.write("")
        spreadsheet_name = f"{snake_file}_testdata.xlsx"
        spreadsheet_path = os.path.join(sample_dir, spreadsheet_name)
        if not os.path.exists(spreadsheet_path):
            wb = openpyxl.Workbook()
            ws = wb.active
            ws.title = "Sheet1"
            wb.save(spreadsheet_path)

        print(f"Created flow structure for '{flow_name}' at {base_dir} (main file: {snake_file}.py, sample spreadsheet: {spreadsheet_name} in test_data/zSample)")

    def process_yaml(self, base_yaml, selected_batches=None, args=None):
        """
        Process a YAML configuration file and execute test batches.
        
        Args:
            base_yaml: Path to the YAML configuration file
            selected_batches: List of batch names to execute (None means execute all batches)
                            Can be a single string or list of strings
        """  
        base_yaml = os.path.join(os.getcwd(), "AI_YAML", "test_cases", base_yaml)
                
        try:
            # Extract test case ID from the filename (e.g., TC31409337_... -> C31409337)
            testcase_id = args.tcid if args.tcid else "C00000000"  # Default
            basename = os.path.basename(args.flow)
            # if basename.startswith("TC") and "_" in basename:
            #     testcase_id = "C" + basename.split("_")[0][2:]  # Convert TC to C prefix
            
            # Construct paths
            yaml_file_path = os.path.join(os.getcwd(), "AI_YAML", "test_cases", basename)

            param_data = args.ii_config if args.ii_config else "ii-config.yaml"
            config_path = os.path.join(os.getcwd(), "AI_YAML", "scripts", param_data)

            param_data = args.env_config if args.env_config else "env-config.yaml"
            env_config_path = os.path.join(os.getcwd(), "AI_YAML", "scripts", param_data)

            test_script = os.path.join(os.getcwd(), "AI_YAML", "scripts", "test_case_execute.py")
            log_file = os.path.join(os.getcwd(), "AI_YAML", "tmp", f"{testcase_id}.log")
            
            # Create allure results directory in build-specific location
            # Use .aura-results/<BUILD_NUMBER> if BUILD_NUMBER exists, otherwise just .aura-results
            # For AI_YAML tests, use allure-results-generated to separate from native AURA tests
            build_num = os.environ.get('BUILD_NUMBER', '')
            if build_num:
                allure_dir = os.path.join(os.getcwd(), ".aura-results", build_num, "allure-results-generated")
            else:
                allure_dir = os.path.join(os.getcwd(), ".aura-results", "allure-results-generated")
            os.makedirs(allure_dir, exist_ok=True)
            
            
            # Build pytest command
            pytest_cmd = [
                sys.executable, "-m", "pytest",
                "-s", "-v",
                f"--yaml-file={yaml_file_path}",
                f"--test-case={testcase_id}",
                f"--yaml-config={config_path}",
                f"--yaml-config={env_config_path}",
                f"--log-file={log_file}",
                f"--alluredir={allure_dir}",
                test_script
            ]

            print(f"\tRunning: {' '.join(pytest_cmd)}")
            print("\t" + "-" * 75)
            sys.stdout.flush()
            sys.stderr.flush()
            
            # Run with inherited stdout/stderr for real-time output
            result = subprocess.run(pytest_cmd, check=False)
            
            sys.stdout.flush()
            sys.stderr.flush()
            print("\t" + "-" * 75)
            if result.returncode != 0:
                print(f"\tTest {testcase_id} failed with return code {result.returncode}")
            else:
                print(f"\tTest {testcase_id} completed successfully")
            print("\t" + "-" * 75)
        except Exception as e:  
            print(f"\tError occurred while processing test: {e}")
            import traceback
            traceback.print_exc()


        # Generate Allure HTML report at test level
        try:
            allure_results_gen = self.get_allure_dir("allure-results-generated")
            allure_report_gen = self.get_allure_dir("allure-report-generated")
            allure_report = self.get_allure_dir("allure-report")
            
            # Ensure allure_report directory exists
            os.makedirs(allure_report, exist_ok=True)
            
            subprocess.run(["allure", "generate", allure_results_gen, "--output", allure_report_gen, "--clean", "--single-file",
                            "--name", "AURA Instant Ink Report"], check=True)
            framework_logger.info(f"Allure report (generated) at: {os.path.abspath(allure_report_gen)}")
                
            time.sleep(5)
            # Rename index.html to test_dashboard.html
            index_path_gen = os.path.join(allure_report_gen, "index.html")
            renamed_path_gen = os.path.join(allure_report, "test_dashboard.html")
            if os.path.exists(index_path_gen):
                os.rename(index_path_gen, renamed_path_gen)
                framework_logger.info(f"Renamed index.html to test_dashboard.html")
                
                # Inject custom JavaScript AFTER renaming to recalculate pass rate including skipped tests
                self.inject_custom_pass_rate_js(allure_report)
            else:
                framework_logger.warning(f"index.html not found at: {index_path_gen}")
        except subprocess.CalledProcessError as e:
            framework_logger.error(f"Failed to generate Allure report (generated): {e}")
        except FileNotFoundError as e:
            framework_logger.error(f"Allure executable not found: {e}")
        except Exception as e:
            framework_logger.error(f"Failed to rename Allure report (generated): {e}")



    def get_allure_dir(self, subdir: str = "allure-results") -> str:
        """
        Get the build-specific allure directory path.
        Returns .aura-results/<BUILD_NUMBER>/<subdir> if BUILD_NUMBER exists,
        otherwise returns .aura-results/<subdir>
        """
        build_num = os.environ.get('BUILD_NUMBER', '')
        if build_num:
            return os.path.join(".aura-results", build_num, subdir)
        else:
            return os.path.join(".aura-results", subdir)

    def inject_custom_pass_rate_js(self, report_dir: str) -> bool:
        """
        Modify Allure HTML report to recalculate pass rate including SKIPPED tests.
        For single-file reports, modifies the embedded data directly.
        
        Args:
            report_dir: Directory containing the generated Allure report (with test_dashboard.html or index.html)
            
        Returns:
            bool: True if modification successful, False otherwise
        """
        import re
        import json
        
        # Try both test_dashboard.html and index.html
        possible_files = [
            os.path.join(report_dir, "test_dashboard.html"),
            os.path.join(report_dir, "index.html")
        ]
        
        html_file = None
        for f in possible_files:
            if os.path.exists(f):
                html_file = f
                break
        
        if not html_file:
            framework_logger.warning(f"No HTML report found in {report_dir}")
            return False
        
        framework_logger.info(f"Modifying pass rate calculation in: {html_file}")
        
        try:
            with open(html_file, 'r', encoding='utf-8') as f:
                html_content = f.read()
            
            original_size = len(html_content)
            framework_logger.info(f"Original HTML size: {original_size} bytes")
            
            # Save original for debugging
            debug_dir = os.path.join(report_dir, "debug")
            os.makedirs(debug_dir, exist_ok=True)
            with open(os.path.join(debug_dir, "original.html"), 'w', encoding='utf-8') as f:
                f.write(html_content[:100000])  # Save first 100KB for inspection
            
            # Find and parse the embedded statistics data
            # Pattern for single-file Allure reports: "statistic":{"failed":X,"broken":X,"skipped":X,"passed":X,"unknown":X,"total":X}
            stat_pattern = r'"statistic"\s*:\s*\{[^}]+\}'
            match = re.search(stat_pattern, html_content)
            
            if not match:
                framework_logger.warning("Could not find statistic data in HTML")
                return False
            
            stat_str = match.group(0)
            framework_logger.info(f"Found statistics: {stat_str}")
            
            # Extract the JSON object
            try:
                stat_json_str = '{' + stat_str + '}'
                stat_data = json.loads(stat_json_str)
                stats = stat_data.get('statistic', {})
                
                total = stats.get('total', 0)
                passed = stats.get('passed', 0)
                failed = stats.get('failed', 0)
                broken = stats.get('broken', 0)
                skipped = stats.get('skipped', 0)
                
                framework_logger.info(f"Statistics: Total={total}, Passed={passed}, Failed={failed}, Broken={broken}, Skipped={skipped}")
                
                # Calculate correct pass rate (including skipped)
                correct_rate = round((passed / total * 100), 1) if total > 0 else 0
                
                # Calculate what Allure shows (excluding skipped)
                executed = passed + failed + broken
                allure_rate = round((passed / executed * 100), 1) if executed > 0 else 0
                
                framework_logger.info(f"Allure shows: {allure_rate}% (excluding skipped)")
                framework_logger.info(f"Correct rate: {correct_rate}% (including skipped)")
                
                # Strategy: Replace ALL occurrences of the pass percentage in the HTML
                # Use multiple aggressive patterns to catch all display locations
                
                replacements_made = 0
                old_rate_str = f"{int(allure_rate)}" if allure_rate == int(allure_rate) else f"{allure_rate}"
                new_rate_str = f"{int(correct_rate)}" if correct_rate == int(correct_rate) else f"{correct_rate}"
                
                # Pattern 1: Text content like >100%< or >33.3%<
                patterns_to_try = [
                    (rf'>{old_rate_str}%<', f'>{new_rate_str}%<'),
                    (rf'>{allure_rate}%<', f'>{correct_rate}%<'),
                    (rf'>{int(allure_rate)}%<', f'>{new_rate_str}%<'),
                ]
                
                for pattern, replacement in patterns_to_try:
                    count = len(re.findall(pattern, html_content))
                    if count > 0:
                        html_content = re.sub(pattern, replacement, html_content)
                        replacements_made += count
                        framework_logger.info(f"Replaced {count} occurrence(s) of pattern: {pattern}")
                
                # Pattern 2: SVG text elements (for circular charts)
                svg_pattern = r'(<text[^>]*>)(\d+(?:\.\d+)?)(%</text>)'
                svg_matches = list(re.finditer(svg_pattern, html_content))
                for match in svg_matches:
                    old_pct = match.group(2)
                    # Only replace if it matches the Allure calculation
                    if abs(float(old_pct) - allure_rate) < 0.1:
                        html_content = html_content.replace(match.group(0), f"{match.group(1)}{new_rate_str}{match.group(3)}")
                        replacements_made += 1
                        framework_logger.info(f"Replaced SVG text: {old_pct}% -> {new_rate_str}%")
                
                # Pattern 3: Data attributes and computed values
                data_patterns = [
                    (rf'data-value="{old_rate_str}"', f'data-value="{new_rate_str}"'),
                    (rf'data-percent="{old_rate_str}"', f'data-percent="{new_rate_str}"'),
                    (rf'"percent":{old_rate_str}', f'"percent":{new_rate_str}'),
                ]
                
                for pattern, replacement in data_patterns:
                    count = len(re.findall(pattern, html_content))
                    if count > 0:
                        html_content = re.sub(pattern, replacement, html_content)
                        replacements_made += count
                        framework_logger.info(f"Replaced {count} data attribute(s)")
                
                # Pattern 4: If no replacements yet and we have skipped tests with 100% pass on executed
                if replacements_made == 0 and skipped > 0 and failed == 0 and broken == 0:
                    # Aggressively replace ANY occurrence of 100% in the first 50KB (overview section)
                    overview_section = html_content[:50000]
                    overview_section = re.sub(r'(\D)100(%\D)', rf'\g<1>{new_rate_str}\g<2>', overview_section)
                    html_content = overview_section + html_content[50000:]
                    replacements_made += 1
                    framework_logger.info(f"Applied aggressive replacement: 100% -> {new_rate_str}% in overview")
                
                # Add a visible note about the calculation
                note_html = f'''
<div style="position: fixed; bottom: 10px; right: 10px; background: #fff3cd; border: 1px solid #ffc107; padding: 8px 12px; border-radius: 6px; font-size: 12px; box-shadow: 0 2px 8px rgba(0,0,0,0.15); z-index: 9999; max-width: 350px;">
    <strong>ℹ️ Pass Rate Calculation:</strong><br>
    <span style="font-family: monospace; font-size: 11px;">
    Passed: {passed} | Failed: {failed} | Skipped: {skipped} | Total: {total}<br>
    Pass Rate: {passed}/{total} = <strong>{correct_rate}%</strong> (including skipped tests)
    </span>
</div>
'''
                
                if '</body>' in html_content:
                    html_content = html_content.replace('</body>', f'{note_html}\n</body>')
                elif '</html>' in html_content:
                    html_content = html_content.replace('</html>', f'{note_html}\n</html>')
                
                framework_logger.info(f"Made {replacements_made} replacements total")
                
                # Save modified section for debugging
                with open(os.path.join(debug_dir, "statistics.txt"), 'w', encoding='utf-8') as f:
                    f.write(f"Total: {total}\n")
                    f.write(f"Passed: {passed}\n")
                    f.write(f"Failed: {failed}\n")
                    f.write(f"Broken: {broken}\n")
                    f.write(f"Skipped: {skipped}\n")
                    f.write(f"Allure Rate (excluding skipped): {allure_rate}%\n")
                    f.write(f"Correct Rate (including skipped): {correct_rate}%\n")
                    f.write(f"Replacements Made: {replacements_made}\n")
                
            except json.JSONDecodeError as e:
                framework_logger.error(f"Failed to parse statistics JSON: {e}")
                return False
            
            # Write back the modified HTML
            with open(html_file, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            # Save modified snippet for debugging
            with open(os.path.join(debug_dir, "modified.html"), 'w', encoding='utf-8') as f:
                f.write(html_content[:100000])  # Save first 100KB
            
            framework_logger.info(f"Successfully modified pass rate in {html_file}")
            framework_logger.info(f"Debug files saved to: {debug_dir}")
            return True
            
        except Exception as e:
            framework_logger.error(f"Failed to modify pass rate: {e}")
            import traceback
            traceback.print_exc()
            return False

    def aura(self) -> None:
        """
        Main entry point for AURA framework execution.
        
        This method orchestrates the entire test execution flow:
        
       Error Handling:
        - FlowConfigError: Configuration/setup errors (exits with code 1)
        - General exceptions: Logs full traceback and exits with code 1
        
        Exit Codes:
        - 0: Successful execution
        - 1: Configuration error or unhandled exception
        """
        
        args = self.parse_args()

        if args.mode=="yaml":
            print ("Test will be executed from YAML based approach.") 
            base_yaml = args.flow
            selected_batch = args.batch_name if args.batch_name else None
            self.process_yaml(base_yaml, selected_batch, args)

        else:
            if hasattr(args, "debug") and args.debug:
                set_framework_log_level(logging.DEBUG)
                framework_logger.debug("Debug logging enabled via --debug")
            if hasattr(args, "addflow") and args.addflow:
                self.add_flow(args.addflow)
                return
            try:
                flow_args = self.build_flow_args(args)
                framework_logger.info(f"Flow arguments: {json.dumps(flow_args, indent=2)}")
                if args.mode == "scrape":
                    run_scrape_mode(args.flow, flow_args)
                elif args.mode == "validate":
                    run_validate_mode(args.flow, flow_args)
                elif args.mode == "noop":
                    run_noop_mode(args.flow, flow_args)
                else:
                    framework_logger.error(f"Invalid mode: {args.mode}")
                    sys.exit(1)
            except FlowConfigError as e:
                framework_logger.error(str(e))
                sys.exit(1)
            except Exception:
                framework_logger.error(f"Unhandled exception:\n{traceback.format_exc()}")
                sys.exit(1)

        # time.sleep(30)
        # print ("AURA execution completed, and Allure related json has to be removed")
        # allure_results_gen_folder = self.get_allure_dir("allure-results-generated")

        # if os.path.exists(allure_results_gen_folder):
        #     shutil.rmtree(allure_results_gen_folder)
        #     print(f"Deleted folder: {allure_results_gen_folder}")
        # else:
        #     print(f"Folder does not exist: {allure_results_gen_folder}")

if __name__ == "__main__":
    """
    Script entry point when executed directly.
    
    Creates an instance of the AURA framework and invokes the main execution method.
    This allows the framework to be run as a standalone script from the command line.
    """
    aura_obj = AURA()
    aura_obj.aura()
