import allure
import pytest


class AllureReporter:

    def __init__(self, tc_tracer):
        allure.dynamic.title(f"OOBE Enrollment Test")
        allure.dynamic.description("Test OOBE enrollment flow")
        self.tc_iterator = iter(tc_tracer)
        
        # Track executed validations for pytest hook
        self.executed_validations = []


    def validate(self, status, message):
        __tracebackhide__ = True  # Hide this function from pytest traceback
        
        # Check if message already has IDs in brackets [...]
        if message.strip().startswith('[') and ']' in message:
            # Extract IDs from brackets
            bracket_end = message.index(']')
            ids_str = message[1:bracket_end]  # Extract content between [ and ]
            actual_message = message[bracket_end + 1:].strip()  # Extract message after ]

            # Check if there are multiple IDs separated by comma
            if ',' in ids_str:
                # Multiple IDs - create separate step for each
                test_ids = [tid.strip() for tid in ids_str.split(',')]
                failed_messages = []
                for tid in test_ids:
                    step_message = f"[{tid}] {actual_message}"
                    # Track each ID separately
                    self.executed_validations.append(step_message)
                    try:
                        with allure.step(step_message):
                            if not status:
                                failed_messages.append(step_message)
                                # Use pytest.fail to show caller's location
                                pytest.fail(f"Validation failed: {step_message}", pytrace=True)
                    except AssertionError:
                        # Catch the exception to continue processing remaining IDs
                        # The step is already marked as failed in Allure
                        pass
                
                # After processing all IDs, raise error if any failed
                if failed_messages:
                    pytest.fail(f"Validation failed for: {', '.join(failed_messages)}", pytrace=True)
            else:
                # Single ID - use as-is
                step_message = message
                # Track this validation call
                self.executed_validations.append(message)
                with allure.step(step_message):
                    if not status:
                        pytest.fail(f"Validation failed: {step_message}", pytrace=True)
        else:
            # Add the TC ID from iterator to the message
            tc_id = next(self.tc_iterator, "UnTracked")
            
            # Check if tc_id contains multiple comma-separated IDs
            if ',' in tc_id:
                # Multiple IDs - create separate step for each
                test_ids = [tid.strip() for tid in tc_id.split(',')]
                failed_messages = []
                for tid in test_ids:
                    step_message = f"[{tid}] {message}"
                    # Track each ID separately
                    self.executed_validations.append(step_message)
                    try:
                        with allure.step(step_message):
                            if not status:
                                failed_messages.append(step_message)
                                # Use pytest.fail to show caller's location
                                pytest.fail(f"Validation failed: {step_message}", pytrace=True)
                    except AssertionError:
                        # Catch the exception to continue processing remaining IDs
                        # The step is already marked as failed in Allure
                        pass
                
                # After processing all IDs, raise error if any failed
                if failed_messages:
                    pytest.fail(f"Validation failed for: {', '.join(failed_messages)}", pytrace=True)
            else:
                # Single ID
                step_message = f"[{tc_id}] {message}"
                # Track this validation call
                self.executed_validations.append(message)
                with allure.step(step_message):
                    if not status:
                        pytest.fail(f"Validation failed: {step_message}", pytrace=True)


