import re
import time
import base64
import test_flows_common.test_flows_common as common
from pages.oss_emulator_page import OssEmulatorPage
from core.settings import framework_logger, GlobalState
from asyncio import wait
from playwright.sync_api import expect

class OssEmulatorHelper:

    @staticmethod
    def _select_oobe_element(page, element_locator, option_text, element_name):
        def select_element():
            try:
                # Try to select by value first
                element_locator.select_option(option_text)
            except Exception as e_value:
                try:
                    # If it fails, try to select by label
                    element_locator.select_option(label=option_text)
                except Exception as e_label:
                    # Log the element HTML for debugging
                    try:
                        element_html = element_locator.inner_html()
                        common.framework_logger.error(f"{element_name} select failed. Element HTML: {element_html}")
                    except Exception:
                        common.framework_logger.error(f"Failed to get {element_name} select HTML")
                    raise Exception(f"{element_name} selection failed: value error: {str(e_value)}, label error: {str(e_label)}")
        common.retry_operation(select_element, f"Select {element_name} option", max_attempts=10, delay=1)

    @staticmethod
    def access_oss_emulator(page):
        page.goto(common._oss_url)
        page.wait_for_load_state("load", timeout=60000)

    @staticmethod
    def sign_in_oss_emulator(page, tenant_uid=None):
        oss_emulator_page = OssEmulatorPage(page)
        oss_emulator_page.dev_tab.click()
        if tenant_uid:
            oss_emulator_page.tenant_uid_input.fill(tenant_uid)
            oss_emulator_page.oss_hpid_login_v2.click()
            return
        oss_emulator_page.oss_hpid_login_v1.click()

    @staticmethod
    def click_3m_button(page):
        oss_emulator_page = OssEmulatorPage(page)
        time.sleep(5)
        oss_emulator_page.yeti_3m.click(timeout=60000)
    
    @staticmethod
    def fill_oss_emulator(page, printer):       
        oss_emulator_page = OssEmulatorPage(page)
        oss_emulator_page.serial_number.fill(printer.entity_id)
        oss_emulator_page.sku.fill(printer.model_number)
        oss_emulator_page.uuid.fill(printer.device_uuid)
        oss_emulator_page.cloud_id.fill(base64.b64decode(printer.postcard).decode('utf-8'))
        oss_emulator_page.fingerprint.first.fill(base64.b64decode(printer.fingerprint).decode('utf-8'))       
        OssEmulatorHelper._select_oobe_element(page, oss_emulator_page.language_config, "completed", "Language")
        OssEmulatorHelper._select_oobe_element(page, oss_emulator_page.country_config, "completed", "Country")
    
    @staticmethod
    def select_app_type(page, app_type: str = None):
        app_type = common._simulator_platform or "Gotham"     
        oss_emulator_page = OssEmulatorPage(page)
        oss_emulator_page.app_tab.click()
        # OssEmulatorHelper._select_oobe_element(page, oss_emulator_page.app_type, app_type, "App Type")
        oss_emulator_page.app_type.select_option(app_type)

    @staticmethod
    def start_oss_emulator(page):
        oss_emulator_page = OssEmulatorPage(page)
        oss_emulator_page.start_flow_button.click()

    @staticmethod
    def setup_oss_emulator(page, printer, tenant_uid=None):
        OssEmulatorHelper.access_oss_emulator(page)
        OssEmulatorHelper.sign_in_oss_emulator(page, tenant_uid)
        OssEmulatorHelper.click_3m_button(page)
        OssEmulatorHelper.fill_oss_emulator(page, printer)
        OssEmulatorHelper.select_app_type(page)
        OssEmulatorHelper.start_oss_emulator(page)

    @staticmethod
    def setup_poobe_flow(page):
        oss_emulator_page = OssEmulatorPage(page)
        oss_emulator_page.app_post_oobe_agreements_features.click()
        oss_emulator_page.subscription_checkbox.click()
        oss_emulator_page.oobe_checkbox.click()

    @staticmethod
    def setup_oss_emulator_poobe_flow(page, printer):
        OssEmulatorHelper.access_oss_emulator(page)
        OssEmulatorHelper.sign_in_oss_emulator(page)
        OssEmulatorHelper.click_3m_button(page)
        OssEmulatorHelper.fill_oss_emulator(page, printer)
        OssEmulatorHelper.select_app_type(page)
        OssEmulatorHelper.setup_poobe_flow(page)
        OssEmulatorHelper.start_oss_emulator(page)

    @staticmethod
    def accept_connected_printing_services(page):
        oss_emulator_page = OssEmulatorPage(page)
        page.wait_for_load_state("load", timeout=120000)
        oss_emulator_page.wait.accept_all_button(timeout=120000).click()

    @staticmethod
    def decline_hp_plus(page):
        oss_emulator_page = OssEmulatorPage(page)
        oss_emulator_page.do_not_activate_hp_plus.last.click(timeout=120000)
        oss_emulator_page.decline_hp_plus.click()

    @staticmethod
    def continue_dynamic_security_notice(page):
        oss_emulator_page = OssEmulatorPage(page)
        oss_emulator_page.ds_continue_button.click(timeout=200000)

    @staticmethod
    def verify_value_proposition_page(page, expected_free_months=2, callback=None):
        oss_emulator_page = OssEmulatorPage(page)
        oss_emulator_page.wait.value_prop_title(timeout=60000)
        title_text = oss_emulator_page.value_prop_title.inner_text()
        assert str(expected_free_months) in title_text, \
            f"Expected {expected_free_months} free months in title, got: '{title_text}'"
        expect(oss_emulator_page.instant_ink_reminder).to_be_visible()
        expect(oss_emulator_page.skip_trial_button).to_be_visible()
        expect(oss_emulator_page.learn_more_button).to_be_visible()
        expect(oss_emulator_page.next_button).to_be_visible()
        expect(oss_emulator_page.terms_and_conditions).to_be_visible()
        if callback:
            callback("value_proposition_page", page, screenshot_only=True)

    @staticmethod
    def continue_value_proposition(page):
        oss_emulator_page = OssEmulatorPage(page)
        oss_emulator_page.next_button.click(timeout=180000)

    @staticmethod
    def select_replace_printer_and_continue(page):
        oss_emulator_page = OssEmulatorPage(page)
        oss_emulator_page.replace_printer_radio_button.nth(1).click()
        oss_emulator_page.continue_button.click()

    @staticmethod
    def activate_hp_plus(page):
        oss_emulator_page = OssEmulatorPage(page)
        oss_emulator_page.Hp_Plus_Continue_button.click()
        oss_emulator_page.Activate_HP_Plus.click()

    @staticmethod
    def country_select(page):
        oss_emulator_page = OssEmulatorPage(page)
        select_country = page.locator(f"[id='{GlobalState.country_code}']" )
        try:
            select_country.scroll_into_view_if_needed()
            if select_country.is_visible(timeout=100000):
                framework_logger.info(f"Country is visible {GlobalState.country_code}")
                select_country.click()
                oss_emulator_page.continue_selection.click()
            time.sleep(10)
        except:
            pass

    @staticmethod
    def verify_reminder_checkbox_and_trial_text(page, expected_months):
        reminder_checkbox = page.locator('[data-testid="instant-ink-reminder"]')
        expect(reminder_checkbox).to_be_visible(timeout=500000)
        expect(reminder_checkbox).to_be_checked(timeout=2000)
        reminder_text_locator = page.locator('[class^="styles__CheckBoxText"]')
        expect(reminder_text_locator).to_have_text(re.compile(rf"Remind me 2 weeks before my {expected_months}-month trial of HP Instant Ink expires."))
        trial_info_locator = page.locator('[data-testid="general-monthly-fee-disclaimer"]')
        expect(trial_info_locator).to_be_visible()
        expect(trial_info_locator).to_have_text("After the trial, a monthly fee will be automatically charged unless canceled.")

    @staticmethod
    def access_learn_more(page):
        oss_emulator_page = OssEmulatorPage(page)
        oss_emulator_page.learn_more_button.click(timeout=120000)
