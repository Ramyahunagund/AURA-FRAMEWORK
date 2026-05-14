import pytest
from core.settings import framework_logger
from core.allure_reporter import AllureReporter
import ast
import time
import inspect
import re
import allure
import os
import json

def pytest_addoption(parser):
    """Add custom command line options for passing variables from utils.py"""
    
    parser.addoption(
        "--test_id",
        action="store",
        default=None,
        help="Test ID to retrieve stage_callback from registry"
    )
    parser.addoption(
        "--tc_tracer",
        action="store",
        default="unknown", 
        help="Test case IDs to pass to tests"
    )


@pytest.fixture
def stage_callback(pytestconfig):
    """Retrieve stage_callback function from global registry"""
    test_id = pytestconfig.getoption("test_id")
    
    if test_id:
        # Import the registry from utils
        from core.utils import _STAGE_CALLBACK_REGISTRY
        
        # Retrieve the actual callback function
        callback = _STAGE_CALLBACK_REGISTRY.get(test_id)
        
        if callback:
            framework_logger.info(f"Retrieved stage_callback for test_id: {test_id}")
            return callback
        else:
            framework_logger.warning(f"No stage_callback found in registry for test_id: {test_id}")
    
    # Fallback: return a no-op function
    def dummy_callback(context: str, page=None, screenshot_only=False, sub_context=None, animations=False):
        """Dummy callback - does nothing. Real callback not found in registry."""
        framework_logger.warning(f"stage_callback called but using dummy (context={context})")
        pass
    
    return dummy_callback

@pytest.fixture
def tc_tracer(pytestconfig):
    """Provide environment from command line"""
    tc = pytestconfig.getoption("tc_tracer")
    tc_list = ast.literal_eval(tc)
    return tc_list

@pytest.fixture
def main_execution():
    """Provide main execution context from command line"""
    print ("Performing the intiial setup for main execution")
    yield
    print ("Tearing down the main execution context")


@pytest.fixture
def reporter(tc_tracer):
    """Create and provide AllureReporter instance for all tests"""
    # Convert nested lists to comma-separated strings
    # Example: [111,[222,333,444],555] -> ['111', '222,333,444', '555']
    def process_tc_ids(lst):
        result = []
        for item in lst:
            if isinstance(item, (list, tuple)):
                # Join nested list items with commas
                result.append(','.join(str(x) for x in item))
            else:
                result.append(str(item))
        return result
    
    processed_tc_ids = process_tc_ids(tc_tracer)
    return AllureReporter(processed_tc_ids)

@pytest.fixture(scope="session", autouse=True)
def session_cleanup():
    """Execute after all tests complete - runs once per test session"""
    print("SESSION START: All tests will now begin")

    yield  # All tests run here
    time.sleep(5)


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """Hook to capture test execution and handle skipped validations"""
    outcome = yield
    rep = outcome.get_result()
    
    # Store the test result in the item for later access
    setattr(item, f"rep_{rep.when}", rep)
    
    # If test failed during call phase, mark remaining validations as skipped
    if rep.when == "call" and rep.failed:
        try:
            # Get the test function
            test_func = item.obj
            
            # Get the source code of the test function
            source_lines = inspect.getsourcelines(test_func)[0]
            source_code = ''.join(source_lines)
            
            # Find the line number where exception occurred
            if rep.longrepr:
                # Extract line number from traceback
                traceback_text = str(rep.longrepr)
                # Parse to find which line failed
                
            # Find all reporter.validate() calls in the source code
            # But exclude those inside except blocks
            validate_pattern = r'reporter\.validate\s*\(\s*[^,]+\s*,\s*["\']([^"\']+)["\']\s*\)'
            
            # Parse source code to find validate() calls NOT in except blocks
            matches = []
            matches_line_numbers = []  # Track line numbers of validations in try blocks
            in_try_block = False
            in_except_block = False
            try_indent = 0
            except_indent = 0
            
            print(f"DEBUG: Parsing {len(source_lines)} lines of source code")
            
            for line_num, line in enumerate(source_lines, 1):
                current_indent = len(line) - len(line.lstrip())
                
                # Check if we're entering a try block
                if re.match(r'\s*try\s*:', line):
                    in_try_block = True
                    try_indent = current_indent
                    print(f"DEBUG: Line {line_num} - Entering try block (indent={current_indent})")
                
                # Check if we're entering an except block (must be at same indent as try)
                elif re.match(r'\s*except\s+', line):
                    if in_try_block and current_indent == try_indent:
                        in_except_block = True
                        except_indent = current_indent
                        in_try_block = False
                        print(f"DEBUG: Line {line_num} - Entering except block (indent={current_indent})")
                
                # Check if we're exiting the except block (dedent to or below except level)
                elif in_except_block:
                    if line.strip() and current_indent <= except_indent:
                        in_except_block = False
                        print(f"DEBUG: Line {line_num} - Exiting except block (line indent={current_indent}, except indent={except_indent})")
                
                # Only capture validate() calls outside except blocks
                if not in_except_block:
                    match = re.search(validate_pattern, line)
                    if match:
                        matches.append(match.group(1))
                        matches_line_numbers.append(line_num)
                        print(f"DEBUG: Line {line_num} (in_except={in_except_block}) - Found validate: {match.group(1)}")
                    elif 'reporter.validate' in line:
                        print(f"DEBUG: Line {line_num} (in_except={in_except_block}) - Found reporter.validate but NO MATCH: {line.strip()}")
                else:
                    if 'reporter.validate' in line:
                        print(f"DEBUG: Line {line_num} (in_except={in_except_block}) - FILTERED (inside except): {line.strip()}")
            
            # Get reporter instance if available
            if 'reporter' in item.funcargs:
                reporter = item.funcargs['reporter']                
                
                # Find which validations were already executed
                # matches contains only try-block validations (except blocks filtered out)
                # executed_validations contains messages WITH IDs like "[100] message"
                all_executed = getattr(reporter, 'executed_validations', [])
                
                # Extract original messages without IDs from executed_validations
                # to compare with matches (which don't have IDs)
                def extract_message_without_id(msg):
                    # If message has format "[ID] message", extract just "message"
                    if msg.strip().startswith('[') and ']' in msg:
                        bracket_end = msg.index(']')
                        return msg[bracket_end + 1:].strip()
                    return msg
                
                executed_messages_no_ids = [extract_message_without_id(msg) for msg in all_executed]
                
                # Count how many unique validation calls were executed
                executed_count = 0
                for match_msg in matches:
                    if match_msg in executed_messages_no_ids:
                        executed_count += 1
                    else:
                        break  # Stop at first non-executed validation
                
                # Mark remaining validations as skipped
                remaining_validations = matches[executed_count:]
                
                # Get remaining test IDs from tc_iterator for skipped validations
                remaining_tc_ids = []
                if hasattr(reporter, 'tc_iterator'):
                    try:
                        # Extract remaining IDs from the iterator
                        for _ in range(len(remaining_validations)):
                            tc_id = next(reporter.tc_iterator, None)
                            if tc_id:
                                remaining_tc_ids.append(tc_id)
                            else:
                                remaining_tc_ids.append("UnTracked")
                    except:
                        pass
                
                # Pad with UnTracked if we don't have enough IDs
                while len(remaining_tc_ids) < len(remaining_validations):
                    remaining_tc_ids.append("UnTracked")

                # Store updated validation messages with assigned IDs
                updated_remaining_validations = []
                
                for idx, validation_msg in enumerate(remaining_validations):
                    # Get the test ID for this skipped validation
                    assigned_tc_id = remaining_tc_ids[idx] if idx < len(remaining_tc_ids) else "UnTracked"
                    
                    # Check if validation_msg already has a test ID in brackets
                    match = re.match(r'\[([^\]]+)\]', validation_msg)
                    if not match:
                        # No test ID found, use assigned ID from tc_tracer
                        validation_msg_with_id = f"[{assigned_tc_id}] {validation_msg}"
                    else:
                        # Test ID exists, check if it's invalid (N/A or empty)
                        test_id_value = match.group(1).strip()
                        if not test_id_value or test_id_value == "N/A":
                            # Invalid test ID found, replace with assigned ID
                            validation_msg_with_id = re.sub(r'\[([^\]]+)\]', f'[{assigned_tc_id}]', validation_msg, count=1)
                        else:
                            # Keep the original test ID as-is
                            validation_msg_with_id = validation_msg
                    
                    # Check if assigned_tc_id contains comma-separated IDs
                    if ',' in assigned_tc_id:
                        # Multiple IDs - create separate skipped step for each
                        test_ids = [tid.strip() for tid in assigned_tc_id.split(',')]
                        for tid in test_ids:
                            step_msg = f"[{tid}] {validation_msg}" if not match else re.sub(r'\[([^\]]+)\]', f'[{tid}]', validation_msg, count=1)
                            # Store each ID separately
                            updated_remaining_validations.append(step_msg)
                            
                            # Create separate Allure step for each ID
                            try:
                                with allure.step(f"⊘ {step_msg}"):
                                    allure.attach(
                                        "This validation was not executed because a previous validation failed.",
                                        name="Skip Reason",
                                        attachment_type=allure.attachment_type.TEXT
                                    )
                                    # Raise pytest.skip to mark step as skipped (yellow/gray in Allure)
                                    pytest.skip("Test failed before this step")
                            except:
                                # If skip raises exception, catch it to continue marking other steps
                                pass
                    else:
                        # Single ID - use as-is
                        # Store the updated message
                        updated_remaining_validations.append(validation_msg_with_id)
                        
                        # Use pytest.skip() to create actual SKIPPED status (yellow in Allure)
                        try:
                            with allure.step(f"⊘ {validation_msg_with_id}"):
                                allure.attach(
                                    "This validation was not executed because a previous validation failed.",
                                    name="Skip Reason",
                                    attachment_type=allure.attachment_type.TEXT
                                )
                                # Raise pytest.skip to mark step as skipped (yellow/gray in Allure)
                                pytest.skip("Test failed before this step")
                        except:
                            # If skip raises exception, catch it to continue marking other steps
                            pass
                
                # Save skipped validations to a JSON file in build-specific directory
                build_num = os.environ.get('BUILD_NUMBER', '')
                if build_num:
                    allure_base = os.path.join(".aura-results", build_num, "allure-results")
                else:
                    allure_base = os.path.join(".aura-results", "allure-results")
                skipped_data_file = os.path.join(allure_base, "skipped_validations.json")
                
                # Parse test IDs from UPDATED remaining validations and group by test ID
                skipped_by_test_id = {}
                for validation_msg in updated_remaining_validations:
                    # Extract test IDs from format [TC123] or [TC1,TC2,TC3]
                    match = re.match(r'\[([^\]]+)\]\s*(.*)', validation_msg)
                    if match:
                        test_ids_str = match.group(1)
                        step_description = match.group(2)
                        test_ids = [tid.strip() for tid in test_ids_str.split(',')]
                        
                        for test_id in test_ids:
                            # Replace invalid test IDs with "UnTracked"
                            if not test_id or test_id == "N/A" or test_id.strip() == "":
                                test_id = "UnTracked"
                            if test_id not in skipped_by_test_id:
                                skipped_by_test_id[test_id] = []
                            skipped_by_test_id[test_id].append(step_description)
                    else:
                        # No test ID found in brackets, use "UnTracked"
                        test_id = "UnTracked"
                        if test_id not in skipped_by_test_id:
                            skipped_by_test_id[test_id] = []
                        skipped_by_test_id[test_id].append(validation_msg)
                
                # Load existing skipped data if any
                existing_skipped = {}
                if os.path.exists(skipped_data_file):
                    try:
                        with open(skipped_data_file, 'r') as f:
                            existing_skipped = json.load(f)
                    except:
                        pass
                
                # Merge with existing data
                for test_id, steps in skipped_by_test_id.items():
                    if test_id not in existing_skipped:
                        existing_skipped[test_id] = []
                    existing_skipped[test_id].extend(steps)
                
                # Save merged data
                os.makedirs(os.path.dirname(skipped_data_file), exist_ok=True)
                with open(skipped_data_file, 'w') as f:
                    json.dump(existing_skipped, f, indent=2)

                framework_logger.info(f"DEBUG: Saved {len(skipped_by_test_id)} test IDs with skipped validations to {skipped_data_file}")

        except Exception as e:
            # If hook fails, don't break the test - just log it
            framework_logger.warning(f"Failed to mark remaining validations as skipped: {e}")