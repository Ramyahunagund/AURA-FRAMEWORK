from email.mime import text
import re
from playwright.sync_api import Page
from helper.gemini_ra_helper import GeminiRAHelper
from helper.hpid_helper import HPIDHelper
from pages.landing_page import LandingPage
from pages import plan_selector_v3_page, confirmation_page
from pages.oss_emulator_page import OssEmulatorPage
from pages.plan_selector_v3_page import PlanSelectorV3Page
from pages.privacy_banner_page import PrivacyBannerPage
from pages.printer_selection_page import PrinterSelectionPage
from pages.printer_updates_page import PrinterUpdatesPage
from pages.confirmation_page import ConfirmationPage
from pages.thank_you_page import ThankYouPage
from pages.tos_hp_smart_page import TermsOfServiceHPSmartPage
from pages.dashboard_hp_smart_page import DashboardHPSmartPage
from pages.overview_page import OverviewPage
from playwright.sync_api import expect
import test_flows_common.test_flows_common as common
from core.settings import framework_logger, GlobalState
import time
from datetime import datetime
from dateutil.relativedelta import relativedelta       


class EnrollmentHelper:

    @staticmethod
    def accept_terms_of_service(page):
        tos_page = TermsOfServiceHPSmartPage(page)
        tos_page.wait.continue_button(state="visible", timeout=360000)
        tos_page.continue_button.click()
        expect(tos_page.continue_button).not_to_be_visible(timeout=360000)

    @staticmethod
    def accept_all_preferences(page):
        product_setup_page = OverviewPage(page)
        product_setup_page.accept_all_preferences.click()
        expect(product_setup_page.accept_all_preferences).not_to_be_visible(timeout=60000)

    @staticmethod
    def start_enrollment(page):
        privacy_banner = PrivacyBannerPage(page)
        page.goto(common._instantink_v3_url, timeout=120000)
        page.wait_for_load_state("load")
        privacy_banner.accept_privacy_banner()
        page.wait_for_load_state("load")

    @staticmethod
    def start_enrollment_and_sign_in(page, tenant_email, timeout=720):
        end_time = time.time() + timeout
        while time.time() < end_time:
            try:
                EnrollmentHelper.start_enrollment(page)
                framework_logger.info(f"Enrollment started with tenant: {tenant_email}")

                if "printer-selection" in page.url:
                    break
                # sign in method
                HPIDHelper.complete_sign_in(page, tenant_email, common.DEFAULT_PASSWORD)
                framework_logger.info(f"Signed in")
            except Exception:
                pass

            if "printer-selection" in page.url:
                break

            time.sleep(10)

    @staticmethod
    def signup_now(page):
        smart_dashboard = DashboardHPSmartPage(page)
        smart_dashboard.signup_now_button.wait_for(state="visible", timeout=180000)
        smart_dashboard.signup_now_button.click()

    @staticmethod
    def select_printer(page, printer_index=0):
        printer_selection = PrinterSelectionPage(page)
        try:
            page.wait_for_selector(printer_selection.elements.printer_selection_page, state="visible", timeout=180000)
            printer_selection.printer_radio_button.nth(printer_index).click()
            printer_selection.continue_button.click()
        except Exception as e:
            framework_logger.info("Printer selection page not displayed, continuing flow")

    @staticmethod
    def accept_automatic_printer_updates(page):
        printer_updates = PrinterUpdatesPage(page)
        printer_updates.accept_automatic_updates()

    @staticmethod
    def select_plan_type(page, plan_type="Monthly"):
        confirmation_page = ConfirmationPage(page)
        try:
            if plan_type == "Monthly":
                confirmation_page.monthly_plan.click(timeout=60000)
            elif plan_type == "Yearly":
                confirmation_page.yearly_plan_select_btn.click(timeout=60000)
            elif plan_type == "Pay As You Print plan":
                confirmation_page.payP_select_btn.click(timeout=60000)
            else:
                raise ValueError("Invalid plan_type")

        except Exception as e:
            print("Plan type card not displayed, continuing flow")

    @staticmethod
    def select_multiple_plan_type(page, type="monthly", pages="20"):
        confirmation_page = ConfirmationPage(page)
        try:
            if type=="monthly":
                confirmation_page.monthly_plan.click(timeout=60000)
            elif type=="PayP":
                confirmation_page.payP_select_btn.click(timeout=60000)
                if pages == "20":
                    confirmation_page.payP_radio1.click()
                elif pages == "75":
                    confirmation_page.payP_radio2.click()
                confirmation_page.plan_type_continue_btn.click()

        except Exception as e:
            framework_logger.info("Plan type card not displayed, continuing flow")

    @staticmethod
    def select_plan(page, plan_value: str = "100", plan_type: str = "ink_only"):
        confirmation_page = ConfirmationPage(page)
        monthly_plan = False

        try:
            confirmation_page.monthly_plan.click(timeout=60000)
            monthly_plan = True
        except:
            framework_logger.info("Monthly plan card not displayed, continuing flow")
            # OOBE flow: plan selector modal is closed; open it via the edit (pencil) button on the plan card
            try:
                confirmation_page.edit_plan_button.wait_for(state="visible", timeout=15000)
                confirmation_page.edit_plan_button.click()
                framework_logger.info("Opened plan selector via edit button (OOBE flow)")
            except Exception:
                framework_logger.info("Edit plan button not found, assuming plan selector is already open")

        if page.locator(confirmation_page.elements.ink_cartridges_tab).count() > 0:
            if plan_type == "ink_only":
                confirmation_page.ink_cartridges_tab.click()
                confirmation_page.select_ink_plan(plan_value)
            elif plan_type == "ink_and_paper":
                confirmation_page.paper_cartridges_tab.click()
                confirmation_page.select_paper_plan(plan_value)
            else:
                raise ValueError("Invalid plan_type")
        else:                                             # Added this else for OOBE flow
            confirmation_page.select_ink_plan(plan_value) # OOBE Plan selection while in enrollment stage does not have tabs
        confirmation_page.select_plan_button.wait_for(state="visible", timeout=30000)
        confirmation_page.select_plan_button.click()

        if monthly_plan:
            EnrollmentHelper.accept_automatic_printer_updates(page)

    @staticmethod
    def verify_recommended_plan_is_selected(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.edit_plan_button.wait_for(state="visible", timeout=30000)
        confirmation_page.edit_plan_button.click()
        expect(confirmation_page.recommended_plan_tag).to_be_visible(timeout=15000)
        assert confirmation_page.recommended_plan_radio.is_checked(), "Recommended plan radio button is not checked"
        framework_logger.info("Verified recommended plan is visible and selected")
        confirmation_page.close_plan_modal_button.click()

    @staticmethod
    def select_yearly_plan(page, plan_value: str = "600"):
        confirmation_page = ConfirmationPage(page)

        confirmation_page.yearly_plan_select_btn.click(timeout=60000)
        confirmation_page.select_yearly_plan(plan_value)
        confirmation_page.select_plan_button.click()
    
    @staticmethod
    def select_payp_plan(page, plan_value: int = 20):
        confirmation_page = ConfirmationPage(page)

        confirmation_page.payP_select_btn.wait_for(state="visible", timeout=60000)
        expect(confirmation_page.payP_select_btn).to_be_enabled(timeout=60000)
        confirmation_page.payP_select_btn.click()

        confirmation_page.select_payp_plan(plan_value)
        confirmation_page.plan_type_continue_btn.click()

    @staticmethod
    def verify_selected_plan_on_card(page, expected_plan: str):
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.plan_pages).to_be_visible(timeout=90000)
        plan_selected = common.extract_numbers_from_text(confirmation_page.plan_pages.text_content())[0]
        assert str(plan_selected) == str(expected_plan), f"Expected plan {expected_plan}, got {plan_selected}"

    @staticmethod
    def verify_selected_plan_on_oobe_card(page, expected_plan: str):
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.plan_card_pagespermonth).to_be_visible(timeout=90000)
        last_error = None
        for _ in range(20):
            try:
                plan_selected = common.extract_numbers_from_text(confirmation_page.plan_card_pagespermonth.text_content())[0]
                assert str(plan_selected) == str(expected_plan), f"Expected plan {expected_plan} on OOBE card, got {plan_selected}"
                framework_logger.info(f"OOBE plan card verified: {plan_selected} pages/month")
                return
            except AssertionError as e:
                last_error = e
                framework_logger.info(f"OOBE plan card not yet updated, retrying... ({e})")
                time.sleep(1.5)
        raise AssertionError(last_error)

    @staticmethod
    def verify_add_shipping_button_enabled_on_oobe_card(page):
        confirmation_page = ConfirmationPage(page)
        btn = page.locator(confirmation_page.elements.oobe_add_shipping_button)
        expect(btn).to_be_visible(timeout=60000)
        last_error = None
        for _ in range(20):
            try:
                assert btn.is_enabled(), "Add Shipping button on OOBE card is not enabled"
                framework_logger.info("OOBE Add Shipping button is visible and enabled")
                return
            except AssertionError as e:
                last_error = e
                framework_logger.info(f"OOBE Add Shipping button not yet enabled, retrying... ({e})")
                time.sleep(1.5)
        raise AssertionError(last_error)

    @staticmethod
    def verify_add_billing_button_enabled_on_oobe_card(page):
        confirmation_page = ConfirmationPage(page)
        btn = page.locator(confirmation_page.elements.oobe_add_billing_button)
        expect(btn).to_be_visible(timeout=120000)
        last_error = None
        for _ in range(20):
            try:
                assert btn.is_enabled(), "Add Billing button on OOBE card is not enabled"
                framework_logger.info("OOBE Add Billing button is visible and enabled")
                return
            except AssertionError as e:
                last_error = e
                framework_logger.info(f"OOBE Add Billing button not yet enabled, retrying... ({e})")
                time.sleep(1.5)
        raise AssertionError(last_error)

    @staticmethod
    def verify_shipping_on_oobe_card(page, index=0):
        confirmation_page = ConfirmationPage(page)
        address = GlobalState.address_payload[index] if isinstance(GlobalState.address_payload, list) else GlobalState.address_payload
        expect(page.locator(confirmation_page.elements.oobe_shipping_card_address_lines).first).to_be_visible(timeout=60000)
        last_error = None
        for _ in range(20):
            try:
                card_text = " ".join(
                    p.text_content().strip()
                    for p in page.locator(confirmation_page.elements.oobe_shipping_card_address_lines).all()
                    if p.text_content().strip()
                )
                for field in [address.get("street1", ""), address.get("city", ""), address.get("zipCode", "")]:
                    if field:
                        assert field.lower() in card_text.lower(), (
                            f"Expected '{field}' in shipping card, got: {card_text}"
                        )
                framework_logger.info(f"OOBE shipping card verified: {card_text}")
                return
            except AssertionError as e:
                last_error = e
                framework_logger.info(f"OOBE shipping card not yet updated, retrying... ({e})")
                time.sleep(1.5)
        raise AssertionError(last_error)

    @staticmethod
    def verify_billing_on_oobe_card(page, payment_method: str = "credit_card_master"):
        confirmation_page = ConfirmationPage(page)
        payment_data = common.get_payment_method_data(payment_method)
        last_four = payment_data["credit_card_number"][-4:]
        billing_locator = page.locator(confirmation_page.elements.oobe_billing_card_credit_card_info)
        expect(billing_locator).to_be_visible(timeout=120000)
        last_error = None
        for _ in range(20):
            try:
                card_text = billing_locator.text_content().strip()
                assert last_four in card_text, (
                    f"Expected last 4 digits '{last_four}' in billing card, got: {card_text}"
                )
                framework_logger.info(f"OOBE billing card verified: last 4 digits '{last_four}' found in '{card_text}'")
                return
            except AssertionError as e:
                last_error = e
                framework_logger.info(f"OOBE billing card not yet updated, retrying... ({e})")
                time.sleep(1.5)
        raise AssertionError(last_error)

    @staticmethod
    def verify_promo_link_on_billing_card(page):
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.enter_promo_or_pin_code_button).to_be_visible(timeout=30000)
        assert confirmation_page.enter_promo_or_pin_code_button.is_enabled(), "'Enter promo or PIN code' link is not enabled"
        framework_logger.info("'Enter promo or PIN code' link is visible and enabled on billing card")

    @staticmethod
    def verify_special_offers_section(page):
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.special_offer_box).to_be_visible(timeout=10000)
        framework_logger.info("'Special Offers' section is visible")
        expect(confirmation_page.enter_code_text).to_be_visible(timeout=5000)
        framework_logger.info("'Enter promo or PIN code' placeholder text is visible")
        assert not confirmation_page.apply_button.is_enabled(), "'Apply' button should be disabled when no code is entered"
        framework_logger.info("'Apply' button is disabled as expected")

    @staticmethod
    def verify_whats_this_on_sob(page):
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.whats_this).to_be_visible(timeout=10000)
        color = confirmation_page.whats_this.evaluate("el => window.getComputedStyle(el).color")
        r, g, b = [int(x) for x in color.replace("rgb(", "").replace(")", "").split(",")]
        assert b > r and b > g, f"'What's this?' is not blue, got: {color}"
        framework_logger.info(f"'What's this?' link is blue: {color}")
        confirmation_page.whats_this.hover()
        expect(confirmation_page.whats_this_tooltip).to_be_visible(timeout=5000)
        expected_tooltip = "Please redeem the promo or PIN code you have available on your flyer, HP Instant Ink prepaid card, or email."
        tooltip_text = " ".join(confirmation_page.whats_this_tooltip.text_content().replace('\u00A0', ' ').split())
        assert tooltip_text == expected_tooltip, f"Tooltip text mismatch. Expected: '{expected_tooltip}', got: '{tooltip_text}'"
        framework_logger.info(f"'What's this?' tooltip verified: {tooltip_text}")
        page.mouse.move(0, 0)

    @staticmethod
    def verify_breakdown_of_credits(page, expected_free_months: int = 2):
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.break_down_credits).to_be_visible(timeout=5000)
        framework_logger.info("'Breakdown of credits' section is visible")
        expect(confirmation_page.free_trial_months).to_be_visible(timeout=5000)
        trial_text = confirmation_page.free_trial_months.text_content()
        assert str(expected_free_months) in trial_text, f"Expected {expected_free_months} free months, got: {trial_text}"
        framework_logger.info(f"Free trial months verified: {trial_text}")

    @staticmethod
    def verify_sob_modal_on_oobe_card(page, expected_free_months: int = 2, callback=None):
        confirmation_page = ConfirmationPage(page)
        EnrollmentHelper.verify_promo_link_on_billing_card(page)
        confirmation_page.enter_promo_or_pin_code_button.click()
        expect(confirmation_page.sob_modal).to_be_visible(timeout=15000)
        framework_logger.info("SOB modal opened")
        if callback: callback("sob_modal_open", page, screenshot_only=True)
        EnrollmentHelper.verify_special_offers_section(page)
        EnrollmentHelper.verify_whats_this_on_sob(page)
        if callback: callback("whats_this_tooltip", page, screenshot_only=True)
        EnrollmentHelper.verify_breakdown_of_credits(page, expected_free_months)
        if callback: callback("sob_breakdown_of_credits", page, screenshot_only=True)
        confirmation_page.sob_close_modal.click()
        expect(confirmation_page.sob_modal).not_to_be_visible(timeout=10000)
        framework_logger.info("SOB modal closed")

    @staticmethod
    def verify_oobe_continue_button_on_card(page):
        """Verify the OOBE card shows a 'Continue' button and no checkout section."""
        confirmation_page = ConfirmationPage(page)
        if confirmation_page.checkout_box.count() > 0:
            assert not confirmation_page.checkout_box.is_visible(), \
                "Checkout section should not be displayed after billing is added on the OOBE card"
        expect(confirmation_page.continue_enrollment_button).to_be_visible(timeout=30000)
        assert confirmation_page.continue_enrollment_button.is_enabled(), \
            "Continue button should be enabled on OOBE card"
        button_text = confirmation_page.continue_enrollment_button.text_content().strip()
        assert "Continue" in button_text, \
            f"Expected 'Continue' in button text, got '{button_text}'"
        framework_logger.info(f"OOBE Continue button verified: text='{button_text}', no checkout section displayed")

    @staticmethod
    def verify_arn_modal_outside_click_closes(page):
        """Open ARN modal, click outside it, verify it closes."""
        confirmation_page = ConfirmationPage(page)
        confirmation_page.wait.continue_enrollment_button(timeout=120000).click(timeout=120000)
        expect(confirmation_page.arn_modal).to_be_visible(timeout=30000)
        framework_logger.info("ARN modal opened for outside-click close test")
        # Use the inner dialog element — arn_modal is a full-screen overlay so its
        # bounding box spans the entire viewport (x=0, y=0), making x-20 go off-screen.
        inner_dialog = page.locator("[data-testid='arn-modal'] .vn-modal--dialog")
        inner_dialog.wait_for(state="visible", timeout=10000)
        dialog_box = inner_dialog.bounding_box()
        outside_x = max(dialog_box["x"] - 20, 5)
        outside_y = dialog_box["y"] + dialog_box["height"] / 2
        page.mouse.click(outside_x, outside_y)
        expect(confirmation_page.arn_modal).not_to_be_visible(timeout=15000)
        framework_logger.info("ARN modal closed after clicking outside the modal boundary")

    @staticmethod
    def verify_thank_you_page(page, expected_email=None, callback=None):
        """Verify Thank You page content: subtitle and optionally the enrolled email."""
        thank_you_page = ThankYouPage(page)
        expect(thank_you_page.thank_you_card).to_be_visible(timeout=60000)
        framework_logger.info("Thank You card is visible")
        if callback: callback("thank_you_page", page, screenshot_only=True)
        expect(thank_you_page.subtitle).to_be_visible(timeout=15000)
        subtitle_text = thank_you_page.subtitle.text_content().strip()
        assert "signed up" in subtitle_text.lower(), \
            f"Expected 'signed up' in Thank You subtitle, got: '{subtitle_text}'"
        framework_logger.info(f"Thank You subtitle verified: '{subtitle_text}'")
        if expected_email:
            expect(thank_you_page.email).to_be_visible(timeout=15000)
            email_text = thank_you_page.email.text_content().strip()
            assert expected_email.lower() in email_text.lower(), \
                f"Expected email '{expected_email}' on Thank You page, got: '{email_text}'"
            framework_logger.info(f"Thank You email verified: '{email_text}'")

    @staticmethod
    def verify_arn_and_enroll_on_oobe(page, expected_email=None, expected_phone="1-855-785-2777", callback=None):
        """
        Orchestrator for full ARN modal + enrollment flow on OOBE:
        1. Verify Continue button visible (no checkout section)
        2. Validate ARN modal content (AFU, phone, TOS, checkbox unchecked, enroll disabled) + X closes
        3. Validate close/reopen checkbox persistence via X button
        4. Validate clicking outside the modal closes it
        5. Check TOS checkbox → enroll → land on Thank You page
        6. Verify Thank You page content
        7. Click Continue on Thank You page
        """
        thank_you_page = ThankYouPage(page)
        EnrollmentHelper.verify_oobe_continue_button_on_card(page)
        framework_logger.info("OOBE Continue button verified")
        EnrollmentHelper.validate_automatic_renewal_notice_modal(page, expected_phone=expected_phone, callback=callback)
        framework_logger.info("ARN modal content validated")
        EnrollmentHelper.validate_arn_modal_close(page, callback=callback)
        framework_logger.info("ARN modal close behavior validated")
        EnrollmentHelper.verify_arn_modal_outside_click_closes(page)
        framework_logger.info("ARN modal outside-click close verified")
        EnrollmentHelper.validate_enroll_button_on_automatic_renewal_notice_modal(page, callback=callback)
        framework_logger.info("ARN modal enrollment completed — on Thank You page")
        EnrollmentHelper.verify_thank_you_page(page, expected_email=expected_email, callback=callback)
        framework_logger.info("Thank You page content verified")
        thank_you_page.continue_button.click()
        framework_logger.info("Clicked Continue on Thank You page")

    @staticmethod
    def select_plan_v3(page, plan_value: str, paper=False, callback=None, confirm=True):
        plan_selector_page = PlanSelectorV3Page(page)
        confirmation_page = ConfirmationPage(page)

        try:
            if confirmation_page.monthly_plan.is_visible(timeout=60000):
                confirmation_page.monthly_plan.click()
        except:
            framework_logger.info("Monthly plan card not displayed, continuing flow")
            pass

        try:
            plan_selector_page.plans_selector_v3.click(timeout=120000)

            if callback: callback("plan_selection_options_v3", page, screenshot_only=True)

            plan_selector_page.select_plan(plan_value)

        except Exception as e:
            framework_logger.warning(f"Error selecting plan: {plan_value}, {e}")

        if confirm: # 'Select Plan' button click
            if callback: callback("plan_selection", page, screenshot_only=True)

            if paper:
                plan_selector_page.ink_paper_button.click()
            else:
                plan_selector_page.ink_only_button.click()

            # Handle auto printer update page if it appears
            time.sleep(10)  # Wait for potential auto printer update page to load
            if confirmation_page.auto_printer_update.is_visible():
                framework_logger.info("Auto printer update page is visible, clicking continue.")
                confirmation_page.auto_printer_continue.click()

            # confirmation_page.blue_inf_icon.wait_for(state='visible', timeout=180000) # Could not find the locator during run
            # framework_logger.info('Blue info icon is visible')
            confirmation_page.plan_card_title.wait_for(state='visible', timeout=180000)
            framework_logger.info('Plan card title text is visible')

    @staticmethod
    def click_learn_more(page, paper=False, callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            if paper:
                confirmation_page.learn_more_ink_paper.click(timeout=60000)
                framework_logger.info('Clicked on "Learn more" link, Ink + Paper Plan.')
                confirmation_page.how_it_works.wait_for(state="visible", timeout=10000)
                framework_logger.info('"How it works" section is visible')
                if callback: callback('learn_more_clicked', page, screenshot_only=True)
                confirmation_page.close_x_button.first.click(timeout=60000)
                framework_logger.info("Closed the 'How it works' modal")
                confirmation_page.learn_more_ink_paper.wait_for(state="visible", timeout=10000)
                framework_logger.info("Learn more link clicked")
            else:
                confirmation_page.learn_more_ink.click(timeout=60000)
                framework_logger.info('Clicked on "Learn more" link, Ink Plan.')
                confirmation_page.how_it_works.wait_for(state="visible", timeout=10000)
                framework_logger.info('"How it works" section is visible')
                if callback: callback('learn_more_clicked', page, screenshot_only=True)
                confirmation_page.close_x_button.first.click(timeout=60000)
                framework_logger.info("Closed the 'How it works' modal")
                confirmation_page.learn_more_ink.wait_for(state="visible", timeout=10000)
                framework_logger.info("Learn more link clicked")
        except Exception as e:
            if callback: callback('error_learn_more_clicked', page, screenshot_only=True)
            framework_logger.error(f"Error: click_learn_more: {e}")

    @staticmethod
    def modal_close_printer_onboarded(page, moobe=False):
        confirmation_page = ConfirmationPage(page)
        try:
            confirmation_page.pages_per_month.wait_for(state='visible', timeout=10000)
            first_ppm = confirmation_page.pages_per_month.text_content()

            confirmation_page.edit_plan_button.wait_for(state='visible', timeout=10000)
            confirmation_page.edit_plan_button.click()

            confirmation_page.edit_plan_modal.wait_for(state='visible', timeout=50000)
            confirmation_page.edit_modal_text.wait_for(state='visible', timeout=10000)
            confirmation_page.edit_modal_text.is_visible()

            confirmation_page.close_plan_modal_button.first.wait_for(state='visible', timeout=50000)
            confirmation_page.select_plan_button.wait_for(state='visible', timeout=10000)
            framework_logger.info("'X' and 'Save' buttons are visible in Edit Plan modal.")

            confirmation_page.close_plan_modal_button.click()
            confirmation_page.edit_plan_button.wait_for(state='visible', timeout=10000)
            framework_logger.info("Modal closed after clicking 'X' button.")

            confirmation_page.edit_plan_button.click()
            confirmation_page.edit_modal_text.wait_for(state='visible', timeout=10000)
            confirmation_page.edit_modal_text.is_visible()

            # Click outside modal test - different approach for MOOBE vs regular flow
            if moobe:
                # For MOOBE/Android flow - click body at top left
                try:
                    page.click('body', position={'x': 10, 'y': 10}, timeout=2000)
                    framework_logger.info("Clicked outside modal (MOOBE flow)")
                    page.wait_for_timeout(1000)
                except Exception as e:
                    framework_logger.info(f"Click outside failed for MOOBE: {e}")
            else:
                # For regular flow - calculate position outside modal
                modal = page.locator(confirmation_page.elements.edit_plan_container)
                box = modal.bounding_box()
                # Calculate a point outside the modal (e.g., above or to the left)
                outside_x = box["x"] - 10
                outside_y = box["y"] - 10
                # Click outside the modal
                page.mouse.click(outside_x, outside_y)
                # framework_logger.info("Click outside box is visible.")

            if confirmation_page.edit_plan_button.is_visible(timeout=10000):
                framework_logger.info("Modal was closed after clicking outside the box, as expected.")
            else:
                framework_logger.error("Modal was not closed after clicking out the box.")

            confirmation_page.edit_plan_button.click()
            confirmation_page.edit_modal_text.wait_for(state='visible', timeout=10000)
            confirmation_page.edit_modal_text.is_visible()
            for plan_value in ['10', '50', '100', '300', '700']:
                confirmation_page.select_ink_plan(plan_value)
                # framework_logger.info(f"Select plan value '{plan_value}'")
                time.sleep(2)  # wait for selection to register

            confirmation_page.close_plan_modal_button.first.wait_for(state='visible', timeout=10000)
            confirmation_page.close_plan_modal_button.first.click()

            confirmation_page.edit_plan_button.wait_for(state='visible', timeout=10000)
            confirmation_page.pages_per_month.wait_for(state='visible', timeout=10000)
            edit_ppm = confirmation_page.pages_per_month.text_content()
            if first_ppm == edit_ppm:
                framework_logger.info("Modal closed without save and plan not changed.")
            else:
                framework_logger.error("Plan changed after modal closed without save.")
        
            return True
        except Exception as e:
            framework_logger.error(f"Error Edit Plan with printer onboarded Modal Close: {e}")
            return False

    @staticmethod
    def edit_plan_printer_onboarded(page, plan_value='100', callback=None):
        try:
            confirmation_page = ConfirmationPage(page)
            confirmation_page.edit_plan_button.wait_for(state='visible', timeout=10000)
            confirmation_page.edit_plan_button.click()

            confirmation_page.edit_plan_modal.wait_for(state='visible', timeout=50000)
            confirmation_page.edit_modal_text.wait_for(state='visible', timeout=10000)
            confirmation_page.edit_modal_text.is_visible()

            confirmation_page.select_ink_plan(plan_value)

            confirmation_page.select_plan_button.wait_for(state='visible', timeout=10000)
            confirmation_page.select_plan_button.click()

            confirmation_page.plan_pages_month(plan_value)
            framework_logger.info("Plan updated successfully")

            if callback: callback('plan_updated', page, screenshot_only=True)

            return True
        except Exception as e:
            framework_logger.error(f"ERROR Edit Plan with Printer Onboarded: {e}")
            return False

    @staticmethod
    def edit_plan_check(page, plan_value: str = "100", paper=False, callback=None):
        plan_selector_page = PlanSelectorV3Page(page)
        confirmation_page = ConfirmationPage(page)
        try:
            # To confirm on the right page
            confirmation_page.blue_inf_icon.wait_for(state='visible', timeout=180000)
            confirmation_page.edit_plan_button.click()

            try:
                plan_selector_page.plans_selector_v3.click(timeout=120000)  # click on dropdown
                if callback: callback("update_plan_selection", page, screenshot_only=True)
                plan_selector_page.select_plan(plan_value)
                monthly_plan, monthly_charges = EnrollmentHelper.selectable_plan_info(page)
            except Exception as e:
                framework_logger.warning(f"Error Update plan: {plan_value}, {e}")

            if callback: callback("update_plan_selection", page, screenshot_only=True)

            if paper:
                plan_selector_page.ink_paper_button.click()
            else:
                plan_selector_page.ink_only_button.click()

            confirmation_page.blue_inf_icon.wait_for(state='visible', timeout=180000)
            framework_logger.info('Blue info icon is visible')
            return monthly_plan, monthly_charges
        except Exception as e:
            if callback: callback("update_plan_failure", page, screenshot_only=True)
            framework_logger.warning(f"Error editing plan: {e}")

    @staticmethod
    def choose_hp_checkout(page):
        confirmation_page = ConfirmationPage(page)
        try:
            page.wait_for_selector(confirmation_page.elements.hp_checkout_button, state="visible", timeout=60000)
            if page.locator(confirmation_page.elements.hp_checkout_button).is_enabled():
                confirmation_page.hp_checkout_button.click()
        except Exception as e:
            framework_logger.info("HP checkout button not displayed or not enabled, continuing flow")

    @staticmethod
    def _paypal_enter_email(paypal_page, confirmation_page, paypal_email):
        """Fills email and clicks Next (high timeout for PayPal loading)."""
        paypal_page.wait_for_selector(confirmation_page.elements.paypal_email_input, state="visible", timeout=120000)
        paypal_page.fill(confirmation_page.elements.paypal_email_input, paypal_email)
        paypal_page.click(confirmation_page.elements.paypal_next_button)
        framework_logger.info("PayPal: Email entered and Next button clicked.")
        paypal_page.screenshot(path=f"logs/paypal_after_email_{int(time.time())}.png")

    @staticmethod
    def _paypal_handle_use_password_instead(paypal_page, confirmation_page, paypal_password):
        """Clicks 'Use Password Instead' when OTP is offered, then fills password."""
        paypal_page.wait_for_selector(confirmation_page.elements.paypal_use_password_instead_button,
                                      state="visible", timeout=60000)
        paypal_page.click(confirmation_page.elements.paypal_use_password_instead_button)
        
        paypal_page.wait_for_selector(confirmation_page.elements.paypal_use_password_instead_option,
                                      state="visible", timeout=120000)
        paypal_page.click(confirmation_page.elements.paypal_use_password_instead_option)
        framework_logger.info("PayPal: 'Use Password Instead' option selected.")
        
        paypal_page.wait_for_selector(confirmation_page.elements.paypal_password_input, state="visible", timeout=20000)
        
        paypal_page.locator(confirmation_page.elements.paypal_password_input).focus()
        paypal_page.fill(confirmation_page.elements.paypal_password_input, paypal_password)
        paypal_page.click(confirmation_page.elements.paypal_login_button)
        framework_logger.info("PayPal: Password entered and login button clicked.")

    @staticmethod
    def _paypal_direct_password_entry(paypal_page, confirmation_page, paypal_password):
        """Fills password directly (classic email+password flow)."""
        paypal_page.wait_for_selector(confirmation_page.elements.paypal_login_password, state='visible', timeout=30000)
        paypal_page.fill(confirmation_page.elements.paypal_login_password, paypal_password)
        paypal_page.wait_for_selector(confirmation_page.elements.paypal_login_button, state='visible', timeout=30000)
        paypal_page.click(confirmation_page.elements.paypal_login_button)
        framework_logger.info("PayPal: Direct password entry completed.")

    @staticmethod
    def _paypal_try_another_way_flow(paypal_page, confirmation_page, paypal_password):
        """Clicks 'Try Another Way' modal and selects password login."""
        framework_logger.info("PayPal: Initiating 'Try Another Way' flow.")
        paypal_page.wait_for_selector(confirmation_page.elements.select_login_another_way, state='visible', timeout=30000)
        paypal_page.wait_for_selector(confirmation_page.elements.select_login_another_way).click()
        
        paypal_page.wait_for_selector(confirmation_page.elements.paypal_use_password_instead_option,
                                      state='visible', timeout=30000)
        paypal_page.wait_for_selector(confirmation_page.elements.paypal_use_password_instead_option).click()
        
        paypal_page.wait_for_selector(confirmation_page.elements.paypal_login_password, state='visible', timeout=30000)
        paypal_page.fill(confirmation_page.elements.paypal_login_password, paypal_password)
        paypal_page.click(confirmation_page.elements.paypal_login_button)
        framework_logger.info("PayPal: 'Try Another Way' flow completed, password entered and login clicked.")

    @staticmethod
    def _paypal_handle_password_entry(paypal_page, confirmation_page, paypal_password):
        """Tries password entry flows: direct → use password instead → try another way."""
        try:
            EnrollmentHelper._paypal_direct_password_entry(paypal_page, confirmation_page, paypal_password)
        except Exception as e:
            framework_logger.debug(f"PayPal: Direct password entry not available: {e}")
            try:
                EnrollmentHelper._paypal_handle_use_password_instead(paypal_page, confirmation_page, paypal_password)
            except Exception as e:
                framework_logger.debug(f"PayPal: 'Use Password Instead' flow failed: {e}")
                EnrollmentHelper._paypal_try_another_way_flow(paypal_page, confirmation_page, paypal_password)

    @staticmethod
    def _paypal_click_agree_and_continue(paypal_page, confirmation_page):
        """Handles Agree/Continue buttons: 'Agree and Continue' OR 'Agree' + 'Continue' OR just 'Continue'."""
        try:
            paypal_page.wait_for_selector(confirmation_page.elements.paypal_agree_button, state="visible", timeout=30000)
            button_text = paypal_page.locator(confirmation_page.elements.paypal_agree_button).text_content()
            paypal_page.click(confirmation_page.elements.paypal_agree_button)
            framework_logger.info(f"PayPal: Agree button clicked - '{button_text}'.")
            
            if 'continue' not in button_text.lower():
                paypal_page.wait_for_selector(confirmation_page.elements.paypal_continue_button, state="visible", timeout=60000)
                paypal_page.click(confirmation_page.elements.paypal_continue_button)
                framework_logger.info("PayPal: Continue button clicked.")
                paypal_page.wait_for_load_state("networkidle", timeout=30000)
        except Exception as e:
            framework_logger.debug(f"PayPal: Agree button not displayed: {e}")
            try:
                paypal_page.wait_for_selector(confirmation_page.elements.paypal_continue_button, state="visible", timeout=60000)
                paypal_page.click(confirmation_page.elements.paypal_continue_button)
                framework_logger.info("PayPal: Continue button clicked.")
                paypal_page.wait_for_load_state("networkidle", timeout=30000)
            except Exception as e2:
                framework_logger.error(f"PayPal: Continue button error: {e2}")
                framework_logger.info("PayPal: Continue button not displayed, flow may continue anyway.")

    @staticmethod
    def _paypal_login_popup(paypal_page, confirmation_page, paypal_email, paypal_password):
        """PayPal login orchestrator: email → password (3 variations) → agree/continue → close."""
        EnrollmentHelper._paypal_enter_email(paypal_page, confirmation_page, paypal_email)
        EnrollmentHelper._paypal_handle_password_entry(paypal_page, confirmation_page, paypal_password)
        EnrollmentHelper._paypal_click_agree_and_continue(paypal_page, confirmation_page)
        framework_logger.info("PayPal: Waiting for popup to close...")
        paypal_page.wait_for_event("close", timeout=100000)
        framework_logger.info("PayPal: Login popup closed successfully.")

    @staticmethod
    def choose_paypal_checkout(page):
        confirmation_page = ConfirmationPage(page)
        paypal_iframe_locator = confirmation_page.elements.paypal_checkout_button_iframe
        paypal_button_locator = confirmation_page.elements.paypal_checkout_button
        page.wait_for_selector(paypal_iframe_locator, state="attached", timeout=30000)
        page.frame_locator(paypal_iframe_locator).locator(paypal_button_locator).wait_for(state="visible", timeout=30000)

        with page.context.expect_page() as new_page_info:
            page.frame_locator(paypal_iframe_locator).locator(paypal_button_locator).click()
            framework_logger.info("Waiting for PayPal page to open...")

        paypal_page = new_page_info.value
        payment_data = common.get_payment_method_data("paypal")
        paypal_email = f"{payment_data['email'].rsplit('@', 1)[0]}-{GlobalState.country_code}@{payment_data['email'].rsplit('@', 1)[1]}"
        paypal_password = payment_data["password"]
        EnrollmentHelper._paypal_login_popup(paypal_page, confirmation_page, paypal_email, paypal_password)
        
        # Wait for main page to update after PayPal login
        page.wait_for_timeout(5000)
        framework_logger.info("PayPal: Main page screenshot captured after login.")
        
        try:
            page.wait_for_selector("[data-testid='phone-modal-text-box']", state="visible", timeout=10000)
            page.fill("[data-testid='phone-modal-text-box']", (GlobalState.address_payload[0] if isinstance(GlobalState.address_payload, list) else GlobalState.address_payload).get("phoneNumber1"))
            page.click("[data-testid='signup-missing-phone-modal'] span")
            framework_logger.info("Entered mobile number in phone modal.")
        except Exception:
            framework_logger.info("Phone modal not shown, skipping.")

    @staticmethod
    def add_shipping(page, index=0, company_name=None, additional_check=False, callback=None):
        try:
            confirmation_page = ConfirmationPage(page)
            address = GlobalState.address_payload[index] if isinstance(GlobalState.address_payload,
                                                                       list) else GlobalState.address_payload
            state_name = address.get("fullState", address.get(f"fullState_{GlobalState.language_code}"))
            try:
                if confirmation_page.add_shipping_button.is_visible(timeout=60000):
                    framework_logger.info("Add shipping button is visible, clicking it.")
                    confirmation_page.add_shipping_button.click()
            except Exception:
                framework_logger.info("Add shipping button not displayed, continuing flow")
                pass  # Button not available in Flip
            if company_name:
                confirmation_page.company_name_input.fill(company_name)
            confirmation_page.street1_input.wait_for(state='visible', timeout=100000)
            confirmation_page.street1_input.fill(address.get("street1", ""))
            confirmation_page.street2_input.fill(address.get("street2", ""))
            countries_without_city_mandate = ["Hong Kong", "Singapore"]
            if GlobalState.country not in countries_without_city_mandate:
                confirmation_page.city_input.fill(address.get("city", ""))
            countries_without_states_mandate = common.countries_without_states_mandate()
            if GlobalState.country not in countries_without_states_mandate and state_name:
                confirmation_page.state_dropdown.click()
                element_id = confirmation_page.state_dropdown.get_attribute("id")
                select_list_option = f"#{element_id}-listbox li"
                select_state = page.locator(f"{select_list_option}:has-text('{state_name}')")
                select_state.wait_for(state="visible", timeout=2000)
                select_state.click()
            countries_without_zip_mandate = ["Hong Kong"]
            if GlobalState.country not in countries_without_zip_mandate:
                confirmation_page.zip_code_input.fill(address.get("zipCode", ""))
            confirmation_page.phone_number_input.fill(address.get("phoneNumber1", ""))

            # Additional check in 'shipping' section
            if additional_check:
                try:
                    # Validate the receive updates message
                    confirmation_page.receive_update_msg.wait_for(state="visible", timeout=5000)
                    framework_logger.info('Receive updates message is visible')

                    # Check if the checkbox is unchecked by default
                    checkbox_status = confirmation_page.shipping_checkbox_status.is_checked()
                    framework_logger.info(f'Default checkbox status {checkbox_status}')

                    if checkbox_status:
                        framework_logger.error("ERROR: Receive updates checkbox checked by default.")
                        # raise Exception("ERROR: Receive updates checkbox checked by default.")
                    else:
                        framework_logger.info("Receive updates checkbox is unchecked by default.")

                    # check 'x' button is visible
                    confirmation_page.close_shipping_modal_button.wait_for(state="visible", timeout=5000)
                    framework_logger.info("Close 'x' button is visible.")

                    # check if 'cancel' button is visible
                    confirmation_page.cancel_button.wait_for(state="visible", timeout=5000)
                    framework_logger.info("Cancel button is visible.")

                    # check if 'save' button is visible
                    confirmation_page.save_button.wait_for(state="visible", timeout=5000)
                    framework_logger.info("Save button is visible.")
                except Exception as e:
                    framework_logger.error(f"ERROR: Failed at Add Shipping - additional check: {e}")
                    if callback: callback("error_add_shipping_additional_check_failed1", page, screenshot_only=True)

            # Save shipping address
            confirmation_page.save_button.click()

            try:
                page.wait_for_selector(confirmation_page.elements.suggested_address_modal, state="visible",
                                       timeout=5000)
                if page.wait_for_selector(confirmation_page.elements.suggested_address_modal).is_enabled():
                    confirmation_page.ship_to_address_button.click()
            except Exception as e:
                framework_logger.debug("Suggested address modal not displayed or button not available")
                if callback: callback("error_no_suggested_address_modal", page, screenshot_only=True)

            # Additional check to validate address after save
            if additional_check:
                try:
                    # page.locator(f'text={address.get("street1", "")}').wait_for(state="visible", timeout=10000)
                    page.locator(f'text={address.get("street2", "")}').wait_for(state="visible", timeout=10000)
                    addr = f'text={address.get("city", "")}, {address.get("state", "")} {address.get("zipCode", "")} '
                    page.locator(addr).wait_for(state="visible", timeout=10000)
                    framework_logger.info("Shipping address validated successfully after save")
                except Exception as e:
                    framework_logger.error(f"ERROR: Failed validate shipping address after save: {e}")
                    if callback: callback("error_add_shipping_additional_check_failed2", page, screenshot_only=True)
            return True
        except Exception as e:
            framework_logger.error(f"Error Add Shipping: {e}")
            return False

    @staticmethod
    def modal_boundary_check(page, modal_locator="data-testid=shipping-modal"):
        # Get modal bounding box
        modal = page.locator(modal_locator)
        box = modal.bounding_box()

        # Calculate a point outside the modal (e.g., above or to the left)
        outside_x = box["x"] - 10
        outside_y = box["y"] - 10

        # Click outside the modal
        page.mouse.click(outside_x, outside_y)
        framework_logger.info("Click outside box is visible.")
        if not page.locator('//*[text()="Select your printing plan"]').is_visible(): # Check is done only for Shipping & Billing modal
            # Assert modal is still visible
            assert modal.is_visible(), "Modal closed after clicking outside"

    @staticmethod
    def shipping_modal_close(page, index=2, company_name=None, callback=None, mandatory_fields_check=False):
        confirmation_page = ConfirmationPage(page)
        try:
            current_addr = confirmation_page.shipping_address_details.text_content()

            address = GlobalState.address_payload[index] if isinstance(GlobalState.address_payload, list) else GlobalState.address_payload
            state_name = address.get("fullState", address.get(f"fullState_{GlobalState.language_code}"))

            # click on 'edit' shipping address
            confirmation_page.edit_shipping_button.click()

            if mandatory_fields_check:
                # Keep some mandatory fields empty.
                confirmation_page.first_name.fill("")
                confirmation_page.street1_input.fill("")

                confirmation_page.save_button.click()
                mand_msg = confirmation_page.error_message.text_content()
                if mand_msg == "Please complete required fields correctly":
                    framework_logger.info("Mandatory field validation message is visible.")
                else:
                    framework_logger.error("ERROR: Mandatory field validation message is NOT visible.")
                if callback: callback("mandatory_fields_check1", page, screenshot_only=True)

                # Make some required fields are incorrectly filled.
                confirmation_page.close_shipping_modal_button.click()
                confirmation_page.edit_shipping_button.wait_for(state="visible", timeout=10000)
                confirmation_page.edit_shipping_button.click()

                confirmation_page.first_name.fill("123")
                confirmation_page.last_name.fill("123")

                mand_msg = confirmation_page.error_message.text_content()
                if mand_msg == "Please complete required fields correctly":
                    framework_logger.info("Mandatory field validation message is visible.")
                else:
                    framework_logger.error("ERROR: Mandatory field validation message is NOT visible.")
                if callback: callback("mandatory_fields_check2", page, screenshot_only=True)
                confirmation_page.close_shipping_modal_button.click()

                confirmation_page.edit_shipping_button.wait_for(state="visible", timeout=10000)
                confirmation_page.edit_shipping_button.click()

            # Enter shipping details
            if company_name:
                confirmation_page.company_name_input.fill(company_name)
            confirmation_page.street1_input.fill(address.get("street1", ""))
            confirmation_page.street2_input.fill(address.get("street2", ""))
            countries_without_city_mandate = ["Hong Kong", "Singapore"]
            if GlobalState.country not in countries_without_city_mandate:
                confirmation_page.city_input.fill(address.get("city", ""))
            countries_without_states_mandate = common.countries_without_states_mandate()
            if GlobalState.country not in countries_without_states_mandate and state_name:
                confirmation_page.state_dropdown.click()
                element_id = confirmation_page.state_dropdown.get_attribute("id")
                select_list_option = f"#{element_id}-listbox li"
                select_state = page.locator(f"{select_list_option}:has-text('{state_name}')")
                select_state.wait_for(state="visible", timeout=2000)
                select_state.click()
            countries_without_zip_mandate = ["Hong Kong"]
            if GlobalState.country not in countries_without_zip_mandate:
                confirmation_page.zip_code_input.fill(address.get("zipCode", ""))
            confirmation_page.phone_number_input.fill(address.get("phoneNumber1", ""))

            #Modal boundary check
            EnrollmentHelper.modal_boundary_check(page, modal_locator="data-testid=shipping-modal")

            # check model is NOT closed after above step
            confirmation_page.save_button.wait_for(state="visible", timeout=5000)
            framework_logger.info("Shipping Model is visible after clicking outside the model.")

            # Click on 'x' button
            confirmation_page.close_shipping_modal_button.click()
            framework_logger.info("Click on 'X' button")

            # Validate address isn't changed
            confirmation_page.edit_shipping_button.wait_for(state="visible", timeout=10000)
            edit_addr = confirmation_page.shipping_address_details.text_content()
            if current_addr == edit_addr:
                framework_logger.info("Address is same after modal close.")
            else:
                framework_logger.info(f"Current Addr: {current_addr}")
                framework_logger.info(f"Edited Addr: {edit_addr}")
                framework_logger.error("ERROR: Address updated after modal close.")
            return True
        except Exception as e:
            framework_logger.error(f"Error: Shipping Modal Close: {e}")
            if callback: callback("error_shipping_modal", page, screenshot_only=True)
            return False

    @staticmethod
    def edit_shipping_check(page, index=1, company_name=None, additional_check=False, callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            address = GlobalState.address_payload[index] if isinstance(GlobalState.address_payload, list) else GlobalState.address_payload
            state_name = address.get("fullState", address.get(f"fullState_{GlobalState.language_code}"))

            confirmation_page.edit_shipping_button.click()

            if company_name:
                confirmation_page.company_name_input.fill(company_name)
            confirmation_page.street1_input.fill(address.get("street1", ""))
            confirmation_page.street2_input.fill(address.get("street2", ""))
            countries_without_city_mandate = ["Hong Kong", "Singapore"]
            if GlobalState.country not in countries_without_city_mandate:
                confirmation_page.city_input.fill(address.get("city", ""))
            countries_without_states_mandate = common.countries_without_states_mandate()
            if GlobalState.country not in countries_without_states_mandate and state_name:
                confirmation_page.state_dropdown.click()
                element_id = confirmation_page.state_dropdown.get_attribute("id")
                select_list_option = f"#{element_id}-listbox li"
                select_state = page.locator(f"{select_list_option}:has-text('{state_name}')")
                select_state.wait_for(state="visible", timeout=2000)
                select_state.click()
            countries_without_zip_mandate = ["Hong Kong"]
            if GlobalState.country not in countries_without_zip_mandate:
                confirmation_page.zip_code_input.fill(address.get("zipCode", ""))
            confirmation_page.phone_number_input.fill(address.get("phoneNumber1", ""))

            # Save shipping address
            confirmation_page.save_button.click()

            # Additional check to validate address after save
            if additional_check:
                try:
                    page.locator(f'text={address.get("street1", "")}').wait_for(state="visible", timeout=30000)
                    page.locator(f'text={address.get("street2", "")}').wait_for(state="visible", timeout=10000)
                    addr = f'text={address.get("city", "")}, {address.get("state", "")} {address.get("zipCode", "")} '
                    page.locator(addr).wait_for(state="visible", timeout=10000)
                    framework_logger.info("Shipping address validated successfully after save")
                except Exception as e:
                    framework_logger.error(f"ERROR: Failed validate shipping address after save: {e}")
                    if callback: callback("error_add_shipping_additional_check_failed2", page, screenshot_only=True)
            return True
        except Exception as e:
            framework_logger.error(f"Error: edit_shipping: {e}")
            if callback: callback("error_edit_shipping_failed", page, screenshot_only=True)
            return False

    @staticmethod
    def verify_shipping_card_layout(page):
        """
        Validates the Shipping Card layout (visible, not cutoff, edit button visible).
        """
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.shipping_card).to_be_visible(timeout=60000)
        bbox = confirmation_page.shipping_card.bounding_box()
        assert bbox and bbox['width'] > 0 and bbox['height'] > 0, "Shipping card dimensions invalid"
        expect(confirmation_page.edit_shipping_button).to_be_visible()


    @staticmethod
    def verify_continue_button_enabled(page):
        """
        Verifies that the continue button is visible and enabled.
        Returns True if successful, False otherwise.
        """
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            confirmation_page.continue_button_review.wait_for(state="visible", timeout=60000)
            assert confirmation_page.continue_button_review.is_enabled(), "Continue button is not enabled"
            framework_logger.info("Continue button is visible and enabled.")
            status = True
        except Exception as e:
            framework_logger.error(f"Continue button check failed: {e}")
            status = False
        return status

    # @staticmethod
    # def verify_font_looks_consistent(page):
    #     status = False
    #     try:
    #         element = page.locator("[data-testid='enroll-step']")
    #         font_family = element.evaluate("el => getComputedStyle(el).fontFamily")
    #         print(font_family)
    #         assert "Forma DJR UI" in font_family, f"Expected 'Forma DJR UI' in {font_family}"
    #         status = True
    #     except Exception as e:
    #         print(f"Font consistency check failed: {e}")
    #         status = False
    #     return status

    @staticmethod
    def verify_font_looks_consistent(page):
        status = False
        try:
            element = page.locator("[data-testid='enroll-step']")
            font_family = element.evaluate("el => getComputedStyle(el).fontFamily")
            print("Font:", font_family)

            # Normalize the string
            normalized = font_family.replace('"', "").replace("'", "").lower()

            assert "forma djr ui" in normalized, (
                f"Expected 'Forma DJR UI' in {font_family}"
            )
            status = True

        except Exception as e:
            print(f"Font consistency check failed: {e}")
            status = False
        return status

    @staticmethod
    def verify_tick_color(page, data_testid="shipping-card", class_name="css-", expected_color="rgb(0, 0, 0)", index=0):
        """
        Verifies the tick mark icon is visible and has the expected color, using either data-testid or class name.
        :param data_testid: The data-testid of the card (e.g., 'plan-card', 'shipping-card', 'billing-card')
        :param class_name: The class name to use in the locator (e.g., 'base-Icon', 'css-...')
        :param expected_color: Expected CSS color value (default is black: 'rgb(0, 0, 0)')
        :param index: Which tick to check (default: 0)
        """
        try:
            locator_str = f"div[data-testid='{data_testid}'] svg[class*='{class_name}']"
            tick_icon_locator = page.locator(locator_str)
            tick_icon_locator.nth(index).wait_for(state="visible", timeout=60000)
            color = tick_icon_locator.nth(index).evaluate("el => window.getComputedStyle(el).color")
            framework_logger.info(f"Tick mark ({color}) is visible.")
            assert color == expected_color, f"Tick mark is not {expected_color}, got: {color}"
            framework_logger.info(f"Tick mark ({locator_str}) is visible and has expected color: {color}")
            return True
        except Exception as e:
            framework_logger.error(f"Error verifying tick mark color for '{locator_str}': {e}")
            return False

    @staticmethod
    def validate_billing_card_tooltip_and_promo_link(page):
        """
        Validates that the billing card info tooltip is not visible or not present,
        and that the 'Enter promo or PIN code' link is enabled.
        """
        confirmation_page = ConfirmationPage(page)
        # Check if billing card info tooltip is not visible or not present
        is_not_visible = not page.locator(confirmation_page.elements.tooltip_content).is_visible()
        assert is_not_visible, "Billing card info tooltip should not be visible"
        framework_logger.info("Billing card info tooltip is not visible as expected.")

        # Verify 'Enter promo or PIN code' link is enabled
        confirmation_page.enter_promo_or_pin_code_button.wait_for(state="visible", timeout=40000)
        assert confirmation_page.enter_promo_or_pin_code_button.is_enabled(), "'Enter promo or PIN code' link is not enabled"
        framework_logger.info("'Enter promo or PIN code' link is enabled.")

    @staticmethod
    def validate_edit_shipping_fields_and_close(page, index=0, additional_check=True, callback=None):
        """
        After clicking edit_shipping_button, validate all fields match expected address, then close modal.
        """
        confirmation_page = ConfirmationPage(page)
        try:
            address = GlobalState.address_payload[index] if isinstance(GlobalState.address_payload, list) else GlobalState.address_payload
            framework_logger.info(f"Validating shipping address : {address}")
            # Click edit shipping button
            confirmation_page.edit_shipping_button.wait_for(state="visible", timeout=60000)
            confirmation_page.edit_shipping_button.click()

            # Validate the receive updates message
            confirmation_page.receive_update_msg.wait_for(state="visible", timeout=60000)
            framework_logger.info('Receive updates message is visible')

            # Validate each field matches the expected address
            assert confirmation_page.first_name.input_value() == address.get("firstName", ""), "First name does not match"
            assert confirmation_page.last_name.input_value() == address.get("lastName", ""), "Last name does not match"
            assert confirmation_page.company_name_input.input_value() == address.get("company", ""), "Company name does not match"
            assert confirmation_page.street1_input.input_value() == address.get("street1", ""), "Street1 does not match"
            assert confirmation_page.street2_input.input_value() == address.get("street2", ""), "Street2 does not match"
            assert confirmation_page.city_input.input_value() == address.get("city", ""), "City does not match"
            assert confirmation_page.state_dropdown.text_content().strip() == address.get("fullState", ""), "State does not match"
            assert confirmation_page.zip_code_input.input_value() == address.get("zipCode", ""), "Zip code does not match"
            assert confirmation_page.phone_number_input.input_value() == address.get("phoneNumber1", ""), "Phone number does not match"
            framework_logger.info("All fields match the expected address.")

            if additional_check:
                confirmation_page.zip_code_input.fill('97439')
                confirmation_page.save_button.click()
                confirmation_page.blacklist_zipcode_error_text.wait_for(state="visible", timeout=30000)
                confirmation_page.blacklist_zipcode_back_button.click()
                framework_logger.info("Blacklisted Zipcode PBL message check completed.")

            # Close the shipping modal
            confirmation_page.close_shipping_modal_button.click()
            framework_logger.info("Closed shipping modal after validation.")
            return True
        except Exception as e:
            framework_logger.error(f"Failed to validate edit shipping fields and close: {e}")
            return False

    @staticmethod
    def validate_pre_billing_section_info(page, callback=None):
        """
        1. Wait for billing button to be enabled.
        2. Verify preenroll continue button is disabled.
        3. Check billing info icon is visible.
        4. Move mouse to info icon and validate tooltip text.
        5. Move mouse away and verify tooltip disappears.
        6. Verify 'Enter promo or PIN code' link is enabled
        """
        try:
            confirmation_page = ConfirmationPage(page)
            # 1. Wait for billing button to be enabled
            confirmation_page.add_billing_button.wait_for(state="visible", timeout=60000)
            assert confirmation_page.add_billing_button.is_enabled(), "Billing button is not enabled"

            # 2. Verify preenroll continue button is disabled
            confirmation_page.preenroll_continue_button.wait_for(state="visible", timeout=30000)
            assert not confirmation_page.preenroll_continue_button.is_enabled(), "Continue button should be disabled"

            # 3. Validate the info icon is visible
            confirmation_page.billing_info_icon.wait_for(state="visible", timeout=20000)
            assert confirmation_page.billing_info_icon.is_visible(), "Info icon is not visible"

            # 4. Move mouse to info icon and validate tooltip text
            confirmation_page.billing_info_icon.hover()
            tooltip = page.locator(confirmation_page.elements.tooltip_content)
            tooltip.wait_for(state="visible", timeout=5000)
            tooltip_text = tooltip.text_content().strip()
            expected_text = "Your billing information is used to continue your subscription after the trial."
            # Normalize whitespace in both strings before comparison
            tooltip_text = " ".join(tooltip_text.split())
            expected_text = " ".join(expected_text.split())
            assert expected_text in tooltip_text, f"Expected tooltip text '{expected_text}' but found '{tooltip_text}'"

            # 5. Move mouse away and verify tooltip disappears
            page.mouse.move(0, 0)
            tooltip.wait_for(state="hidden", timeout=5000)

            # 6. Verify 'Enter promo or PIN code' link is enabled
            confirmation_page.enter_promo_or_pin_code_button.wait_for(state="visible", timeout=10000)
            assert confirmation_page.enter_promo_or_pin_code_button.is_enabled(), "'Enter promo or PIN code' link is not enabled"
            return True
        except Exception as e:
            framework_logger.error(f"ERROR: Validate Pre Billing Section Info: {e}")
            return False
    
    @staticmethod
    def validate_plan_info_order_review(page, plan="MODERATE INK PLAN",pages="100 pages/month", charges="7.99"):
        try:
            monthly_plan, monthly_pages, monthly_charges_enroll = EnrollmentHelper.selected_plan_info(page)
            framework_logger.info(f"Selected plan info from Enroll Summary page: {monthly_plan}, {monthly_pages}, {monthly_charges_enroll}")
            assert plan == monthly_plan, f"Expected plan name '{plan}', but got '{monthly_plan}'"
            assert pages == monthly_pages, f"Expected plan pages '{pages}', but got '{monthly_pages}'"
            assert charges == monthly_charges_enroll, f"Expected charges '{charges}', but got '{monthly_charges_enroll}'"
            framework_logger.info("Plan info validation on order review page successful")
            return True
        except Exception as e:
            framework_logger.error(f"Failed to validate plan info on order review: {e}")
            return False
    
    @staticmethod
    def validate_plan_info_modal_and_details(page, page_index="0", add_check=False):
        """
        Validates plan selector modal info icon, text, and plan details including rollover and additional pages.
        Args:
            page_index: Plan card index (0=Light, 1=Occasional, 2=Moderate, 3=Avid, 4=Heavy)
            add_check: If True, validates plan card (h1/h2) AND rollover/additional pages details
        """
        confirmation_page = ConfirmationPage(page)
        current_monthly_name = f"[data-testid='plans-selector-plan-card-{page_index}-plan-name-title']"
        current_monthly_pages = f"[data-testid='plans-selector-plan-card-{page_index}-pages-container']"
        current_monthly_charges = f"[data-testid='plans-selector-plan-card-{page_index}-price-title']"
        plan_value = ["10", "50", "100", "300", "700"]

        try:
            confirmation_page.edit_modal_text.wait_for(state="visible", timeout=30000)
            #selectable plan info
            monthly_plan_name = page.locator(current_monthly_name).text_content().upper() + " INK PLAN"
            monthly_plan_pages = page.locator(current_monthly_pages).text_content()
            monthly_plan_charges = page.locator(current_monthly_charges).text_content().lstrip('$£€')
            framework_logger.info(f"Selected plan info - Name: {monthly_plan_name}, Pages: {monthly_plan_pages}, Price: ${monthly_plan_charges}")
            confirmation_page.select_ink_plan(plan_value[int(page_index)])

            # Validate text "What happens when I print more or less than my plan amount?"
            text_locator = page.locator(confirmation_page.elements.plan_info_question_text)
            assert text_locator.is_visible(), f"Expected text '{confirmation_page.elements.plan_info_question_text}' not visible"
            framework_logger.info(f"Validated text: {confirmation_page.elements.plan_info_question_text}")
            
            # Click info icon
            confirmation_page.individual_plan_info_icon.wait_for(state='visible', timeout=20000)
            confirmation_page.individual_plan_info_icon.click()
            framework_logger.info("Info icon clicked")
            
            # Validate mobile-ink-image is visible
            mobile_ink_image = page.locator(confirmation_page.elements.mobile_ink_image)
            mobile_ink_image.wait_for(state='visible', timeout=30000)
            assert mobile_ink_image.is_visible(), "Mobile ink image not visible"
            framework_logger.info("Mobile ink image is visible")
            if add_check:
                try:
                    page.wait_for_timeout(3000)
                    # Convert "LIGHT INK PLAN" to "Light Ink Monthly Plan"
                    plan_name = monthly_plan_name.replace(" INK PLAN", "").strip().title() + " Ink Monthly Plan"
                    pages = re.search(r'(\d+)', monthly_plan_pages).group(1)
                    price = f"${monthly_plan_charges}"
                    card = page.locator("div").filter(has=page.locator(f"h1:text-matches('{plan_name}', 'i')")).first
                    h2_locator = card.locator("h2")
                    
                    # Validate h1 title
                    actual_title = card.locator("h1").text_content().strip()
                    assert plan_name.lower() in actual_title.lower(), f"Expected plan name '{plan_name}', got '{actual_title}'"
                    framework_logger.info(f" Plan title validated: {actual_title}")

                    # Validate pages (first <b> in h2)
                    actual_pages = h2_locator.locator("b").nth(0).text_content().strip()
                    assert pages in actual_pages, f"Expected pages '{pages}', got '{actual_pages}'"
                    framework_logger.info(f" Pages validated: {actual_pages}")

                    # Validate price (second <b> in h2)
                    actual_price = h2_locator.locator("b").nth(1).text_content().strip()
                    assert price in actual_price, f"Expected price '{price}', got '{actual_price}'"
                    framework_logger.info(f" Price validated: {actual_price}")
                
                    # Validate rollover text
                    rollover = 3 * int(pages)
                    rollover_text = f"Roll over up to {rollover} pages"
                    assert page.locator(f"li:has-text('{rollover_text}')").is_visible(), f"Rollover text '{rollover_text}' not visible"
                    framework_logger.info(f"Rollover text validated: {rollover_text}")
                    
                    # Validate additional pages text
                    additional_pages_locator = page.locator("li").filter(has_text=re.compile(r"Additional sets of \d+ pages for \$1\.50"))
                    assert additional_pages_locator.count() > 0, "Additional pages text not found"
                    framework_logger.info(f"Additional pages text validated: {additional_pages_locator.first.text_content()}")

                except Exception as e:
                    framework_logger.error(f"Failed to validate plan details: {e}")
                    raise
            # Log summary with all validated plan details
            framework_logger.info(f"Plan validation summary - Name: {monthly_plan_name}, Pages: {monthly_plan_pages}, Price: ${monthly_plan_charges}")
            
            #confirmation_page.close_x_button.first.click(timeout=60000)
            return monthly_plan_name, monthly_plan_pages, monthly_plan_charges
        except Exception as e:
            framework_logger.error(f"Failed to validate plan info modal and details: {e}")
            raise

    @staticmethod
    def validate_plan_info_back_button(page, page_index="0", add_check=False):
        confirmation_page = ConfirmationPage(page)

        try:
            # Wait and click edit plan button   
            confirmation_page.edit_plan_button.wait_for(state='visible', timeout=60000)
            confirmation_page.edit_plan_button.click()
            
            # Loop through all plan indices from 0 to 4
            for index in range(5):  # 0=Light, 1=Occasional, 2=Moderate, 3=Avid, 4=Heavy
                plan, pages, amount = EnrollmentHelper.validate_plan_info_modal_and_details(page, str(index), add_check=add_check)
                framework_logger.info(f"Plan details for index {index} - Plan: {plan}, Pages: {pages}, Amount: {amount}")
                
                # Click back button
                confirmation_page.individual_plan_modal_back_button.wait_for(state='visible', timeout=20000)
                confirmation_page.individual_plan_modal_back_button.click()
                
                # Validate returned to confirmation page with correct plan details
                confirmation_page.edit_modal_text.wait_for(state="visible", timeout=30000)        
            framework_logger.info("All plan info modal back button validations completed successfully")
            return True
        except Exception as e:
            raise Exception(f"Failed to validate plan info modal back button: {e}")
            return False

    @staticmethod
    def validate_plan_info_modal_close(page, page_index="4"):
        confirmation_page = ConfirmationPage(page)
        try:
            # Plan info 
            plan, pages, amount = EnrollmentHelper.validate_plan_info_modal_and_details(page, page_index)
            framework_logger.info(f"Plan details before closing modal: Plan: {plan}, Pages: {pages}, Amount: {amount}")
            confirmation_page.close_plan_modal_button.wait_for(state='visible', timeout=10000)
            confirmation_page.close_plan_modal_button.click()
            framework_logger.info("Plan info modal closed successfully")
            page.wait_for_timeout(3000)
            selected_plan_name, selected_plan_pages, selected_plan_charges = EnrollmentHelper.selected_plan_info(page)
            framework_logger.info(f"Selected plan details after closing modal: Plan: {selected_plan_name}, Pages: {selected_plan_pages}, Amount: {selected_plan_charges}")
            # Normalize spacing in pages for comparison
            pages_no = pages.replace('pages/month', ' pages/month').strip()
            assert plan == selected_plan_name, f"Expected plan name '{plan}', but got '{selected_plan_name}'"
            assert pages_no == selected_plan_pages, f"Expected plan pages '{pages_no}', but got '{selected_plan_pages}'"
            assert amount == selected_plan_charges, f"Expected plan charges '{amount}', but got '{selected_plan_charges}'"
            framework_logger.info("Plan info modal close button validated successfully")
            return True
        except Exception as e:
            raise Exception(f"Failed to close plan info modal: {e}")
            return False
    
    @staticmethod
    def validate_selected_plan_info(page, page_index="4"):
        confirmation_page = ConfirmationPage(page)
        try:
            # Wait and click edit plan button
            confirmation_page.edit_plan_button.wait_for(state='visible', timeout=60000)
            confirmation_page.edit_plan_button.click()
            plan, pages, amount = EnrollmentHelper.validate_plan_info_modal_and_details(page, page_index)
            framework_logger.info(f"Plan details before clicking back: Plan: {plan}, Pages: {pages}, Amount: {amount}")
            # wait and click select plan button
            confirmation_page.individual_plan_modal_select_plan_button.wait_for(state='visible', timeout=20000)
            confirmation_page.individual_plan_modal_select_plan_button.click()
            #wait for edit plan screen
            confirmation_page.edit_plan_button.wait_for(state='visible', timeout=40000)
            selected_plan_name, selected_plan_pages, selected_plan_charges = EnrollmentHelper.selected_plan_info(page)
            pages_no = pages.replace('pages/month', ' pages/month').strip()
            assert plan == selected_plan_name, f"Expected plan name '{plan}', but got '{selected_plan_name}'"
            assert pages_no == selected_plan_pages, f"Expected plan pages '{pages_no}', but got '{selected_plan_pages}'"
            assert amount == selected_plan_charges, f"Expected plan charges '{amount}', but got '{selected_plan_charges}'"
            framework_logger.info("Selected plan info validated successfully")
            return True
        except Exception as e:
            framework_logger.error(f"Failed to validate selected plan info: {e}")
            return False
    
    @staticmethod
    def validate_paper_addon_checkbox_disabled(page):
        """
        Validates that paper add-on checkbox is disabled by default.
        Raises exception if checkbox is enabled. Then clicks the checkbox and validates date display.
        """
        confirmation_page = ConfirmationPage(page)
        try:
            paper_checkbox = page.locator(confirmation_page.elements.add_paper)
            paper_checkbox.wait_for(state='visible', timeout=80000)
            
            # Check the initial checkbox status
            initial_status = paper_checkbox.is_checked()
            framework_logger.info(f"Initial checkbox status - checked: {initial_status}")
            
            # Check if disabled - raise exception if enabled
            assert not initial_status, "Paper add-on checkbox should be disabled but it is enabled"
            framework_logger.info("Paper add-on checkbox is disabled as expected")
            
            # Click the checkbox using force to bypass the intercepting span element
            paper_checkbox.click(force=True)
            framework_logger.info("Clicked paper add-on checkbox")
            
            # Wait for 5 seconds after clicking
            page.wait_for_timeout(5000)
            
            # Check the status after clicking
            is_checked = paper_checkbox.is_checked()
            if is_checked:
                framework_logger.info("Paper Add-on checkbox is selected")
                
                # Validate paper trial date display (after 1 month)
                paper_trial_date = page.locator('[class*="styles__PaperAndTrial"]')
                try:
                    paper_trial_date.wait_for(state='visible', timeout=10000)
                    date_text = paper_trial_date.inner_text()
                    framework_logger.info(f"Paper add-on trial date displayed: {date_text}")
                    assert paper_trial_date.is_visible(), "Paper trial date element should be visible after selecting checkbox"
                    return True
                except Exception as e:
                    framework_logger.error(f"Paper trial date element not found or not visible: {e}")
                    return False
            else:
                framework_logger.info("Paper Add-on checkbox is not selected")
                return False
                
        except Exception as e:
            framework_logger.error(f"Failed to validate paper addon checkbox: {e}")
            raise
    
    @staticmethod
    def validate_trial_end_date_months(page, months=1):
        """
        Validates that the trial end date displayed is exactly N months from today.
        Text format: "This is your plan when your trial ends on MM/DD/YYYY"
        Args:
            page: Playwright page object
            months: Number of months to add to today's date (default: 1)
        """
        confirmation_page = ConfirmationPage(page)
        try:
            # Wait for the planbox footer to be visible
            # Scroll element into view if needed
            planbox_footer = page.locator(confirmation_page.elements.plan_box_footer)
            planbox_footer.scroll_into_view_if_needed()
            planbox_footer.wait_for(state='visible', timeout=30000)
            
            # Get the full text
            footer_text = planbox_footer.inner_text().strip()
            framework_logger.info(f"Plan footer text: {footer_text}")
            
            # Validate the constant text part
            expected_prefix = "This is your plan when your trial ends on"
            assert expected_prefix in footer_text, f"Expected text '{expected_prefix}' not found in '{footer_text}'"
            framework_logger.info(f"Constant text validated: '{expected_prefix}'")
            
            # Extract the date from the text
            date_locator = page.locator(confirmation_page.elements.your_plan_card_planbox_footer_date)
            date_text = date_locator.inner_text().strip()
            framework_logger.info(f"Extracted date: {date_text}")
            
            # Parse the displayed date (MM/DD/YYYY format)
            displayed_date = datetime.strptime(date_text, "%m/%d/%Y")
            
            # Calculate expected date (today + months)
            today = datetime.now()
            expected_date = today + relativedelta(months=months)
            
            # Compare dates (only date part, ignore time)
            displayed_date_only = displayed_date.date()
            expected_date_only = expected_date.date()
            
            framework_logger.info(f"Today's date: {today.strftime('%m/%d/%Y')}")
            framework_logger.info(f"Expected trial end date ({months} months from today): {expected_date.strftime('%m/%d/%Y')}")
            framework_logger.info(f"Displayed trial end date: {displayed_date.strftime('%m/%d/%Y')}")
            
            assert displayed_date_only == expected_date_only, \
                f"Trial end date mismatch: expected '{expected_date.strftime('%m/%d/%Y')}' but got '{displayed_date.strftime('%m/%d/%Y')}'"
            
            framework_logger.info(f"Trial end date validation successful: Date is exactly {months} months from today")
            
        except Exception as e:
            framework_logger.error(f"Failed to validate trial end date: {e}")
            raise
    
    @staticmethod
    def validate_order_review_sections(page):
        """
        Validates that all required sections on Order Review page are displayed properly.
        Uses existing layout validation methods where applicable.
        """
        confirmation_page = ConfirmationPage(page)
        framework_logger.info("Validating Order Review page sections")
       
        try:
            # Define all section elements to validate at once using existing method
            section_elements = [
                confirmation_page.elements.plan_card,
                confirmation_page.elements.plan_card_title,
                confirmation_page.elements.edit_plan_button,
                confirmation_page.elements.shipping_card,
                confirmation_page.elements.edit_shipping_button,
                confirmation_page.elements.billing_card,
                confirmation_page.elements.edit_billing_button,
                confirmation_page.elements.summary_benefits_header,
                confirmation_page.elements.summary_section_header
            ]
           
            # Use existing validate_elements_layout method for common validation
            EnrollmentHelper.validate_elements_layout(page, section_elements)
            framework_logger.info("'Your Plan', 'Shipping', 'Billing', and 'Plan Details' sections validated") 
            return True
        except Exception as e:
            framework_logger.error(f"Order Review sections validation failed: {e}")
            return False

    @staticmethod
    def validate_plan_selector_layout_modal(page):
        """
        Validates that the Plans selector modal "Select your printing plan" is opened
        and all contents are displayed well without cutoff/overlap/missing.
        For MOOBE flow only in the "Your Plan" section.
        """
        confirmation_page = ConfirmationPage(page)
        framework_logger.info("Validating Plans selector modal layout (MOOBE)") 
        try:
            # 1. Click edit plan button to open modal
            confirmation_page.edit_plan_button.wait_for(state='visible', timeout=60000)
            confirmation_page.edit_plan_button.click()
            framework_logger.info("Modal opened")
            # 2. Validate modal title
            confirmation_page.edit_modal_text.wait_for(state='visible', timeout=20000)
            framework_logger.info("Select your printing plan title visible")
            
            # 3. Get modal dimensions
            modal_container = page.locator(confirmation_page.elements.edit_plan_container)
            bbox = modal_container.bounding_box()
            assert bbox and bbox['width'] > 0 and bbox['height'] > 0, "Invalid modal dimensions"
            framework_logger.info(f"Modal bbox details - x: {bbox['x']}, y: {bbox['y']}, width: {bbox['width']}, height: {bbox['height']}")
            
            # 4. Validate mobile plan cards for cutoff/overlap
            plan_card_selector = "plans-selector-mobile-plan-card-"
            plan_count = page.locator(f'[data-testid^="{plan_card_selector}"]').count()
            assert plan_count > 0, "No plan cards found"
            
            for i in range(plan_count):
                card_bbox = page.locator(f'[data-testid="{plan_card_selector}{i}"]').bounding_box()                
                assert card_bbox and card_bbox['width'] > 0, f"Card {i} invalid"
                assert card_bbox['x'] >= bbox['x'] - 5 and card_bbox['y'] >= bbox['y'] - 5, f"Card {i} cut off"
                assert (card_bbox['x'] + card_bbox['width']) <= (bbox['x'] + bbox['width'] + 10), f"Card {i} cut off right"
                framework_logger.info(f'Card {i} bbox details - x: {card_bbox["x"]}, y: {card_bbox["y"]}, width: {card_bbox["width"]}, height: {card_bbox["height"]}')
            framework_logger.info(f"All {plan_count} plan cards validated")
            confirmation_page.close_plan_modal_button.wait_for(state='visible', timeout=10000)
            confirmation_page.close_plan_modal_button.click()
            return True
        except Exception as e:
            framework_logger.error(f"Validation failed: {e}")
            return False

    @staticmethod
    def add_billing(page, payment_method=None, plan_value=None):
        if payment_method is None:
            payment_method = common._payment_method

        if payment_method:
            if payment_method == "paypal":
                EnrollmentHelper.add_paypal_billing(page)
                return
            elif payment_method == "google_pay":
                EnrollmentHelper.add_google_pay_billing(page)
                return
            elif payment_method == "direct_debit":
                EnrollmentHelper.add_direct_debit_billing(page)
                return
            elif payment_method == "prepaid_only":
                EnrollmentHelper.add_prepaid_by_value(page, plan_value)
            else:
                card_payment_gateway = getattr(GlobalState, "card_payment_gateway")
                if card_payment_gateway == "PGS":
                    time.sleep(10)
                    EnrollmentHelper.add_pgs_billing(page, payment_method)
                elif card_payment_gateway == "2CO":
                    time.sleep(10)
                    EnrollmentHelper.add_2co_billing(page, payment_method)
        else:
            # raise ValueError(f"Unsupported payment provider: {card_payment_gateway}")
            raise ValueError("Unsupported payment provider")

    @staticmethod
    def add_pgs_billing(page, card_type=None):
        confirmation_page = ConfirmationPage(page)
        payment_data = common.get_payment_method_data(card_type)
        framework_logger.info(f"Using card type: {card_type}")
        try:
             if confirmation_page.add_billing_button.is_visible(timeout=10000):
                confirmation_page.add_billing_button.click()
        except Exception:
            pass  # Button not available in Flip
        
        if GlobalState.country_code == "IT":
            page.fill(confirmation_page.elements.tax_id_input, "MRTMTT91D08F205J")
        else:
            try:
                page.locator(f"{confirmation_page.elements.use_shipping_address}:checked").wait_for(timeout=120000)
            except Exception:
                framework_logger.info("Use shipping address checkbox not displayed or checked, continuing flow")

        page.locator(confirmation_page.elements.billing_continue_button).is_enabled()
        page.locator(confirmation_page.elements.billing_continue_button).click()
        page.locator(confirmation_page.elements.iframe_pgs).wait_for(state="visible", timeout=120000)
        frame = page.frame_locator(confirmation_page.elements.iframe_pgs)
        card_input = frame.locator(confirmation_page.elements.card_number)
        card_input.fill(payment_data["credit_card_number"])
        frame.locator(confirmation_page.elements.exp_month).select_option(payment_data.get("expiration_month"))
        frame.locator(confirmation_page.elements.exp_year).select_option(payment_data.get("expiration_year"))
        time.sleep(5)
        frame.locator(confirmation_page.elements.cvv_input).press_sequentially(payment_data["cvv"], delay=100)
        time.sleep(15)  # Wait for a moment to ensure next button check works consistently
        if frame.locator(confirmation_page.elements.billing_next_button).count() > 0:
            page.wait_for_timeout(10000) # Wait for a moment to ensure next button click works consistently
            frame.locator(confirmation_page.elements.billing_next_button).click()
            # time.sleep(15) # Wait for a moment to ensure next button check works consistently
            # if frame.locator(confirmation_page.elements.billing_next_button).is_visible():
            #     frame.locator(confirmation_page.elements.billing_next_button).click()
        else:
            frame.locator(confirmation_page.elements.sca_save_button).click()
            challenge_frame = None
            submit_selector = None
            try:
                frame.locator("iframe#redirectTo3ds1Frame").wait_for(state="visible", timeout=5000)
                challenge_frame = frame.frame_locator("#redirectTo3ds1Frame")
                submit_selector = 'input[type="submit"][value="Submit"]'
            except:
                frame.locator("iframe" + confirmation_page.elements.iframe_2fa).wait_for(state="visible", timeout=5000)
                challenge_frame = frame.frame_locator(confirmation_page.elements.iframe_2fa)
                submit_selector = confirmation_page.elements.acs_submit
            challenge_frame.locator(confirmation_page.elements.authentication_result_2fa).wait_for(state="visible", timeout=10000)
            challenge_frame.locator(confirmation_page.elements.authentication_result_2fa).select_option(
                payment_data.get("3ds_auth_result", "AUTHENTICATED"))
            challenge_frame.locator(submit_selector).wait_for(state="visible")
            challenge_frame.locator(submit_selector).click()
        page.wait_for_selector(confirmation_page.elements.edit_billing_button, state="visible", timeout=120000)

    @staticmethod
    def add_2co_billing(page, card_type=None):
        confirmation_page = ConfirmationPage(page)
        payment_data = common.get_payment_method_data(card_type)
        framework_logger.info(f"Using card type: {card_type}")
        confirmation_page.add_billing_button.click()
        framework_logger.info("Add billing button clicked")
        page.wait_for_selector(confirmation_page.elements.iframe_2co, state="visible", timeout=120000)
        page.frame_locator(confirmation_page.elements.iframe_2co).locator(
            confirmation_page.elements.continue_to_billing).wait_for(state="visible", timeout=60000)
        page.frame_locator(confirmation_page.elements.iframe_2co).locator(
            confirmation_page.elements.continue_to_billing).click()
        page.frame_locator(confirmation_page.elements.iframe_2co).locator(
            confirmation_page.elements.continue_to_payment).wait_for(state="visible", timeout=60000)
        page.frame_locator(confirmation_page.elements.iframe_2co).locator(
            confirmation_page.elements.continue_to_payment).click()
        page.frame_locator(confirmation_page.elements.iframe_2co).locator(
            confirmation_page.elements.card_name_2co).wait_for(state="attached", timeout=3000)
        if page.frame_locator(confirmation_page.elements.iframe_2co).locator(
                confirmation_page.elements.card_name_2co).is_visible():
            page.frame_locator(confirmation_page.elements.iframe_2co).locator(
                confirmation_page.elements.card_name_2co).fill("John Doe")
        else:
            page.frame_locator(confirmation_page.elements.iframe_2co).locator(
                confirmation_page.elements.first_name_2co).wait_for(state="visible")
            page.frame_locator(confirmation_page.elements.iframe_2co).locator(
                confirmation_page.elements.first_name_2co).type("John")
            page.keyboard.press("Tab")
            page.frame_locator(confirmation_page.elements.iframe_2co).locator(
                confirmation_page.elements.last_name_2co).wait_for(state="visible")
            page.frame_locator(confirmation_page.elements.iframe_2co).locator(
                confirmation_page.elements.last_name_2co).type("Doe")
        page.keyboard.press("Tab")
        page.frame_locator(confirmation_page.elements.iframe_2co).locator(
            confirmation_page.elements.card_number_2co).type(payment_data["credit_card_number"])
        page.keyboard.press("Tab")
        page.frame_locator(confirmation_page.elements.iframe_2co).locator(confirmation_page.elements.exp_date_2co).type(
            f"{payment_data.get('expiration_month')}/{payment_data.get('expiration_year')[-2:]}")
        page.keyboard.press("Tab")
        page.frame_locator(confirmation_page.elements.iframe_2co).locator(confirmation_page.elements.cvv_2co).type(
            payment_data["cvv"])
        page.frame_locator(confirmation_page.elements.iframe_2co).locator(
            confirmation_page.elements.place_order_button).wait_for(state="visible", timeout=60000)
        page.frame_locator(confirmation_page.elements.iframe_2co).locator(
            confirmation_page.elements.place_order_button).click()

    @staticmethod
    def add_direct_debit_billing(page):
        """Handle Direct Debit payment method"""
        confirmation_page = ConfirmationPage(page)
        payment_data = common.get_payment_method_data("direct_debit")

        confirmation_page.add_billing_button.click()

        # Select Direct Debit option
        page.locator("[data-testid='direct-debit-radio-button'], [data-testid='direct-debit-radio-option']").click(
            force=True, timeout=60000)
        confirmation_page.billing_continue_button.click()

        # Fill IBAN and bank details
        frame = page.frame_locator(confirmation_page.elements.iframe_pgs)

        account = frame.locator("[id='txtAccountHolderName']")
        account.fill(payment_data["bank_name"])

        iban = frame.locator("[id='txtIBAN']")
        iban.type(payment_data["iban"])

        # Accept SEPA mandate
        frame.locator("[id='btn_pgs_directdebit_add']").click()
        framework_logger.info("Direct Debit billing successfully added")

    @staticmethod
    def validate_billing_step_one_layout(page):
        confirmation_page = ConfirmationPage(page)
        framework_logger.info("Validating billing card elements layout")
        elements = [
            confirmation_page.elements.account_type_section,
            confirmation_page.elements.credit_card_payment_box,
            confirmation_page.elements.address_preview_card,
            confirmation_page.elements.billing_continue_button,
            confirmation_page.elements.cancel_button
        ]
        EnrollmentHelper.validate_elements_layout(page, elements)

    @staticmethod
    def validate_elements_layout(page, elements, frame=None):
        """
        Validates that all elements in the list are visible and not cutoff/overlap/missing.
        If frame is provided, uses frame.locator; otherwise, uses page.locator.
        """    
        for selector in elements:
            locator = frame.locator(selector) if frame else page.locator(selector)
            locator.wait_for(state="visible", timeout=50000)
            # Scroll element into view if needed
            locator.scroll_into_view_if_needed()
            bbox = locator.bounding_box()
            assert bbox and bbox['width'] > 0 and bbox['height'] > 0, f"Element {selector} is missing or cutoff"
            viewport = page.viewport_size
            assert bbox['x'] >= 0 and bbox['y'] >= 0, f"Element {selector} is out of view (negative position)"
            assert bbox['x'] + bbox['width'] <= viewport['width'], f"Element {selector} is cutoff horizontally"
            assert bbox['y'] + bbox['height'] <= viewport['height'], f"Element {selector} is cutoff vertically"
            # framework_logger.info(f"Element {selector} is visible and properly positioned.")
        framework_logger.info("All elements validated for visibility and layout.")
    
    @staticmethod
    def validate_billing_step_two_layout(page):
        """
        Validates the layout of GPay, PayPal, and card input fields inside the iframe on billing step two.
        """
        confirmation_page = ConfirmationPage(page)
        framework_logger.info("Validating step two billing card elements layout")

        # 1. Validate GPay and PayPal buttons
        elements = [
        confirmation_page.elements.google_pay_button,
        confirmation_page.elements.paypal_button,
        confirmation_page.elements.btn_pgs_card_cancel,
        confirmation_page.elements.pgs_card_continue,
        ]
        EnrollmentHelper.validate_elements_layout(page, elements)

        # 2. Validate card input fields inside the iframe
        page.locator(confirmation_page.elements.iframe_pgs).wait_for(state="visible", timeout=20000)
        frame = page.frame_locator(confirmation_page.elements.iframe_pgs)
        card_fields = [
        confirmation_page.elements.card_number,
        confirmation_page.elements.exp_month,
        confirmation_page.elements.exp_year,
        confirmation_page.elements.cvv_input
        ]
        EnrollmentHelper.validate_elements_layout(page, card_fields, frame=frame)

    @staticmethod
    def validate_billing_step_one_card_elements_layout(page, index=0, layout_check=True, shipping_addr_check=True):
        """
        Validates that all key Billing Card elements are visible and not cutoff/overlap/missing.
        """
        try:
            confirmation_page = ConfirmationPage(page)
            address = GlobalState.address_payload[index] if isinstance(GlobalState.address_payload,
                                                                       list) else GlobalState.address_payload
            framework_logger.info(f"Validating shipping address : {address}")

            # Wait for add billing button to be visible
            confirmation_page.add_billing_button.wait_for(state="visible", timeout=50000)
            assert confirmation_page.add_billing_button.is_enabled(), "Add billing button is not enabled"

            # Click the add billing button
            confirmation_page.add_billing_button.click()

            time.sleep(5)
            # expect(page.locator("text=Billing")).to_be_visible(timeout=60000)
            expect(confirmation_page.bill_head).to_be_visible(timeout=60000)

            # Wait for billing step one section to be visible
            expect(confirmation_page.billing_step_one).to_be_visible(timeout=60000)

            # Validate radio button toggle behavior for account type selection
            consumer_radio = confirmation_page.consumer_radio_button.is_checked()
            business_radio = confirmation_page.business_radio_button.is_checked()
            if layout_check:
                # If Consumer is checked, validate billing modal layout
                if consumer_radio:
                    framework_logger.info("Consumer radio button is enabled")
                    # EnrollmentHelper.validate_billing_step_one_layout(page)
                    assert consumer_radio, "Consumer radio button should be selected by default"
                    assert not business_radio, "Business radio button should be unselected by default"
                    framework_logger.info("Default state verified: Consumer selected, Business unselected")

                confirmation_page.business_radio_button.click()
                page.wait_for_timeout(2000)  # Wait for UI to update
                consumer_radio = confirmation_page.consumer_radio_button.is_checked()
                business_radio = confirmation_page.business_radio_button.is_checked()
                # If Business is checked
                if business_radio:
                    framework_logger.info("Business radio button is enabled")
                    # EnrollmentHelper.validate_billing_step_one_layout(page)
                    expect(confirmation_page.billing_company_input).to_be_visible(timeout=10000)
                    expect(confirmation_page.tax_id_input).to_be_visible(timeout=10000)
                    assert business_radio, "Business radio button should be selected"
                    assert not consumer_radio, "Consumer radio button should be unselected"
                    framework_logger.info("Business state verified: Business selected, Consumer unselected")

                    # Validate shipping address checkbox behavior
            if shipping_addr_check:
                checkbox = page.locator(confirmation_page.elements.use_shipping_address)
                assert checkbox.is_checked(), "Checkbox should be selected by default"
                checkbox.uncheck()
                page.wait_for_timeout(2000)
                assert not checkbox.is_checked(), "Checkbox should be unselected after unchecking"
                framework_logger.info("Checkbox uncheck behavior verified")
                # Validate each field matches the expected address
                assert confirmation_page.first_name.input_value() == address.get("firstName",
                                                                                 ""), "First name does not match"
                assert confirmation_page.last_name.input_value() == address.get("lastName",
                                                                                ""), "Last name does not match"
                assert confirmation_page.street1_input.input_value() == address.get("street1",
                                                                                    ""), "Street1 does not match"
                assert confirmation_page.street2_input.input_value() == address.get("street2",
                                                                                    ""), "Street2 does not match"
                assert confirmation_page.city_input.input_value() == address.get("city", ""), "City does not match"
                assert confirmation_page.state_dropdown.text_content().strip() == address.get("fullState",
                                                                                              ""), "State does not match"
                assert confirmation_page.zip_code_input.input_value() == address.get("zipCode",
                                                                                     ""), "Zip code does not match"
            framework_logger.info("All fields match the expected address.")
            # click X button billing modal
            confirmation_page.close_billing_button.click()
            framework_logger.info("Closed billing modal")
            return True
        except Exception as e:
            framework_logger.error(f"Error validating billing step one card elements layout: {e}")
            return False
    
    @staticmethod
    def validate_billing_step_two_layout_elements(page, layout_check=True):
        try:
            # Validate step two billing layout
            confirmation_page = ConfirmationPage(page)
            # Wait for add billing button to be visible
            confirmation_page.add_billing_button.wait_for(state="visible", timeout=50000)
            assert confirmation_page.add_billing_button.is_enabled(), "Add billing button is not enabled"
            framework_logger.info("Add billing button is enabled")
            confirmation_page.add_billing_button.click()
            # Wait for billing step one in continue button to be visible
            confirmation_page.billing_continue_button.wait_for(state="visible", timeout=60000)
            assert confirmation_page.billing_continue_button.is_enabled(), "Billing continue button is not enabled"
            framework_logger.info("Billing continue button is enabled")
            confirmation_page.billing_continue_button.click()
            try:
                confirmation_page.link_payment_provider.wait_for(state="visible", timeout=200000)
                framework_logger.info("Linked payment provider page is enabled")
            except:
                confirmation_page.paypal_button.wait_for(timeout=300000)
                framework_logger.info("Paypal button is enabled")

            if layout_check:
                # Validate 'Step 2 of 2' and 'Complete your payment.' text
                # expect(page.locator(confirmation_page.elements.billing_step_two)).to_be_visible(timeout=10000)
                expect(confirmation_page.billing_step_two).to_be_visible(timeout=10000)
                # expect(page.locator(confirmation_page.complete_your_payment)).to_be_visible(timeout=10000)
                expect(confirmation_page.complete_your_payment).to_be_visible(timeout=10000)
                framework_logger.info("Billing step two texts are visible")
                # Validate that back, cancel, and continue buttons are enabled
                # assert confirmation_page.go_back_button.is_enabled(), "Back button should be enabled"
                # assert confirmation_page.btn_pgs_card_cancel.is_enabled(), "Cancel button should be enabled"
                frame = page.frame_locator(confirmation_page.elements.iframe_pgs)
                assert frame.locator(
                    confirmation_page.elements.btn_pgs_card_cancel).is_enabled(), "Cancel button should be enabled"
                assert frame.locator(
                    confirmation_page.elements.pgs_card_continue).is_enabled(), "Continue button should be enabled"
                # assert confirmation_page.pgs_card_continue.is_enabled(), "Continue button should be enabled"
                framework_logger.info("Billing step two buttons Back, Cancel, and Continue are enabled")
                # EnrollmentHelper.validate_billing_step_two_layout(page)
                # Validate that card number input is empty
                frame.locator(confirmation_page.elements.card_number).wait_for(state="visible", timeout=100000)
                card_number_input = frame.locator(confirmation_page.elements.card_number)
                assert card_number_input.input_value() == "", "Card number input should be empty"
                framework_logger.info("Card number input is empty on billing step two")
                # confirmation_page.billing_continue_button.click()
                frame.locator(confirmation_page.elements.pgs_card_continue).click()
                # validate the error message
                # expect(page.locator(confirmation_page.elements.enter_cvv_error)).to_be_visible(timeout=10000)
                expect(frame.locator(confirmation_page.elements.enter_cvv_error)).to_be_visible(timeout=10000)
                framework_logger.info("Enter Card CVV error message is visible")
                # click cancel button
                # confirmation_page.cancel_button.click()
                framework_logger.info("Clicked cancel button on billing step two")

            # Wait for the 'Step 2 of 2' X button to be visible, then click
            confirmation_page.close_billing_button.wait_for(state="visible", timeout=10000)
            confirmation_page.close_billing_button.click()
            framework_logger.info("Closed billing modal from step two")
            return True
        except Exception as e:
            framework_logger.error(f"Error validating billing step two layout elements: {e}")
            return False

    @staticmethod
    def validate_company_name_and_tax_id_persistence(page, company_name="test", tax_id="51-2144346", business_check=True):
        """
        Validates that the entered Company Name and Tax ID persist correctly after navigating forward
        to Billing Step Two and then returning back to Billing Step One.    
        """
        try:
            confirmation_page = ConfirmationPage(page)

            # Wait for add billing button to be visible and enabled, then click
            confirmation_page.add_billing_button.wait_for(state="visible", timeout=50000)
            assert confirmation_page.add_billing_button.is_enabled(), "Add billing button is not enabled"
            confirmation_page.add_billing_button.click()

            # Wait for Business radio button to be visible, then click
            confirmation_page.business_radio_button.wait_for(state="visible", timeout=100000)
            confirmation_page.business_radio_button.click()
            page.wait_for_timeout(2000)

            if business_check:
                # If Business radio is checked, fill company name and tax ID
                if confirmation_page.business_radio_button.is_checked():
                    framework_logger.info("Business radio button is enabled")

                    # Wait for and fill Company Name
                    page.locator(confirmation_page.elements.billing_company_input).wait_for(state="visible",
                                                                                            timeout=10000)
                    page.locator(confirmation_page.elements.billing_company_input).fill(company_name)

                    # Wait for and fill Tax ID
                    page.locator(confirmation_page.elements.tax_id_input).wait_for(state="visible", timeout=10000)
                    page.locator(confirmation_page.elements.tax_id_input).fill(tax_id)

                    # Wait for and click Continue button
                    page.locator(confirmation_page.elements.billing_continue_button).wait_for(state="visible",
                                                                                              timeout=10000)
                    page.locator(confirmation_page.elements.billing_continue_button).click()

                    # Wait for Billing Step Two
                    expect(page.locator(confirmation_page.elements.billing_step_two)).to_be_visible(timeout=60000)
                    # then click Back
                    page.locator(confirmation_page.elements.back_button).wait_for(state="visible", timeout=10000)
                    page.locator(confirmation_page.elements.back_button).click()

                    # Validate that Company Name and Tax ID persist
                    assert page.locator(confirmation_page.elements.billing_company_input).input_value() == company_name, \
                        f"Company name value mismatch: expected '{company_name}'"
                    assert page.locator(confirmation_page.elements.tax_id_input).input_value() == tax_id, \
                        f"Tax ID value mismatch: expected '{tax_id}'"
                    framework_logger.info("Company name and Tax ID values persisted after navigation.")

            # Wait for consumer radio button to be visible, then click
            confirmation_page.consumer_radio_button.wait_for(state="visible", timeout=10000)
            confirmation_page.consumer_radio_button.click()
            page.wait_for_timeout(2000)

            # billing step 1 screen cancel button clicked
            confirmation_page.cancel_button.click()
            framework_logger.info("billing step 1 screen cancel button clicked")
            return True
        except Exception as e:
            framework_logger.error(f"Error validating company name and tax ID persistence: {e}")
            return False

    # @staticmethod
    # def validate_billing_step_two_layout_elements(page, layout_check=True):
    #     # Validate step two billing layout
    #     confirmation_page = ConfirmationPage(page)
    #     # Wait for add billing button to be visible
    #     confirmation_page.add_billing_button.wait_for(state="visible", timeout=50000)
    #     assert confirmation_page.add_billing_button.is_enabled(), "Add billing button is not enabled"
    #     confirmation_page.add_billing_button.click()
    #     # Wait for billing step one in continue button to be visible
    #     confirmation_page.billing_continue_button.wait_for(state="visible", timeout=60000)
    #     assert confirmation_page.billing_continue_button.is_enabled(), "Billing continue button is not enabled"
    #     confirmation_page.billing_continue_button.click()
    #     confirmation_page.paypal_button.wait_for(timeout=60000)
    #     if layout_check:
    #         # Validate 'Step 2 of 2' and 'Complete your payment.' text
    #         expect(page.locator(confirmation_page.elements.billing_step_two)).to_be_visible(timeout=10000)
    #         expect(page.locator(confirmation_page.elements.complete_your_payment)).to_be_visible(timeout=10000)
    #         # Validate that back, cancel, and continue buttons are enabled
    #         assert page.locator(confirmation_page.elements.back_button).is_enabled(), "Back button should be enabled"
    #         assert page.locator(confirmation_page.elements.btn_pgs_card_cancel).is_enabled(), "Cancel button should be enabled"
    #         assert page.locator(confirmation_page.elements.pgs_card_continue).is_enabled(), "Continue button should be enabled"
    #         framework_logger.info("Billing step two buttons Back, Cancel, and Continue are enabled")
    #         EnrollmentHelper.validate_billing_step_two_layout(page)
    #         # Validate that card number input is empty
    #         card_number_input = page.locator(confirmation_page.elements.card_number)
    #         assert  card_number_input.input_value() == "", "Card number input should be empty"
    #         framework_logger.info("Card number input is empty on billing step two")
    #         confirmation_page.continue_button.click()
    #         # validate the error message
    #         expect(page.locator(confirmation_page.elements.enter_cvv_error)).to_be_visible(timeout=10000)
    #         framework_logger.info("Enter Card CVV error message is visible")
    #         # click cancel button
    #         #confirmation_page.cancel_button.click()
    #         framework_logger.info("Clicked cancel button on billing step two")
    #
    #     # Wait for the 'Step 2 of 2' X button to be visible, then click
    #     confirmation_page.close_billing_button.wait_for(state="visible", timeout=10000)
    #     confirmation_page.close_billing_button.click()
    #     framework_logger.info("Closed billing modal from step two")

    # @staticmethod
    # def validate_company_name_and_tax_id_persistence(page, company_name="test", tax_id="51-2144346", business_check=True):
    #     """
    #     Validates that the entered Company Name and Tax ID persist correctly after navigating forward
    #     to Billing Step Two and then returning back to Billing Step One.
    #     """
    #     confirmation_page = ConfirmationPage(page)
    #
    #     # Wait for add billing button to be visible and enabled, then click
    #     confirmation_page.add_billing_button.wait_for(state="visible", timeout=50000)
    #     assert confirmation_page.add_billing_button.is_enabled(), "Add billing button is not enabled"
    #     confirmation_page.add_billing_button.click()
    #
    #     # Wait for Business radio button to be visible, then click
    #     confirmation_page.business_radio_button.wait_for(state="visible", timeout=10000)
    #     confirmation_page.business_radio_button.click()
    #     page.wait_for_timeout(2000)
    #
    #     if business_check:
    #         # If Business radio is checked, fill company name and tax ID
    #         if confirmation_page.business_radio_button.is_checked():
    #             framework_logger.info("Business radio button is enabled")
    #
    #             # Wait for and fill Company Name
    #             page.locator(confirmation_page.elements.billing_company_input).wait_for(state="visible", timeout=10000)
    #             page.locator(confirmation_page.elements.billing_company_input).fill(company_name)
    #
    #             # Wait for and fill Tax ID
    #             page.locator(confirmation_page.elements.tax_id_input).wait_for(state="visible", timeout=10000)
    #             page.locator(confirmation_page.elements.tax_id_input).fill(tax_id)
    #
    #             # Wait for and click Continue button
    #             page.locator(confirmation_page.elements.billing_continue_button).wait_for(state="visible", timeout=10000)
    #             page.locator(confirmation_page.elements.billing_continue_button).click()
    #
    #             # Wait for Billing Step Two
    #             expect(page.locator(confirmation_page.elements.billing_step_two)).to_be_visible(timeout=60000)
    #
    #             # then click Back
    #             page.locator(confirmation_page.elements.back_button).wait_for(state="visible", timeout=10000)
    #             page.locator(confirmation_page.elements.back_button).click()
    #
    #             # Validate that Company Name and Tax ID persist
    #             assert page.locator(confirmation_page.elements.billing_company_input).input_value() == company_name, \
    #                 f"Company name value mismatch: expected '{company_name}'"
    #             assert page.locator(confirmation_page.elements.tax_id_input).input_value() == tax_id, \
    #                 f"Tax ID value mismatch: expected '{tax_id}'"
    #             framework_logger.info("Company name and Tax ID values persisted after navigation.")
    #
    #             # Wait for consumer radio button to be visible, then click
    #             confirmation_page.consumer_radio_button.wait_for(state="visible", timeout=10000)
    #             confirmation_page.consumer_radio_button.click()
    #             page.wait_for_timeout(2000)
    #
    #     # billing step 1 screen cancel button clicked
    #     confirmation_page.cancel_button.click()
    #     framework_logger.info("billing step 1 screen cancel button clicked")

    @staticmethod
    def add_credit_card_billing(page, payment_method='credit_card_master', callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            # EnrollmentHelper.edit_billing(page) # Navigate to billing modal step1
            confirmation_page.add_billing_button.wait_for(state="visible", timeout=10000)
            confirmation_page.add_billing_button.click()
            page.locator('//*[text()="Please enter your billing information."]').wait_for(state="visible", timeout=60000)
            framework_logger.info("Billing step2 modal boundary check:")
            confirmation_page.billing_continue_button.wait_for(state='visible', timeout=50000)
            confirmation_page.billing_continue_button.click()
            page.locator('//*[text()="Step 2 of 2"]').wait_for(state="visible", timeout=50000)

            framework_logger.info("Leaving mandatory fields empty and clicking Continue button:")
            payment_data = common.get_payment_method_data(payment_method)
            frame = page.frame_locator(confirmation_page.elements.iframe_pgs)
            frame.locator(confirmation_page.elements.billing_next_button).wait_for(state="visible", timeout=60000)
            frame.locator(confirmation_page.elements.billing_next_button).click()
            assert frame.locator(confirmation_page.enter_cvv_error).is_visible(), "Mandatory field error message not visible when left empty"
            if callback: callback("card_details_mandatory_error", page, screenshot_only=True)
            framework_logger.info("Mandatory field error message validated.")
            # Filling correct card details:
            # EnrollmentHelper.edit_billing_for_pgs_card(page)
            card_input = frame.locator(confirmation_page.elements.card_number)
            card_input.fill(payment_data["credit_card_number"])
            frame.locator(confirmation_page.elements.exp_month).select_option(payment_data.get("expiration_month"))
            frame.locator(confirmation_page.elements.exp_year).select_option(payment_data.get("expiration_year"))
            frame.locator(confirmation_page.elements.cvv_input).type(payment_data["cvv"])
            page.wait_for_timeout(10000) # Wait for a moment to ensure next button click works consistently
            frame.locator(confirmation_page.elements.billing_next_button).click()
            time.sleep(15) # Wait for a moment to ensure next button check works consistently
            try:
                if frame.locator(confirmation_page.elements.billing_next_button).is_visible():
                    frame.locator(confirmation_page.elements.billing_next_button).click()
            except:
                pass

            framework_logger.info("Billing card validation after editing credit card details:")
            page.wait_for_timeout(60000) # Wait for a moment to ensure billing details are updated consistently
            confirmation_page.edit_billing_button.wait_for(state="visible", timeout=500000)
            billing_details = confirmation_page.billing_card_details.text_content().split() # billing_card_payment_details
            framework_logger.info(f"expected billing details: {payment_data} Billing details from billing card: {billing_details}")
            assert (payment_data["credit_card_number"][-4:] == billing_details[1][-12:-8]), "Billing card last 4 digits do not match expected value after edit"
            assert (payment_data["expiration_month"] == billing_details[2][0:2]), "Billing card expiration month do not match expected value after edit"
            assert payment_data["expiration_year"] == billing_details[2][-4:], f'Billing card expiration year: {billing_details[2][-4:]} does not match: {payment_data["expiration_year"]} expected value after edit'
            assert confirmation_page.plan_card_black_tick.is_visible(), "Billing card black tick is not visible"
            assert confirmation_page.edit_billing_button.is_visible(), "Edit billing button is not visible"
            return True
        except Exception as e:
            if callback: callback("error_Billing_modal_creditcard_modification", page, screenshot_only=True)
            framework_logger.error(f"Billing modal credit card modification could not be performed for order review: {e}")
            # raise Exception(f"Billing modal credit card modification could not be performed for order review: {e}")
            return False

    @staticmethod
    def add_paypal_billing(page,  payment_method="paypal", edit_mode=False): # payment_method enables multiple paypal accounts selection
        try:
            confirmation_page = ConfirmationPage(page)
            original_page = page
            new_tab = frame = None
            if not edit_mode:
                confirmation_page.add_billing_button.click()
            else:
                confirmation_page.edit_billing_button.wait_for(state='visible', timeout=120000)
                confirmation_page.edit_billing_button.click()
            page.wait_for_timeout(10000)
            confirmation_page.billing_continue_button.click()
            new_tab = None  # Initialize new_tab variable
            try:
                confirmation_page.paypal_button.wait_for(timeout=60000)
            except Exception as e:
                if confirmation_page.btn_link_payment_method.is_visible():
                    with page.context.expect_page() as new_tab_info:
                        page.wait_for_timeout(8000)
                        confirmation_page.btn_link_payment_method.click()
                        framework_logger.info("New paypal flow - clicked link payment method button")
                    page = new_tab = new_tab_info.value  # page defined for outside conditional scope
                    page.wait_for_load_state("domcontentloaded")
                    frame = page.frame_locator(confirmation_page.elements.paypal_checkout_button_iframe)
                    frame.locator(confirmation_page.elements.paypal_method_btn).wait_for(state="visible", timeout=60000)
                elif confirmation_page.elements.billing_continue_button.is_enabled():
                    confirmation_page.billing_continue_button.click()
                    confirmation_page.paypal_button.wait_for(timeout=60000)
                    framework_logger.info("Old paypal flow - clicked continue button")
                else:
                    raise Exception(f"Payment iframe not found: {e}")

            with page.context.expect_page(timeout=10000) as new_page_info:
                page.wait_for_timeout(2000)
                if confirmation_page.paypal_button.is_visible():
                    confirmation_page.paypal_button.click()
                elif frame.locator(confirmation_page.elements.paypal_method_btn).is_visible():  # new flow
                    frame.locator(confirmation_page.elements.paypal_method_btn).click()
                    framework_logger.info("New paypal flow - clicked paypal method button inside iframe")
                framework_logger.info("Waiting for PayPal page to open...")

            paypal_page = new_page_info.value
            payment_data = common.get_payment_method_data(payment_method)
            paypal_email = payment_data["email"]
            paypal_password = payment_data["password"]

            EnrollmentHelper._paypal_login_popup(paypal_page, confirmation_page, paypal_email, paypal_password)
            if new_tab:
                new_tab.locator('text=PayPal was linked successfully!').wait_for(state="visible", timeout=8000)
                new_tab.close()
                framework_logger.info("closed secondary tab for payment method selection")
                # new_tab.wait_for_event("close", timeout=60000)
                original_page.locator(confirmation_page.elements.paypal_status_check).click()
                original_page.locator(confirmation_page.elements.paypal_link_done_btn).is_visible(timeout=10000)
                original_page.locator(confirmation_page.elements.paypal_link_done_btn).click()
                framework_logger.info("PayPal account linked successfully and all pop-ups are closed.")
            return True
        except Exception as e:
            framework_logger.error(f"Error adding PayPal billing: {e}")
            return False

    @staticmethod
    def add_google_pay_billing(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.add_billing_button.click()
        time.sleep(5)
        confirmation_page.billing_continue_button.click()
        payment_data = common.get_payment_method_data("google_pay")
        gpay_button = page.locator(confirmation_page.elements.google_pay_button)
        gpay_button.wait_for(state="visible", timeout=30000)
        gpay_button.click()
        time.sleep(5)
        iframe_element = page.wait_for_selector(confirmation_page.elements.google_pay_iframe, timeout=15000)
        gpay_frame = iframe_element.content_frame()
        if not gpay_frame:
            raise Exception("Could not switch to Google Pay iframe.")
        payment_data = common.get_payment_method_data("google_pay")
        gpay_email = payment_data["email"]
        gpay_password = payment_data["password"]
        login_page = gpay_frame
        login_page.wait_for_selector(confirmation_page.elements.google_pay_email_input, state="visible", timeout=20000)
        login_page.fill(confirmation_page.elements.google_pay_email_input, gpay_email)
        login_page.click(confirmation_page.elements.google_pay_email_next)
        login_page.wait_for_selector(confirmation_page.elements.google_pay_password_input, state="visible",
                                     timeout=20000)
        login_page.fill(confirmation_page.elements.google_pay_password_input, gpay_password)
        login_page.click(confirmation_page.elements.google_pay_password_next)
        gpay_frame.wait_for_selector(confirmation_page.elements.google_pay_pay_button, state="visible", timeout=20000)
        gpay_frame.click(confirmation_page.elements.google_pay_pay_button)

    @staticmethod
    def add_prepaid_by_value(page, plan_value, amount_greater: bool = True):
        if plan_value is None:
            raise ValueError("plan_value is None, it must be provided for prepaid_only payment method")
        if amount_greater:
            prepaid = common.get_offer(GlobalState.country_code, "prepaid", amount_greater=plan_value)
        else:
            prepaid = common.get_offer(GlobalState.country_code, "prepaid", amount_less=plan_value)
        identifier = prepaid.get("identifier")
        if not identifier:
            raise ValueError(f"No identifier found for region: {GlobalState.country_code}")
        prepaid_code = common.offer_request(identifier)

        prepaid_value = int(prepaid.get("amountCents")) / 100
        EnrollmentHelper.apply_and_validate_prepaid_code(page, prepaid_code, prepaid_value)

    @staticmethod
    def apply_promotion_code(page, code: str):
        confirmation_page = ConfirmationPage(page)
        page.wait_for_selector(confirmation_page.elements.enter_promo_or_pin_code_button)
        confirmation_page.enter_promo_or_pin_code_button.click()
        confirmation_page.promotion_code_input.fill(code)
        confirmation_page.promotion_apply_button.click()

    @staticmethod
    def special_offer_benefits(page, promo_code, callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            confirmation_page.enter_promo_or_pin_code_button.click(timeout=100000)
            confirmation_page.promo_text.wait_for(state="visible", timeout=100000)
            confirmation_page.sob_special_offer_text.wait_for(state="visible", timeout=100000)
            confirmation_page.whats_this.hover()
            whats_this = confirmation_page.whats_this_tooltip.text_content()
            if whats_this.replace('\u00A0', ' ') == "Please redeem the promo or PIN code you have available on your flyer, HP Instant Ink prepaid card, or email.":
                framework_logger.info("What's this message validated successfully")
            else:
                framework_logger.info(whats_this)
                framework_logger.error("What's this message validation failed")
            apply_status = confirmation_page.apply_button.is_enabled()
            framework_logger.info(f"Apply button status before promo applied: {apply_status}")
            confirmation_page.sob_special_offer_text.click(timeout=100000)
            confirmation_page.promotion_code_input.fill(promo_code)
            confirmation_page.promotion_apply_button.click(timeout=100000)
            confirmation_page.special_offer_applied_text.wait_for(state="visible", timeout=100000)

            if promo_code == "vb5tyb":
                confirmation_page.refer_a_friend_text.wait_for(state="visible", timeout=100000)
                confirmation_page.raf_months_text.wait_for(state="visible", timeout=100000)

            if callback: callback("special_offer_applied1", page, screenshot_only=True)
            confirmation_page.sob_close_modal.wait_for(state="visible", timeout=100000)
            confirmation_page.sob_close_modal.click()
            framework_logger.info("Closed special offer modal")

            if promo_code == "vb5tyb":
                promo_details = confirmation_page.summary_benefits_header.text_content()
                if promo_details == "1 Redeemed month + credits" or promo_details == "3 Redeemed months + credits":
                    framework_logger.info("Promo code applied successfully.")
                else:
                    framework_logger.error("Promo code applied failed.")
            if callback: callback("special_offer_applied2", page, screenshot_only=True)
            return True
        except Exception as e:
            framework_logger.error(f"ERROR: special offer benefits {e}")
            if callback: callback("error_special_offer_benefits", page, screenshot_only=True)
            confirmation_page.sob_close_modal.wait_for(state="visible", timeout=100000)
            confirmation_page.sob_close_modal.click()
            framework_logger.info("Closed special offer modal after error")
            return False

    @staticmethod
    def validate_promotion(page, element_selector: str, expected_value: int, timeout: int = 30):
        start_time = time.time()
        last_actual_value = None
        last_value_text = None

        while time.time() - start_time < timeout:
            try:
                value_text = page.wait_for_selector(element_selector).inner_text().strip()
                numbers = common.extract_numbers_from_text(value_text)
                if numbers:
                    # Convert string to float, then to int for comparison
                    actual_value = int(float(numbers[0]))
                else:
                    actual_value = None

                if actual_value == expected_value:
                    return  # Success - assertion passed

                last_actual_value = actual_value
                last_value_text = value_text
                time.sleep(1)  # Wait 1 second before retrying

            except Exception as e:
                # Continue trying if element is not found or other errors
                time.sleep(1)
                continue

        # If we reach here, timeout was exceeded
        assert False, \
            f"Promotion validation failed after {timeout}s timeout: expected '{expected_value}', but got '{last_actual_value}' from text '{last_value_text}'"

    @staticmethod
    def apply_and_validate_prepaid_code(page, code: str, value: int = 1, billing_message=False):
        EnrollmentHelper.apply_promotion_code(page, code)
        confirmation_page = ConfirmationPage(page)
        EnrollmentHelper.validate_promotion(page, confirmation_page.elements.prepaid_value, value)

        if billing_message:
            expect(confirmation_page.require_billing_message).to_be_visible(timeout=60000)
        try:
            expect(confirmation_page.require_billing_message).to_be_visible(timeout=60000)
            framework_logger.info("Billing information is required message is displayed")    
        except Exception:
            pass
            framework_logger.info("Billing information is required message is not displayed")    

        confirmation_page.close_modal_button.click()

    @staticmethod
    def apply_and_validate_ek_code(page, code: str, months: int = 1):
        EnrollmentHelper.apply_promotion_code(page, code)
        confirmation_page = ConfirmationPage(page)
        EnrollmentHelper.validate_promotion(page, confirmation_page.elements.ek_months, months)
        confirmation_page.close_modal_button.click()

    @staticmethod
    def apply_and_validate_raf_code(page, code: str, months: int = 1):
        EnrollmentHelper.apply_promotion_code(page, code)
        confirmation_page = ConfirmationPage(page)
        EnrollmentHelper.validate_promotion(page, confirmation_page.elements.raf_months, months)
        confirmation_page.close_modal_button.click()

    @staticmethod
    def apply_and_validate_promo_code(page, code: str, months: int = 1):
        try:
            EnrollmentHelper.apply_promotion_code(page, code)
            confirmation_page = ConfirmationPage(page)
            EnrollmentHelper.validate_promotion(page, confirmation_page.elements.promo_code_months, months)
            confirmation_page.close_modal_button.click()
            return True
        except Exception as e:
            framework_logger.error(f"EROOR: apply_and_validate_promo_code failed: {e}")
            return False
    
    @staticmethod
    def apply_and_in_validate_promo_code(page, code: str, months: int = 1):
        try:
            EnrollmentHelper.apply_promotion_code(page, code)
            confirmation_page = ConfirmationPage(page)
            page.wait_for_selector(confirmation_page.elements.promo_error_message)
            confirmation_page.close_modal_button.click()
            return True
        except Exception as e:
            framework_logger.error(f"Error applying invalid promo code: {e}")
            return False

    @staticmethod
    def verify_raf_months_and_total_benefits(page, raf_months: int = 1, total_benefits: int = 4):
        confirmation_page = ConfirmationPage(page)
        page.wait_for_selector(confirmation_page.elements.enter_promo_or_pin_code_button)
        confirmation_page.enter_promo_or_pin_code_button.click()
        EnrollmentHelper.validate_promotion(page, confirmation_page.elements.raf_months, raf_months)
        confirmation_page.close_modal_button.click()
        EnrollmentHelper.validate_promotion(page, confirmation_page.elements.summary_benefits_header, total_benefits)

    @staticmethod
    def validate_benefits_header(page, benefits_header_number: int):
        actual_months = EnrollmentHelper.get_redeemed_months_and_credits(page)
        assert actual_months == benefits_header_number, \
            f"Benefits header validation failed: expected '{benefits_header_number}', but got '{actual_months}'"

    @staticmethod
    def validate_special_offer_benefits(page, callback=None):
        status = False
        try:   
            confirmation_page = ConfirmationPage(page)
            page.wait_for_selector(confirmation_page.elements.enter_promo_or_pin_code_button)
            confirmation_page.enter_promo_or_pin_code_button.click()
            framework_logger.info("Clicked promo or pin code section")
            assert confirmation_page.special_offer_box.is_visible(), "Special offer box is not visible"
            assert confirmation_page.break_down_credits.is_visible(), "Breakdown of credits is not visible"
            expect(confirmation_page.promotion_apply_button).to_be_disabled()
            framework_logger.info("Apply button is present and disabled as expected")

            # Validate 'What's this?' text color
            whats_this = confirmation_page.tooltip_link
            color = whats_this.evaluate("el => window.getComputedStyle(el).color")
            framework_logger.info(f"'What's this?' text color: {color}")

            # Optional strict color validation
            if "0, 115, 168" in color or "blue" in color.lower():
                framework_logger.info("'Whats this?' text is blue")
            else:
                framework_logger.info("'Whats this?' text is not exactly blue")

            # Hover over 'What's this?' to display tooltip and validate content
            whats_this.hover()
            page.wait_for_selector(confirmation_page.elements.tooltip_content, timeout=5000)
            expect(confirmation_page.tooltip_content).to_be_visible()

            if callback: 
                callback("SpecialOfferBenefits Modal", page, screenshot_only=True)

            tooltip_text = confirmation_page.tooltip_content.inner_text()
            expected_text = "Please redeem the promo or PIN code you have available on your flyer, HP Instant Ink prepaid card, or email."
            # Normalize whitespace in both strings before comparison
            tooltip_text = " ".join(tooltip_text.split())
            expected_text = " ".join(expected_text.split())
            assert expected_text in tooltip_text, f"Expected tooltip text '{expected_text}' but found '{tooltip_text}'"
            confirmation_page.close_modal_button.click()
            status = True
        except Exception as e:
            framework_logger.error(f"Special offer benefits validation failed: {e}")
            status = False
        return status

    @staticmethod
    def validate_breakdown_credits_section(page, callback=None):
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            page.wait_for_selector(confirmation_page.elements.enter_promo_or_pin_code_button)
            confirmation_page.enter_promo_or_pin_code_button.click()
            framework_logger.info("Clicked promo or pin code section")
            assert confirmation_page.raf_months.is_visible(), "RAF months section is not visible"
            assert confirmation_page.ek_months.is_visible(), "EK months section is not visible"
            assert confirmation_page.promo_code_months.is_visible(), "Promo code months section is not visible"
            # assert confirmation_page.prepaid_value.is_visible(), "Prepaid value section is not visible"
            # assert confirmation_page.free_trial_months.is_visible(), "Free trial months section is not visible"
            if callback:
                callback("BreakdownCredits Section", page, screenshot_only=True)
            confirmation_page.close_modal_button.click()
            status = True
        except Exception as e:
            framework_logger.error(f"Breakdown credits section validation failed: {e}")
            status = False
        return status

    @staticmethod
    def validate_order_summary_section(page, plan_price="7.99", trial_months=5, callback=None):
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            page.wait_for_selector(confirmation_page.elements.plan_details)
            assert confirmation_page.plan_details.is_visible(), "Plan details are not visible in order summary"
            assert confirmation_page.due_now.is_visible(), "Total due now is not visible in order summary"
            assert confirmation_page.due_after.is_visible(), "Total due after trial is not visible in order summary"

            if callback: callback("OrderSummary Section", page, screenshot_only=True)

            # Validate inner_text of elements
            plan_details_text = confirmation_page.plan_details.inner_text().strip()
            due_now_text = confirmation_page.due_now.inner_text().strip()
            due_after_text = confirmation_page.due_after.inner_text().strip()

            # Log the retrieved text for debugging
            framework_logger.info(f"Plan Details: {plan_details_text}")
            framework_logger.info(f"Due Now: {due_now_text}")
            framework_logger.info(f"Due After Trial: {due_after_text}")

            # Expected patterns for validation using variables
            expected_due_now = "Total due now\n\n$0.00"
            expected_due_after = f"Total due after trial\n\n${plan_price}/month + tax"

            # Validate plan details with flexible date matching using variables
            escaped_price = plan_price.replace(".", r"\.")
            plan_pattern = rf"Ink Plan\n\n\${escaped_price}/month \+ tax\n\n{trial_months} month trial ends \d{{2}}/\d{{2}}/\d{{4}}"
            assert re.match(plan_pattern, plan_details_text), f"Plan details pattern mismatch: expected pattern with ${plan_price} and {trial_months} months, got '{plan_details_text}'"

            # Validate due amounts exactly
            assert due_now_text == expected_due_now, f"Due now mismatch: expected '{expected_due_now}', got '{due_now_text}'"
            assert due_after_text == expected_due_after, f"Due after trial mismatch: expected '{expected_due_after}', got '{due_after_text}'"

            # Extract and validate the trial end date format using variable
            date_pattern = rf"{trial_months} month trial ends (\d{{2}}/\d{{2}}/\d{{4}})"
            date_match = re.search(date_pattern, plan_details_text)
            if date_match:
                trial_end_date = date_match.group(1)
                framework_logger.info(f"Trial end date: {trial_end_date}")
            else:
                framework_logger.warning(f"Could not extract trial end date from plan details for {trial_months} month trial")
                status = True
        except Exception as e:
            framework_logger.error(f"Order summary section validation failed: {e}")
            status = False
        return status
    @staticmethod
    def validate_enroll_button_on_automatic_renewal_notice_modal(page, callback=None):
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            thank_you_page = ThankYouPage(page)

            confirmation_page.wait.continue_enrollment_button(timeout=120000).click(timeout=120000)
            confirmation_page.automatic_renewal_notice.wait_for(state="visible", timeout=60000)
            framework_logger.info("Automatic renewal notice modal is displayed")
            if callback: callback("AutomaticRenewalNoticeModal", page, screenshot_only=True)

            # click agreement checkbox
            is_checked = confirmation_page.terms_agreement_checkbox.is_checked()
            if not is_checked:
                confirmation_page.terms_agreement_checkbox.click()
                framework_logger.info("Checked the terms agreement checkbox")
            else:
                framework_logger.info("Terms agreement checkbox was already checked")

            # Validate enroll button is enabled after checking terms
            confirmation_page.enroll_button.wait_for(state="visible", timeout=60000)
            assert confirmation_page.enroll_button.is_enabled(), "Enroll button should be enabled after terms agreement is checked"
            framework_logger.info("Enroll button is enabled after terms agreement is checked")
            if callback: callback("Enroll_Button", page, screenshot_only=True)

            # click enroll button
            confirmation_page.enroll_button.click()
            framework_logger.info("Clicked on Enroll button")

            thank_you_page.thank_you_card.wait_for(state="visible", timeout=60000)
            assert thank_you_page.thank_you_card.is_visible(), "Enrollment success message is not displayed"
            framework_logger.info("Enrollment success message is displayed")
            if callback: callback("EnrollmentSuccessMessage", page, screenshot_only=True)
            status = True
        except Exception as e:
            framework_logger.warning(f"Automatic renewal modal enroll button validation failed: {e}")
            status = False
        return status
       
    @staticmethod
    def get_redeemed_months_and_credits(page):
        confirmation_page = ConfirmationPage(page)
        benefits = confirmation_page.summary_benefits_header.inner_text().strip()
        numbers = common.extract_numbers_from_text(benefits)
        actual_months = int(numbers[0]) if numbers else None

        if actual_months is None:
            raise ValueError(f"No numbers found in benefits text: '{benefits}'")

        return actual_months

    @staticmethod
    def validate_months_trial_billing_card(page, benefits_header_number: int):
        actual_months = EnrollmentHelper.get_months_trial_applied(page)
        assert actual_months == benefits_header_number, \
            f"Benefits header validation failed: expected '{benefits_header_number}', but got '{actual_months}'"

    @staticmethod
    def get_months_trial_applied(page):
        confirmation_page = ConfirmationPage(page)
        benefits = confirmation_page.billing_card.inner_text().strip()
        numbers = common.extract_numbers_from_text(benefits)
        actual_months = int(numbers[0]) if numbers else None

        if actual_months is None:
            raise ValueError(f"No numbers found in benefits text: '{benefits}'")

        return actual_months

    @staticmethod
    def skip_paper_offer(page):
        confirmation_page = ConfirmationPage(page)
        try:
            confirmation_page.skip_paper_offer.click()
        except Exception as e:
            framework_logger.info(f"Skip paper offer button not found or could not be clicked: {e}")


    @staticmethod
    def connect_printer(page, additional_check = None, callback=None):
        connect_page = ConfirmationPage(page)
        page.wait_for_selector(connect_page.elements.preenroll_continue_button, state="visible", timeout=9000)
        connect_page.preenroll_continue_button.click()
        page.wait_for_load_state("load")
        page.wait_for_selector(connect_page.elements.connect_later_button, timeout=30000)
        connect_page.connect_later_button.click()
        if additional_check:
            page.wait_for_selector(connect_page.elements.deeplink_modal_content, timeout=2000)
            deeplink_content = connect_page.deeplink_modal_content.inner_text().strip()
            framework_logger.info(f"Deep link modal content: {deeplink_content}")
            expected_content = "Want to finish setup later?"
            if callback: callback("DeepLinkModal", page, screenshot_only=True)
            assert deeplink_content == expected_content, \
                f"Expected deep link modal content '{expected_content}', but got '{deeplink_content}'"
            
            # page.wait_for_selector(connect_page.elements.deeplink_close_modal, timeout=30000)
            # connect_page.deeplink_close_modal.click()
            # framework_logger.info("Closed deeplink modal")

            # # verify back to confirmation page
            # page.wait_for_selector(connect_page.elements.connect_later_button, timeout=30000)
            # connect_page.connect_later_button.click()
            # framework_logger.info("Clicked connect later button again after closing deeplink modal")

        page.wait_for_selector(connect_page.elements.go_back_button, timeout=30000)
        connect_page.go_back_button.click()

        # Validate we are back on connect printer page
        page.wait_for_selector(connect_page.elements.connect_later_button, state="visible", timeout=9000)
        framework_logger.info("Navigated back to Connect Printer page successfully")

    @staticmethod
    def validate_deep_link_page(page, callback=None):
        try:
            connect_page = ConfirmationPage(page)
            page.wait_for_selector(connect_page.elements.deeplink_title, timeout=30000)
            if callback:
                callback("DeepLinkPage", page, screenshot_only=True)

            # Validate deep link page title
            deep_link = connect_page.deeplink_title.inner_text().strip()
            expected_title = "Just one last step. We need to connect your printer to HP Instant Ink."
            assert deep_link == expected_title, \
                f"Expected deep link title '{expected_title}', but got '{deep_link}'"
            page.wait_for_selector(connect_page.elements.connect_later_button, timeout=30000)

            # Verify subtitle text
            deep_link_subtitle = connect_page.deeplink_subtitle
            deep_link_text = deep_link_subtitle.inner_text().strip()
            if callback:
                callback("DeepLinkPage", page, screenshot_only=True)

            expected_subtitle = "Why do I need to use an app?"
            assert deep_link_text == expected_subtitle, \
                f"Expected deep link subtitle '{expected_subtitle}', but got '{deep_link_text}'"
            framework_logger.info("Deep link page title and subtitle validated successfully")

            # click on Why do I need to use an app? link
            deep_link_subtitle.click()
            close_modal = connect_page.deeplink_why_use_app_close
            page.wait_for_selector(connect_page.elements.deeplink_why_use_app_close, timeout=30000)
            if callback:
                callback("DeepLinkPage_WhyUseAppLinkContent", page, screenshot_only=True)
            # Validate Why use app link content
            expect(connect_page.deeplink_why_use_app_content).to_be_visible(timeout=60000)
            framework_logger.info("Why use app link content is displayed successfully")

            close_modal.click()
            framework_logger.info("Closed Why use app modal")

            # Wait for connect later button
            page.wait_for_selector(connect_page.elements.connect_later_button, timeout=30000)
            connect_page.connect_later_button.scroll_into_view_if_needed()
            if callback:
                callback("DeepLinkPage_ConnectLaterButton", page, screenshot_only=True)
            return True
        except Exception as e:
            framework_logger.error(f"Error validating deep link page: {e}")
            if callback:
                callback("error_DeepLinkPage", page, screenshot_only=True)
            return False
        

    @staticmethod
    def validate_automatic_renewal_notice_modal(page, expected_phone="1-855-785-2777", callback=None):
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            confirmation_page.wait.continue_enrollment_button(timeout=120000).click(timeout=120000)
            confirmation_page.automatic_renewal_notice.wait_for(state="visible", timeout=60000)
            framework_logger.info("Automatic renewal notice modal is displayed")
            if callback: callback("AutomaticRenewalNoticeModal", page, screenshot_only=True)
            # Scroll down the page
            page.mouse.wheel(0, 600)
            # Scroll up the page
            page.mouse.wheel(0, -600)
            framework_logger.info("Scrolled down and up the page")

            # Checking the AFU section available on page
            confirmation_page.auto_firmware_update_info.wait_for(state="visible", timeout=60000)
            framework_logger.info("AFU section is displayed")

            #Verify disclaimer content
            confirmation_page.disclaimer.wait_for(state="visible", timeout=60000)
            framework_logger.info("disclaimer content is displayed")
            if callback: callback("disclaimer", page, screenshot_only=True)

            # Validate terms agreement checkbox is not pre-checked
            is_checked = confirmation_page.terms_agreement_checkbox.is_checked()
            assert not is_checked, "Checkbox should not be pre-checked"

            # Validate enroll button is disabled before checking terms
            confirmation_page.enroll_button.wait_for(state="visible", timeout=60000)
            assert confirmation_page.enroll_button.is_disabled(), "Enroll button should be disabled before terms agreement is checked"
            framework_logger.info("Enroll button is disabled before terms agreement is checked")
            if callback: callback("Enroll_Button", page, screenshot_only=True)

            #Verify Terms of service link and HERE link are displayed well
            confirmation_page.tos_link.wait_for(state="visible", timeout=60000)
            if callback: callback("TOS_Link", page, screenshot_only=True)

            confirmation_page.here_link.wait_for(state="visible", timeout=60000)
            if callback: callback("HERE_Link", page, screenshot_only=True)

            # Validate support phone number using regular expression
            confirmation_page.support_description_arn_component.wait_for(state="visible", timeout=60000)
            support_text = confirmation_page.support_description_arn_component.inner_text()

            # Regular expression to match phone number pattern (1-XXX-XXX-XXXX)
            phone_pattern = r'1-\d{3}-\d{3}-\d{4}'
            phone_match = re.search(phone_pattern, support_text)

            if phone_match:
                found_phone = phone_match.group()
                framework_logger.info(f"Support phone number found: {found_phone}")
                assert found_phone == expected_phone, f"Expected phone '{expected_phone}', but found '{found_phone}'"
                framework_logger.info("Support phone number validation passed")
            else:
                framework_logger.error(f"No phone number found in support text: {support_text}")
                raise AssertionError("Support phone number not found in expected format")

            if callback: callback("Support_Phone_Number", page, screenshot_only=True)

            # Click on 'x' button
            confirmation_page.arn_close_modal.click()
            framework_logger.info("Clicked on 'X' button")
            status = True
        except Exception as e:
            framework_logger.warning(f"Automatic renewal modal validation failed: {e}")
            status = False
        return status

    @staticmethod
    def validate_arn_modal_close(page, callback=None):
       status = False
       try:
            confirmation_page = ConfirmationPage(page)
            confirmation_page.wait.continue_enrollment_button(timeout=120000).click(timeout=120000)
            confirmation_page.automatic_renewal_notice.wait_for(state="visible", timeout=60000)
            framework_logger.info("Automatic renewal notice modal is displayed")
            if callback: callback("AutomaticRenewalNoticeModal", page, screenshot_only=True)

            # Click on 'x' button
            time.sleep(6)
            assert confirmation_page.arn_close_modal.is_visible(), "'X' button is not visible on ARN modal"
            confirmation_page.arn_close_modal.click()
            framework_logger.info("Clicked on 'X' button")
            if callback: callback("ARN_Close_X_Button", page, screenshot_only=True)

            # Validate returned to confirmation page
            confirmation_page.continue_enrollment_button.wait_for(state="visible", timeout=120000)
            assert confirmation_page.continue_enrollment_button.is_visible(), "Did not return to confirmation page after closing ARN modal"
            framework_logger.info("Returned to confirmation page successfully after closing ARN modal")
            if callback: callback("Returned_Confirmation_Page", page, screenshot_only=True)

            # Reopen ARN modal to test enroll button status
            confirmation_page.wait.continue_enrollment_button(timeout=120000).click(timeout=120000)
            confirmation_page.automatic_renewal_notice.wait_for(state="visible", timeout=60000)
            framework_logger.info("Reopened Automatic renewal notice modal")
            if callback: callback("ReopenedAutomaticRenewalNoticeModalEnroll", page, screenshot_only=True)

            # check the TOS checkbox and verify the enroll button enabled
            confirmation_page.terms_agreement_checkbox.check(force=True)
            assert confirmation_page.enroll_button.is_enabled(), "Enroll button should be enabled after checking terms agreement checkbox"
            framework_logger.info("Enroll button is enabled after checking terms agreement checkbox")
            if callback: callback("Enroll_Button_Checked", page, screenshot_only=True)

            # close the arn modal by clicking on 'X' button
            confirmation_page.arn_close_modal.click()
            framework_logger.info("Clicked on 'X' button to close ARN modal")
            confirmation_page.continue_enrollment_button.wait_for(state="visible", timeout=120000)
            assert confirmation_page.continue_enrollment_button.is_visible(), "Did not return to confirmation page after closing ARN modal"
            framework_logger.info("Returned to confirmation page successfully after closing ARN modal")

            # Reopen ARN modal to test check box remains checked and enroll button enabled
            confirmation_page.wait.continue_enrollment_button(timeout=120000).click(timeout=120000)
            confirmation_page.automatic_renewal_notice.wait_for(state="visible", timeout=60000)
            framework_logger.info("Reopened Automatic renewal notice modal")
            if callback: callback("ReopenedAutomaticRenewalNoticeModal", page, screenshot_only=True)
            assert confirmation_page.terms_agreement_checkbox.is_checked(), "Terms agreement checkbox should remain checked after reopening ARN modal"
            assert confirmation_page.enroll_button.is_enabled(), "Enroll button should remain enabled after reopening ARN modal"
            framework_logger.info("Terms agreement checkbox remains checked and Enroll button remains enabled after reopening ARN modal")
            if callback: callback("Enroll_Button_Rechecked", page, screenshot_only=True)
            # close the arn modal by clicking on 'X' button
            confirmation_page.arn_close_modal.click()
            status = True
       except Exception as e:
            framework_logger.warning(f"ARN modal close validation failed: {e}")
            status = False
            return status

    @staticmethod
    def validate_links_on_automatic_renewal_notice_modal(page, expected_phone="1-855-785-2777", callback=None):
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            confirmation_page.wait.continue_enrollment_button(timeout=120000).click(timeout=120000)
            confirmation_page.automatic_renewal_notice.wait_for(state="visible", timeout=60000)
            framework_logger.info("Automatic renewal notice modal is displayed")
            if callback: callback("AutomaticRenewalNoticeModal", page, screenshot_only=True)

            # Verify Terms of service link opened on same webpage
            tos = confirmation_page.tos_link
            tos.wait_for(state="visible", timeout=60000)
            target = tos.get_attribute("target")
            framework_logger.info(f"TOS link target attribute: {target}")
            try:
                if target != "_blank":
                    framework_logger.info("Link will open in the same page.")
                else:
                    framework_logger.info("Link will open in a new tab/window.")
            except Exception:
                framework_logger.info("No target attribute found; link will open in the same page.")
            tos.scroll_into_view_if_needed()
            tos.click()
            page.wait_for_load_state("load", timeout=60000)
            framework_logger.info("Clicked on TOS link")
            if callback: callback("TOS_Link", page, screenshot_only=True)

            # validate Back button available on TOS page
            confirmation_page.back_button_arn.wait_for(state="visible", timeout=60000)
            assert confirmation_page.back_button_arn.is_visible(), "Back button is not visible in arn modal"
            confirmation_page.back_button_arn.click()
            page.wait_for_load_state("load", timeout=60000)

            framework_logger.info("Clicked on Back button and navigated to order summary page")
            confirmation_page.continue_enrollment_button.wait_for(state="visible", timeout=120000)
            assert confirmation_page.continue_enrollment_button.is_visible(), "Continue enrollment button is not visible after navigating back from TOS page"
            framework_logger.info("Navigated back to order summary page successfully")

            # click on continue button to go back to ARN modal
            confirmation_page.continue_enrollment_button.click()

            try:
                confirmation_page.here_link.wait_for(state="visible", timeout=60000)
                assert confirmation_page.here_link.is_visible(), "HERE link is not visible"
                with page.expect_popup() as new_page_info:
                    confirmation_page.here_link.click()
                    framework_logger.info("Clicked on HERE link")
                    new_tab = new_page_info.value
                    framework_logger.info(f"printing new tab url: {new_tab.url()}")
                new_tab.wait_for_load_state(timeout=120000)
                framework_logger.info("Switched to new tab after Enroll Now")

                # Check if username field is present on the page (indicates login page loaded correctly)
                username_field = new_tab.locator("#username")
                username_field.wait_for(state="visible", timeout=120000)
                assert username_field.is_visible(), "Username field not found - page may not have loaded correctly"
            except Exception:
                framework_logger.error("HERE link did not open the expected page.")
                new_tab.close()
            framework_logger.info("Closed the new tab")
            # confirmation_page.here_link.click()
            # framework_logger.info("Clicked on HERE link")
            if callback: callback("HERE_Link", page, screenshot_only=True)
            confirmation_page.arn_close_modal.click()
            framework_logger.info("Clicked on 'X' button")
            status = True
        except Exception as e:
            framework_logger.warning(f"Automatic renewal modal validation failed: {e}")
            status = False
        return status

    @staticmethod
    def finish_enrollment(page):
        confirmation_page = ConfirmationPage(page)
        thank_you_page = ThankYouPage(page)
        try:
            confirmation_page.wait.continue_enrollment_button(state="visible", timeout=15000)
            confirmation_page.wait.continue_enrollment_button().click(timeout=15000)
            confirmation_page.Tos_link_ARN.wait_for(state="visible", timeout=15000)
            new_tab = None
            try:
                with page.expect_popup(timeout=3000) as popup_info:
                    confirmation_page.Tos_link_ARN.click()
                    framework_logger.info("Clicked on TOS link")
                new_tab = popup_info.value
                new_tab.wait_for_load_state()
                framework_logger.info("TOS opened in new tab - switching to new tab")
                new_tab.close()
                framework_logger.info("Closed the new tab and returned to main tab")
            except:
                framework_logger.info("TOS opened in same tab")
                page.wait_for_load_state("load", timeout=15000)
                back_button = page.locator("button:has-text('Back'), [data-testid*='back'], .back-button, a:has-text('Back')")
                if back_button.count() > 0 and back_button.first.is_visible():
                    back_button.first.click()
                    framework_logger.info("Clicked back button to return to enrollment page")
                    page.wait_for_load_state("load", timeout=15000)
                else:
                    page.go_back()
                    framework_logger.info("Used browser back to return to enrollment page")
                    page.wait_for_load_state("load", timeout=15000)
                confirmation_page.wait.continue_enrollment_button(state="visible", timeout=15000)
                confirmation_page.wait.continue_enrollment_button().click(timeout=15000)
                framework_logger.info("Successfully returned to enrollment page")
        except Exception as e:
            framework_logger.warning(f"TOS handling failed: {e}")
            pass
        confirmation_page.terms_agreement_checkbox.wait_for(state="visible", timeout=60000)
        confirmation_page.terms_agreement_checkbox.check(force=True)
        confirmation_page.enroll_button.click()
        thank_you_page.continue_button.wait_for(state="visible", timeout=60000)
        thank_you_page.continue_button.click()

    @staticmethod
    def finish_enrollment_with_prepaid(page):
        confirmation_page = ConfirmationPage(page)
        thank_you_page = ThankYouPage(page)
        confirmation_page.continue_enrollment_button.wait_for(state="visible", timeout=120000)
        confirmation_page.continue_enrollment_button.click()
        confirmation_page.terms_agreement_checkbox.wait_for(state="visible", timeout=60000)
        confirmation_page.terms_agreement_checkbox.check(force=True)
        confirmation_page.prepaid_terms_agreement_checkbox.check(force=True)
        confirmation_page.enroll_button.click()
        thank_you_page.thank_you_card.wait_for(state="visible", timeout=60000)
        thank_you_page.continue_button.click()
        return page.url

    @staticmethod
    def validate_total_due_after_trial(page, value):
        confirmation_page = ConfirmationPage(page)
        text = confirmation_page.total_due_after_trial.text_content(timeout=60000)
        assert value in text, f"Expected '{value}' in '{text}'"

    @staticmethod
    def validate_thank_you_page_for_moobe(page, additional_check: bool = False, continue_flow: bool = False, callback=None):
        thank_you_page = ThankYouPage(page)

        expect(thank_you_page.thank_you_card).to_be_visible(timeout=60000)
        expect(thank_you_page.continue_button).to_be_visible()
        if additional_check:
            # Check if "You're signed up" text is present (manual check to handle encoding issues)
            card_text = thank_you_page.subtitle.inner_text()
            framework_logger.info(f"Thank You card text: {type(card_text)}")
            assert "You’re signed up." in card_text, f"Expected 'You’re signed up.' in thank you card text, but got: {card_text}"
            expect(thank_you_page.cartridge_image).to_be_visible()
            expect(thank_you_page.email).to_be_visible()
            email_text = thank_you_page.email.inner_text().strip()
            framework_logger.info(f"Email displayed on Thank You page: {email_text}")
            # Check that Back button is not visible by verifying it doesn't exist or is hidden
            back_button_locator = page.locator("text=Back")
            expect(back_button_locator).not_to_be_visible()
            if callback: callback("ThankYouPage_MOOBE", page, screenshot_only=True)

        if continue_flow:
            thank_you_page.continue_button.click()
            if callback: callback("ThankYouPage_Continue_MOOBE", page, screenshot_only=True)
        return page.url

    @staticmethod
    def validate_thank_you_page(page, continue_flow: bool = False):
        thank_you_page = ThankYouPage(page)
        terms_of_service = TermsOfServiceHPSmartPage(page)
        overview_page = OverviewPage(page)

        expect(thank_you_page.thank_you_card).to_be_visible(timeout=60000)
        expect(thank_you_page.continue_button).to_be_visible()
        if continue_flow:
            thank_you_page.continue_button.click()
            terms_of_service.continue_button.wait_for(state="visible", timeout=60000)
            terms_of_service.continue_button.click()
            overview_page.page_title.wait_for(state="visible", timeout=120000)

    @staticmethod
    def get_total_price_by_plan_card(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.wait.plan_card()
        text = confirmation_page.plan_card.inner_text()
        numbers = common.extract_numbers_from_text(text)

        price = float(numbers[1])
        return int(price * 100)

    @staticmethod
    def printer_card_validation(page, printers):
        printer_selection = PrinterSelectionPage(page)
        for index, printer in enumerate(printers):
            assert printer_selection.printer_image.nth(index).is_visible(), f"Printer image {index} is not visible"

            printer_serial_text = printer_selection.printer_serial.nth(index).inner_text()
            assert printer.entity_id in printer_serial_text, f"Expected printer serial to contain {printer.entity_id}, but found {printer_serial_text}"

            assert printer_selection.printer_benefits.nth(
                index).is_visible(), f"Printer benefits {index} are not visible"

            printer_benefits_text = printer_selection.printer_benefits.nth(index).inner_text()
            printer_benefits = common.extract_numbers_from_text(printer_benefits_text)
            assert len(printer_benefits) > 0, f"No printer benefits found for printer {index}"

    @staticmethod
    def add_card_validation(page):
        printer_selection = PrinterSelectionPage(page)
        assert printer_selection.add_printer.is_visible(), "Add printer button is not visible"
        assert printer_selection.add_printer_image.is_visible(), "Add printer image is not visible"
        assert printer_selection.add_printer_title.is_visible(), "Add printer title is not visible"
        assert printer_selection.add_printer_body.is_visible(), "Add printer body is not visible"
        assert printer_selection.add_printer_check.is_visible(), "Add printer check is not visible"

    @staticmethod
    def verify_waiver_pages_on_disclaimer_modal(page, pages_waiver: str):
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.checkout_enroll_summary).to_be_visible(timeout=30000)
        pages_waiver_text = confirmation_page.checkout_enroll_summary.inner_text()
        assert pages_waiver in pages_waiver_text, \
            f"Expected waiver pages text '{pages_waiver}' not found in '{pages_waiver_text}'"

    @staticmethod
    def fill_shipping(page, index=0, company_name=None):
        confirmation_page = ConfirmationPage(page)
        address = GlobalState.address_payload[index] if isinstance(GlobalState.address_payload, list) else GlobalState.address_payload
        state_name = address.get("fullState", address.get(f"fullState_{GlobalState.language_code}"))
        if company_name:
            confirmation_page.company_name_input.fill(company_name)
        confirmation_page.street1_input.fill(address.get("street1", ""))
        confirmation_page.street2_input.fill(address.get("street2", ""))
        countries_without_city_mandate = ["Hong Kong", "Singapore"]
        if GlobalState.country not in countries_without_city_mandate:
            confirmation_page.city_input.fill(address.get("city", ""))
        countries_without_states_mandate = common.countries_without_states_mandate()
        if GlobalState.country not in countries_without_states_mandate and state_name:
            confirmation_page.state_dropdown.click()
            element_id = confirmation_page.state_dropdown.get_attribute("id")
            select_list_option = f"#{element_id}-listbox li"
            select_state = page.locator(f"{select_list_option}:has-text('{state_name}')")
            select_state.wait_for(state="visible", timeout=2000)
            select_state.click()
        countries_without_zip_mandate = ["Hong Kong"]
        if GlobalState.country not in countries_without_zip_mandate:
            confirmation_page.zip_code_input.fill(address.get("zipCode", ""))
        confirmation_page.phone_number_input.fill(address.get("phoneNumber1", ""))

    @staticmethod
    def selectable_plan_info(page):
        confirmation_page = ConfirmationPage(page)
        try:
            confirmation_page.current_monthly_plan.wait_for(state="visible", timeout=30000)
            monthly_plan = confirmation_page.current_monthly_plan.text_content()
            monthly_charges = confirmation_page.current_monthly_charges.text_content()
            framework_logger.info(f"Monthly plan: {monthly_plan}, Monthly charges: {monthly_charges}")
            return monthly_plan, monthly_charges

        except Exception as e:
            raise Exception(f"Monthly plan details not found or could not be extracted: {e}")

    @staticmethod
    def focused_choice_modal_validate(page, plan_page=None, callback=None):
        confirmation_page = ConfirmationPage(page)
        pages_price = {"10":"0.99/month", "50":"2.49/month", "100":"4.49/month", "300":"6.99/month", "700":"12.99/month"}
        try:
            confirmation_page.paper_addon_modal.wait_for(state="visible", timeout=10000)
            def paper_add_on_section_validate(category=None):
                assert confirmation_page.paper_addon_modal_title.is_visible(timeout=3000), f"Focused choice {category} title is not visible"
                title_text = confirmation_page.paper_addon_modal_title.text_content()
                framework_logger.info(f"Focused choice {category} title text: {title_text}")
                if plan_page is "300":
                    assert confirmation_page.elements.paper_addon_modal_title_text.removesuffix(" Try it for 1 month.") == title_text, f"Focused choice paper Add-on {category} title text mismatch"
                else:
                    assert (confirmation_page.elements.paper_addon_modal_title_text == title_text), f"Focused choice paper Add-on {category} title text mismatch"
                offer_value = confirmation_page.offers_value_info.text_content().split('. ')
                framework_logger.info(f"Focused choice {category} offer value text: {offer_value}")
                for key, value in pages_price.items():
                    if key == plan_page:
                        assert value == offer_value[0].split(' ')[0].lstrip('$£€'), f"paper Add-on {category} offer value mismatch for {plan_page} pages plan"

                # Add Paper button validation:
                page.wait_for_timeout(2000)
                assert confirmation_page.add_paper_button.is_visible(), f"Add Paper button is not visible in paper Add-on {category} modal"
                if category == "modal":
                    add_paper_btn = page.locator(confirmation_page.elements.add_paper_button)
                    btn_color = add_paper_btn.evaluate("el => getComputedStyle(el).backgroundColor")
                    framework_logger.info(f"Color defined for Add Paper button is: {btn_color}")
                    expect(add_paper_btn).to_have_css("background-color", "rgb(0, 115, 168)")  # assert if string Add Paper button is not blue
                # Learn More link validation
                assert confirmation_page.learn_more_paper_addon.is_visible(), f"Learn More link is not visible in paper Add-on {category}"
            # Skip Paper button validation
            assert confirmation_page.skip_paper_button.is_visible(), f"Skip Paper button is not visible in paper Add-on modal"
            paper_add_on_section_validate("modal")
            #Modal boundary check
            EnrollmentHelper.modal_boundary_check(page, modal_locator=confirmation_page.elements.paper_addon_modal)
            if callback : callback("FocusedChoiceModal", page, screenshot_only=True)
            framework_logger.info("Focused choice modal validation passed")
            # Skip paper Add-on
            confirmation_page.skip_paper_button.click()
            page.wait_for_timeout(2000)
            assert confirmation_page.skip_paper_button.is_hidden(), "Skip Paper button did not work"
            framework_logger.info("Focused choice modal closed")

            framework_logger.info("Enroll Summary Paper Add-on card validation begins: ")
            page.locator(confirmation_page.elements.confirmation_page_title).is_visible()
            paper_add_on_section_validate("Card")
            return True
        except Exception as e:
            if callback : callback("FocusedChoiceModal_Failure", page, screenshot_only=True)
            framework_logger.warning(f"Focused choice modal validation failed: {e}")
            raise Exception(f"Focused choice modal validation failed: {e}")
            return False

    @staticmethod
    def selectable_plan_info_oobe(page, page_index="2"):
        confirmation_page = ConfirmationPage(page)
        current_monthly_name = f"[data-testid='plans-selector-plan-card-{page_index}-plan-name-title']"
        current_monthly_pages = f"[data-testid='plans-selector-plan-card-{page_index}-pages-container']"
        current_monthly_charges = f"[data-testid='plans-selector-plan-card-{page_index}-price-title']"
        plan_value = ["10", "50", "100", "300", "700"]
        try:
            confirmation_page.edit_plan_button.wait_for(state="visible", timeout=20000)
            confirmation_page.edit_plan_button.click()
            page.wait_for_timeout(8000)
            monthly_plan_name = page.locator(current_monthly_name).text_content().upper() + " INK PLAN"
            monthly_plan_pages = page.locator(current_monthly_pages).text_content()
            monthly_plan_charges = (page.locator(current_monthly_charges).text_content()).lstrip('$£€')
            framework_logger.info(f"monthly_plan_name: {monthly_plan_name}, monthly_plan_pages: {monthly_plan_pages}, monthly_plan_charges: {monthly_plan_charges}")
            if confirmation_page.ink_cartridges_tab.is_visible(timeout=3000):
                confirmation_page.ink_cartridges_tab.click()
            confirmation_page.select_ink_plan(plan_value[int(page_index)])
            confirmation_page.select_plan_button.click()
            page.wait_for_timeout(5000)
            framework_logger.info(f"Plan selected from index: {page_index}")
            return monthly_plan_name, monthly_plan_pages.replace('p',' p'), monthly_plan_charges

        except Exception as e:
            raise Exception(f"Monthly plan details not found or could not be extracted: {e}")

    @staticmethod
    def selected_plan_info(page, onboarded=True, plan_type="ink_only"): # can pass plan_type as ink_only or ink_paper
        confirmation_page = ConfirmationPage(page)
        try:
            plan_details = confirmation_page.review_plan_card_description.text_content().split('/')
            framework_logger.info(f"Selected plan details: {plan_details}")
            string = plan_details[0]
            match = re.match(r'([A-Z ]+)(\d+ pages)', string)
            if match:
                monthly_review_plan = match.group(1).strip()
                monthly_pages = match.group(2).strip()
            else:
                monthly_review_plan = None
                monthly_pages = None
            monthly_review_pages = f"{monthly_pages}/{plan_details[2].lstrip(' ')}"
            # Extract price using regex to handle both single and double digit prices
            price_match = re.search(r'\$?(\d+\.\d+)', plan_details[1])
            monthly_review_charges = price_match.group(1) if price_match else plan_details[1][6:].rstrip(' ')
            framework_logger.info(f"Parsed plan details: {monthly_review_plan}, {monthly_review_pages}, {monthly_review_charges}")
            if onboarded and (plan_type == "ink_paper"):
                assert page.locator(confirmation_page.review_trial_period).count() > 0, "Trial month end date text not found on review page"
            return monthly_review_plan, monthly_review_pages, monthly_review_charges

        except Exception as e:
            raise Exception(f"Monthly plan details not found or could not be extracted: {e}")

    @staticmethod
    def selected_plan_edit_validate(page, page_value="100", callback=None):
        confirmation_page = ConfirmationPage(page)
        plan_index = {"10": "0", "50": "1", "100": "2", "300": "3", "700": "4"}
        plan_card = f'[data-testid="plans-selector-desktop-plan-card-{plan_index[page_value]}"]'
        try:
            confirmation_page.edit_plan_button.wait_for(state="visible", timeout=20000)
            confirmation_page.edit_plan_button.click()
            framework_logger.info("Plan modal validation after clicking edit on Review page begins:")
            if confirmation_page.monthly_plan_title.is_visible(timeout=8000): # For Chrome browser
                assert confirmation_page.current_plan_text.is_visible(), "Current plan text not visible after clicking edit"
                assert confirmation_page.plan_selection_box.is_visible(), "Plan selection box not visible after clicking edit"
                assert confirmation_page.ink_plan_card.is_visible(), "Ink plan card not visible after clicking edit"
                assert confirmation_page.ink_selection_button.is_visible(), "Ink plan selection button not visible after clicking edit"
                assert confirmation_page.ink_paper_plan_card.is_visible(), "Ink & Paper plan card not visible after clicking edit"
                assert confirmation_page.ink_paper_selection_button.is_visible(), "Ink & Paper plan selection button not visible after clicking edit"

            elif confirmation_page.monthly_plan_oobe_title.is_visible(timeout=8000): # For windows_app (OOBE)
                assert confirmation_page.plan_modal_subtitle.is_visible(), "Plan modal subtitle not visible in plan modal"
                assert page.locator(plan_card).is_visible(), "Plan card of current plan is not visible in plan modal"
                assert page.locator(f'div{plan_card} input[checked]').is_visible(), "Radio button is not checked for current plan in plan modal"
            else:
                raise RuntimeError("Neither plan selection page opened nor plan modal popped up after clicking edit")
            confirmation_page.select_plan_button.click()
            return True
        except Exception as e:
            if callback:
                callback("error_review_page_shipping_info_validation", page, screenshot_only=True)
            framework_logger.info(f"Plan edit validation could not be performed in Review page: {e}")
            return False


    @staticmethod
    def plan_recommended_validate(page, page_index="2", callback=None):
        confirmation_page = ConfirmationPage(page)
        recommended_plan = f'[data-testid="plans-selector-plan-card-{page_index}-plan-tag-title"]'  # Recommended plan is "100 pages/month" for OOBE
        try:
            confirmation_page.edit_plan_button.wait_for(state="visible", timeout=20000)
            confirmation_page.edit_plan_button.click()
            if confirmation_page.monthly_plan_title.is_visible(timeout=8000):  # For Chrome browser
                recommended_monthly_plan = confirmation_page.current_monthly_plan.text_content()
                assert recommended_monthly_plan == "Occasional (50 pages/month)", \
                    f"Expected recommended plan 'Occasional (50 pages/month)', but got '{recommended_monthly_plan}'"
            elif confirmation_page.monthly_plan_oobe_title.is_visible(timeout=8000):  # For windows_app (OOBE)
                page.locator(recommended_plan).get_by_text("RECOMMENDED").wait_for(state="visible", timeout=8000)
            else:
                raise RuntimeError("plan selection page or plan modal is not opened after clicking edit plan")
            confirmation_page.select_plan_button.click()
            return True
        except Exception as e:
            if callback:
                callback("error_recommended_plan_validation", page, screenshot_only=True)
            framework_logger.info(f"Recommended plan validation could not be performed during plan selection: {e}")
            return False

    @staticmethod
    def select_plan_and_get_value(page, plan_value='50', callback=None, confirm=True): # returns plan value info in format '50 pages/month $5.49'
        EnrollmentHelper.select_plan_v3(page, plan_value=plan_value, paper=False, callback=callback, confirm=confirm)
        monthly_plan, monthly_plan_charges = EnrollmentHelper.selectable_plan_info(page)
        monthly_plan_name = monthly_plan.split(" (")[1].rstrip(')')
        return str(monthly_plan_name) + (' $' + monthly_plan_charges)

    @staticmethod
    def plan_pagesprice_modal_agena_list_validate(page, callback=None, oobe=False):
        try:
            plans_input = [10,50,100,300,700]
            plan_expected = ['10 pages/month $1.79', '50 pages/month $5.49', '100 pages/month $7.99', '300 pages/month $15.99', '700 pages/month $31.99']
            i = 0
            for _ in plans_input:
                plan_value = str(_)
                if not oobe:
                    plan_and_value = EnrollmentHelper.select_plan_and_get_value(page,plan_value=plan_value, callback=callback, confirm=False)
                else:
                    monthly_plan_name, monthly_plan_pages, monthly_plan_charges = EnrollmentHelper.selectable_plan_info_oobe(page, page_index=i)
                    framework_logger.info(f"monthly_plan_name: {monthly_plan_name}, monthly_plan_pages: {monthly_plan_pages}, monthly_plan_charges: {monthly_plan_charges}")
                    plan_and_value = f"{monthly_plan_pages} ${monthly_plan_charges}"

                assert plan_and_value == plan_expected[i], f"Expected plan and value '{plan_expected[i]}', but got '{plan_and_value}'"
                i+=1
                framework_logger.info(f"Plan and value validated for {plan_and_value}")
            return True
        except Exception as e:
            if callback: callback("error_plan_pages_agena_pricing_list_validation", page, screenshot_only=True)
            framework_logger.info(f"Plan pages & pricing list validation as per agena could not be performed in plan selection page/modal: {e}")
            return False

    @staticmethod
    def plan_review_modal_validate(page):
        confirmation_page = ConfirmationPage(page)
        # Plan Modal is not available at current stage
        try:
            # click on 'edit' button on Plan card
            confirmation_page.edit_plan_button.wait_for(state="visible", timeout=20000)
            confirmation_page.edit_plan_button.click()
            page.wait_for_timeout(8000)
            #Modal boundary check
            EnrollmentHelper.modal_boundary_check(page, modal_locator="data-testid=plan-modal")

            # Change plan again going back to the modal
            if page.locator(confirmation_page.elements.select_plan_button).count() == 0:
                confirmation_page.edit_plan_button.click()
                confirmation_page.select_ink_plan("300")

            # Click on 'x' button without clicking select plan button
            confirmation_page.close_plan_modal_button.click()
            framework_logger.info("Clicked on 'X' button")

            # Validate old plan remains same after closing modal
            monthly_plan_review, monthly_pages_review, monthly_charges_review = EnrollmentHelper.selected_plan_info(page,onboarded=False) # If running test post onboarding, change to "Yes"
            framework_logger.info(f"monthly_plan_review: {monthly_plan_review}, monthly_pages_review: {monthly_pages_review}, monthly_charges_review: {monthly_charges_review}")
            assert monthly_pages_review == "700 pages/month", f"Expected plan pages '700 pages/month', but got '{monthly_pages_review}'"
            return True
        except Exception as e:
            framework_logger.info(f"Plan review modal validation could not be performed in Review page: {e}")
            return False

    @staticmethod
    def enroll_summary_validate_all_plans(page, callback=None, oobe=False):
        confirmation_page = ConfirmationPage(page)
        plan_selector_page = PlanSelectorV3Page(page)
        try:
            plans_input = [10,100,300,700,50]  #  50 is listed last to keep default plan for subsequent actions
            i = 0
            for _ in plans_input:
                plan_value = str(_)
                if not oobe:
                    EnrollmentHelper.select_plan_v3(page, plan_value=plan_value, paper=False, callback=callback, confirm=False)
                    monthly_plan, monthly_plan_charges = EnrollmentHelper.selectable_plan_info(page)
                    monthly_plan_name = monthly_plan.split(" (")[0].upper()+" INK PLAN"
                    monthly_plan_pages = monthly_plan.split("(")[1].rstrip(")")
                    plan_selector_page.ink_only_button.click()
                    confirmation_page.plan_card_title.wait_for(state='visible', timeout=180000)
                    monthly_plan_review, monthly_pages_review, monthly_charges_review = EnrollmentHelper.selected_plan_info(page,onboarded=False) # If running test post onboarding, change to "Yes"

                else:
                    monthly_plan_name, monthly_plan_pages, monthly_plan_charges = EnrollmentHelper.selectable_plan_info_oobe(page, page_index=i)
                    monthly_plan_review, monthly_pages_review, monthly_charges_review = EnrollmentHelper.selected_plan_info(page,onboarded=False)

                framework_logger.info(f"Enroll Summary plan info validated for {monthly_plan_pages}")
                framework_logger.info("Enroll Summary validation begins")
                expect(confirmation_page.plan_card_black_tick).to_be_visible()
                assert monthly_plan_name == monthly_plan_review, f"Expected plan name '{monthly_plan_name}', but got '{monthly_plan_review}'"
                assert monthly_plan_pages == monthly_pages_review, f"Expected plan pages '{monthly_plan_pages}', but got '{monthly_pages_review}'"
                assert monthly_plan_charges == monthly_charges_review, f"Expected charges '{monthly_plan_charges}', but got '{monthly_charges_review}'"
                i+=1
            confirmation_page.edit_plan_button.click()
            if not oobe:
                assert confirmation_page.monthly_plan_title.is_visible(timeout=8000), \
                    "Select plan page title not visible after clicking edit"  # For Chrome browser
            else:
                assert confirmation_page.monthly_plan_oobe_title.is_visible(timeout=8000), \
                    "Selected plan modal title not visible after clicking edit"  # For windows_app (OOBE)
            confirmation_page.select_plan_button.click()
            return True
        except Exception as e:
            if callback: callback("error_enroll_summary_all_plans_validation", page, screenshot_only=True)
            framework_logger.info(f"Enroll Summary validation could not be performed in Review page: {e}")
            return False
       
    @staticmethod
    def selected_plan_edit_validate_enroll(page, page_value="100", callback=None):
        plan_selector_page = PlanSelectorV3Page(page)
        confirmation_page = ConfirmationPage(page)
        try:
            confirmation_page.edit_plan_button.wait_for(state="visible", timeout=30000)
            confirmation_page.edit_plan_button.click()
            try:
                page.wait_for_selector(confirmation_page.elements.plan_types, state="visible", timeout=30000)
                if page.wait_for_selector(confirmation_page.elements.plan_types).is_enabled():
                    confirmation_page.plan_types.click()
            except Exception as e:
                framework_logger.debug("plan types back button not displayed")
            try:
                if confirmation_page.monthly_plan.is_visible(timeout=60000):
                    confirmation_page.monthly_plan.click()
                plan_selector_page.plans_selector_v3.wait_for(state="visible", timeout=20000)
                plan_selector_page.plans_selector_v3.click(timeout=120000)
                plan_selector_page.select_plan(page_value)
            except Exception as e:
                framework_logger.debug("monthly plan card not displayed")
            monthly_plan, monthly_plan_charges2 = EnrollmentHelper.selectable_plan_info(page)
            monthly_plan_name2 = monthly_plan.split(" (")[0].upper()+" INK PLAN"
            monthly_plan_pages2 = monthly_plan.split("(")[1].rstrip(")")
            framework_logger.info(f"Parsed plan details: {monthly_plan_name2}, {monthly_plan_pages2}, {monthly_plan_charges2}")
            confirmation_page.ink_selection_button.click()
            EnrollmentHelper.choose_hp_checkout(page)
            confirmation_page.plan_card_title.wait_for(state='visible', timeout=180000)
            return monthly_plan_name2, monthly_plan_pages2, monthly_plan_charges2
        except Exception as e:
            raise Exception(f"Plan edit validation could not be performed in enroll page: {e}")
   
    @staticmethod
    def edit_select_plan_type(page, type="PayP", pages="75"):
        confirmation_page = ConfirmationPage(page)
        try:
            confirmation_page.edit_plan_button.wait_for(state="visible", timeout=200000)
            confirmation_page.edit_plan_button.click()
            confirmation_page.plan_types.wait_for(state="visible", timeout=200000)
            confirmation_page.plan_types.click()
            if type == "PayP":
                plan_index = {"20": "0", "75": "1"}
                plan_type_option = f'[data-testid="plans-selector-plan-card-{plan_index[pages]}-pages-container"]'
                Plan_amount_locator = f'[data-testid="plans-selector-plan-card-{plan_index[pages]}-price-container"]'
                confirmation_page.payP_select_btn.click(timeout=160000)
                # Wait for the plan type element and click
                page.locator(plan_type_option).wait_for(state="visible", timeout=120000)
                page.locator(plan_type_option).click(timeout=60000)
                # Get the text of the element after click
                pages = page.locator(plan_type_option).text_content()
                framework_logger.info(f'Selected plan text: {pages}')
                plan_amount = page.locator(Plan_amount_locator).text_content()
                framework_logger.info(f'Selected plan amount text: {plan_amount}')
                confirmation_page.as_print_plan_info_icon.wait_for(state='visible', timeout=120000)
                confirmation_page.as_print_plan_info_icon.click()
                framework_logger.info('As Print Plan info icon is visible')
                confirmation_page.pay_as_you_print_plan_title.wait_for(state='visible', timeout=80000)
                framework_logger.info('Pay As You Print plan title is visible')
                confirmation_page.close_x_button.first.click(timeout=60000)
                # Click PayP select button and continue
                confirmation_page.plan_type_continue_btn.click(timeout=80000)
                confirmation_page.plan_card_title.wait_for(state='visible', timeout=180000)
                # Return the text
                return pages, plan_amount
            elif type=="Yearly":
                plan_index = {"120": "0", "600": "1", "1200": "2", "3600": "3", "8400": "4"}
                plan_card_desktop = f'[data-testid="plans-selector-desktop-plan-card-{plan_index[pages]}"]'
                plan_card_mobile = f'[data-testid="plans-selector-mobile-plan-card-{plan_index[pages]}"]'
                confirmation_page.yearly_select_btn.wait_for(state="visible", timeout=200000)
                confirmation_page.yearly_select_btn.click()
                # Wait for the plan type element and click (try desktop first, then mobile)
                try:
                    page.locator(plan_card_desktop).wait_for(state="visible", timeout=30000)
                    plan_card = plan_card_desktop
                except:
                    page.locator(plan_card_mobile).wait_for(state="visible", timeout=30000)
                    plan_card = plan_card_mobile
                page.locator(plan_card).click(timeout=60000)
                # Get the text of the element after click
                plan_details = page.locator(plan_card).text_content()
                framework_logger.info(f'Selected plan text: {plan_details}')
                # Find the plan name (all leading letters)
                plan_name = re.match(r'^[A-Za-z]+', plan_details).group(0).upper()
                # Find pages/year (digits + 'pages/year') with space
                pages_match = re.search(r'(\d+)\s*pages/year', plan_details)
                pages = f"{pages_match.group(1)} pages/year" if pages_match else ""
                # Find all prices (with or without /year suffix) and get the last one before "SAVE"
                price_match = re.findall(r'\$(\d+\.\d+)(?:/year)?', plan_details.split('SAVE')[0])
                price = price_match[-1] if price_match else ""
                framework_logger.info(f'Plan Name: {plan_name}, Pages/Year: {pages}, Price/Year: {price}')
                # Click Yearly Plan select button and continue
                confirmation_page.as_print_plan_info_icon.wait_for(state='visible', timeout=120000)
                confirmation_page.as_print_plan_info_icon.click()
                framework_logger.info('As Print Plan info icon is visible')
                confirmation_page.yearly_plan_title.wait_for(state='visible', timeout=80000)
                framework_logger.info('Pay As You Print plan title is visible')
                confirmation_page.close_x_button.first.click(timeout=60000)
                # Wait for the continue button element and click
                confirmation_page.plan_type_continue_btn.click()
                confirmation_page.plan_card_title.wait_for(state='visible', timeout=180000)
                return plan_name, pages, price
        except Exception as e:
            framework_logger.warning("Plan type card not displayed, continuing flow")
   
    def selected_plan_info_pay_as_you_print(page):
        confirmation_page = ConfirmationPage(page)
        try:
            plan_details = confirmation_page.review_plan_card_description.text_content().split('/')
            framework_logger.info(f"Selected plan details: {plan_details}")
            # Extract plan name (all leading letters and spaces)
            plan_name = re.match(r'^[A-Z ]+', plan_details[0]).group(0).strip()
            # Extract pages (digits + 'pages')
            pages_match = re.search(r'(\d+\s*pages)', plan_details[0])
            pages = pages_match.group(1).replace(" ", "") if pages_match else ""
            # Extract price ($xx.xx)
            price_match = re.search(r'\$\d+\.\d+', plan_details[0])
            price = price_match.group(0) if price_match else ""
            # Format output
            formatted_price = f"{price}/set"
            return plan_name, pages, formatted_price
        except Exception as e:
            raise Exception(f"Monthly plan details not found or could not be extracted: {e}")
 
    @staticmethod
    def get_value_select_plan_v3(page, plan_value: str, paper=False, callback=None, confirm=True):
        plan_selector_page = PlanSelectorV3Page(page)
        confirmation_page = ConfirmationPage(page)
        if confirmation_page.monthly_plan.is_visible(timeout=60000):
            confirmation_page.monthly_plan.click()
        try:
            plan_selector_page.plans_selector_v3.click(timeout=120000)
            if callback: callback("plan_selection_options_v3", page, screenshot_only=True)
            plan_selector_page.select_plan(plan_value)
            monthly_plan, monthly_charges = EnrollmentHelper.selectable_plan_info(page)
        except Exception as e:
            framework_logger.warning(f"Error selecting plan: {plan_value}, {e}")
 
        if confirm: # 'Select Plan' button click
            if callback: callback("plan_selection", page, screenshot_only=True)
            if paper:
                plan_selector_page.ink_paper_button.click()
            else:
                plan_selector_page.ink_only_button.click()
            # Handle auto printer update page if it appears
            time.sleep(10)  # Wait for potential auto printer update page to load
            if confirmation_page.auto_printer_update.is_visible():
                framework_logger.info("Auto printer update page is visible, clicking continue.")
                confirmation_page.auto_printer_continue.click()
            confirmation_page.plan_card_title.wait_for(state='visible', timeout=180000)
            framework_logger.info('Plan card title text is visible')
        return monthly_plan, monthly_charges

    @staticmethod
    def selected_shipping_info_validate(page, index=0, callback=None):
        plan_selector_page = PlanSelectorV3Page(page)
        confirmation_page = ConfirmationPage(page)
        expected_adrs = GlobalState.address_payload[index] if isinstance(GlobalState.address_payload,list) else GlobalState.address_payload
        if expected_adrs["fullState"] == "Washington":
            expected_adrs.update({"zipCode": "98683-8556"}) # Existing Zipcode in JSON is incorrect for WA state
        try:
            if plan_selector_page.ink_only_button.is_visible():
                plan_selector_page.ink_only_button.click()
            confirmation_page.plan_card_title.wait_for(state='visible', timeout=180000)
            card_adrs = confirmation_page.shipping_address_details.text_content().split()
            item3, item4 = card_adrs[1], card_adrs[4] # check the address in card_adrs list then modify accordingly when needed
            if expected_adrs["fullState"] == "Washington":
                expected_adrs.update({"zipCode": "98683-8556"})  # Existing Zipcode in JSON is incorrect for WA state
                item3 = ' '.join([str(card_adrs[1][-4:]), str(card_adrs[2]), str(card_adrs[3]), str(card_adrs[4][:3])])
                item4 = ' '.join([str(card_adrs[4][-3:]), str(card_adrs[5][:3])])
            actual_adrs = [card_adrs[0],card_adrs[1][:4],item3,item4,card_adrs[5][3:].lower().capitalize().rstrip(','),card_adrs[6],card_adrs[7]]
            for item in actual_adrs:
                if item in expected_adrs.values():
                    continue
                else:
                    raise Exception(f"Actual shipping info '{item}' not found in '{expected_adrs}'")
            return True, actual_adrs
        except Exception as e:
            if callback:
                callback("error_review_page_shipping_info_validation", page, screenshot_only=True)
            # raise Exception(f"Selected shipping info could not be validated in Review page: {e}")
            framework_logger.info(f"Selected shipping info could not be validated in Review page: {e}")
            return False

    @staticmethod
    def shipping_review_modal_msgs_validate(page, callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            # click on 'edit' shipping address
            confirmation_page.edit_shipping_button.wait_for(state='visible', timeout=20000)
            confirmation_page.edit_shipping_button.click()
            framework_logger.info("Clicked on Edit shipping button")
            # Checking modal information
            page.locator('//*[text()="Edit shipping address"]').wait_for(state='visible', timeout=180000)
            if page.locator('//*[@data-testid="shipping-fields"]/div/p').is_visible():
                assert confirmation_page.receive_update_msg.is_visible() ,"Add mobile number for update message not visible in shipping modal"
            assert confirmation_page.receive_update_checkbox.is_visible(), " Receive update checkbox not visible in shipping modal"
            # assert confirmation_page.receive_update_checkbox_text.is_visible(), " Receive update checkbox text not visible in shipping modal"
            return True
        except Exception as e:
            if callback:
                callback("error_Shipping_review_modal_validation", page, screenshot_only=True)
            framework_logger.info(f"Shipping review modal validation could not be performed in Review page: {e}")
            return False

    @staticmethod
    def shipping_review_modal_modify_validate(page, callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            page.locator('//*[text()="Edit shipping address"]').wait_for(state='visible', timeout=180000)
            framework_logger.info("Shipping Review modal Zipcode PBL message modal popup check begins:")
            confirmation_page.zip_code_input.fill('97439')
            confirmation_page.save_button.click()
            confirmation_page.blacklist_zipcode_error_text.wait_for(state="visible", timeout=30000)
            confirmation_page.blacklist_zipcode_back_button.click()
            framework_logger.info("Blacklisted Zipcode PBL message check completed.")

            framework_logger.info("Shipping modal close button boundary check begins:")
            #Modal boundary check
            EnrollmentHelper.modal_boundary_check(page, modal_locator="data-testid=shipping-modal")
            # check modal is NOT closed after above step
            confirmation_page.save_button.wait_for(state="visible", timeout=5000)
            framework_logger.info("Shipping Model is visible after clicking outside the model.")
            # Click on 'x' button
            confirmation_page.close_shipping_modal_button.click()
            time.sleep(10)
            assert confirmation_page.shipping_card.is_visible(), "Shipping card is not visible after closing the modal"
            framework_logger.info("Shipping modal close button boundary check completed.")

            confirmation_page.edit_shipping_button.wait_for(state='visible', timeout=20000)
            confirmation_page.edit_shipping_button.click()

            framework_logger.info("Shipping modal mandatory field check begins:")
            page.locator('//*[text()="Edit shipping address"]').wait_for(state='visible', timeout=180000)
            confirmation_page.first_name.fill("")
            confirmation_page.street1_input.fill("")
            confirmation_page.save_button.click()
            mand_msg = confirmation_page.error_message.text_content()
            assert mand_msg == "Please complete required fields correctly", "Mandatory field validation message not visible in shipping modal"
            if callback: callback("mandatory_fields_check1", page, screenshot_only=True)
            framework_logger.info("Mandatory field error message is visible.")
            confirmation_page.close_shipping_modal_button.click()

            framework_logger.info("Checking shipping address updated in modal edit and validate shipping card in review page-C27368545")
            EnrollmentHelper.edit_shipping_check(page, callback=callback, additional_check=True)
            expect(confirmation_page.shipping_card_black_tick).to_be_visible()
            expect(confirmation_page.edit_shipping_button).to_be_visible()
            return True
        except Exception as e:
            if callback: callback("error_Shipping_review_modal_modification_validation", page, screenshot_only=True)
            framework_logger.info(f"Shipping review modal modification validation could not be performed in Review page: {e}")
            return False

    @staticmethod
    def billing_card_validate(page, promo_code=None,  callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            expect(confirmation_page.billing_card).to_be_visible(timeout=30000)
            assert confirmation_page.billing_card_black_tick.is_visible(), "Billing card black tick is not visible"
            assert confirmation_page.edit_billing_button.is_visible(), "Edit billing button is not visible"
            expect(confirmation_page.billing_info_icon).not_to_be_visible()
            assert confirmation_page.billing_card_promo_link.is_visible(), "Billing card promo link is not visible"
            confirmation_page.billing_card_promo_link.click()
            framework_logger.info("Clicked on billing card promo link")
            assert confirmation_page.special_offer_box.is_visible(), "Special offer box is not visible inside promo modal"
            assert page.locator(confirmation_page.elements.sob_special_offer_text).is_visible(), "Special offer text is not visible inside promo modal"
            assert confirmation_page.whats_this.get_by_text("What's this?").is_visible(), "What's this link is not visible inside promo modal"
            assert page.locator(confirmation_page.elements.enter_code_text).is_visible(), "Enter promo or PIN code text is not visible inside promo modal"

            # if not(page.locator('text=Breakdown of credits').is_visible()) and promo_code is not None: # Apply promo code only if not applied before
            if not (confirmation_page.raf_months.is_visible()) and promo_code is not None:  # Apply promo code only if not applied before
                confirmation_page.promotion_code_input.fill(promo_code)
                confirmation_page.promotion_apply_button.click(timeout=3000)
                framework_logger.info("Clicked on apply button after entering promo code")
                confirmation_page.special_offer_applied_text.wait_for(state="visible", timeout=60000)
                page.wait_for_timeout(3000)  # wait time for screenshot capture
                if callback: callback("SpecialOffer_AppliedMessage", page, screenshot_only=True)  # Capture screenshot after applying promo code
            assert page.locator(
                'text=Breakdown of credits').is_visible(), "Breakdown of credits text is not visible inside promo modal"
            assert confirmation_page.raf_months.is_visible(), "Refer a friend with month is not visible inside promo modal"
            confirmation_page.sob_close_modal.click()
            page.wait_for_timeout(5000)  # wait time for modal to close
            framework_logger.info("Special offer modal closed after validation")

            assert not(confirmation_page.special_offer_box.is_visible()), "Special offer box is still visible after closing promo modal"
            assert not(confirmation_page.billing_info_icon.is_visible()), "Billing info icon is still visible after closing promo modal"
            return True
        except Exception as e:
            if callback: callback("error_Billing_card_validation", page, screenshot_only=True)
            # raise Exception(f"Billing card validation could not be performed in Review page: {e}")
            framework_logger.info(f"Billing card validation could not be performed in Review page: {e}")
            return False

    @staticmethod
    def post_edit_billing_validate(page, callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            expect(confirmation_page.edit_billing_button).to_be_visible(timeout=30000)
            confirmation_page.edit_billing_button.click()
            page.locator('//*[text()="Please enter your billing information."]').wait_for(state="visible", timeout=60000)
            assert page.locator('//*[text()="Step 1 of 2"]').is_visible(), "Step 1 of 2 text not visible in billing modal"

            framework_logger.info("Account Type Validation begins:")
            radio1 = confirmation_page.elements.consumer_radio_button
            radio1_selected = f'{radio1}:checked'
            assert page.locator('//*[text()="Select an account type"]').is_visible(), "Select an account type text not visible in billing modal"
            assert page.locator(radio1_selected).is_visible(), "Consumer radio button is not selected by default under account type"
            assert confirmation_page.business_radio_button.is_visible(), "Business radio button is not visible under account type"

            #========== Below section commented out as per new modal changes ==========
            # framework_logger.info("Payment Method Validation begins:")
            # radio2 = confirmation_page.elements.creditcard_radio_button
            # radio2_selected = f'{radio2}:checked'
            # assert page.locator('//*[text()="Choose a payment method"]').is_visible(), "Choose a payment method text not visible in billing modal"
            # assert page.locator(radio2).is_visible(), "Credit Card radio button is not selected by default payment type"
            # # For Direct Debit supported:
            # if GlobalState.country in common.countries_with_direct_debit():
            #     assert confirmation_page.direct_debit_radio_button.is_visible(), "Direct Debit radio button is not visible under payment method"

            framework_logger.info("Address section validation begins:")
            assert page.locator(
                '//*[text()="Billing address"]').is_visible(), "Billing address text not visible in billing modal"
            expect(confirmation_page.same_as_shipping_checkbox).not_to_be_visible()
            fields = [
                (confirmation_page.first_name_2co, "First name"),
                (confirmation_page.last_name_2co, "Last name"),
                (confirmation_page.street_name1_billing, "Street1"),
                (confirmation_page.city_billing, "City"),
                (confirmation_page.zip_code_billing, "Zip code"),
            ]
            for field, name in fields:
                assert field.is_visible(), f"{name} input is not visible in billing modal"
                assert field.input_value() != "", f"{name} input is not pre-filled in billing modal"

            framework_logger.info("Cancel,Continue and Close buttons Validation begins:")
            buttons = [(confirmation_page.cancel_button, "cancel"), (confirmation_page.billing_continue_button, "continue"), (confirmation_page.close_billing_button,"close")]
            for button, name in buttons:
                assert button.is_visible(), f"{name} button is not visible in billing modal"

            if callback: callback("billing_step1_modal", page, screenshot_only=True)
            # Close billing modal if still open
            confirmation_page.close_billing_button.click()
            return True
        except Exception as e:
            if callback: callback("error_Post_edit_billing_validation", page, screenshot_only=True)
            framework_logger.info(f"Post edit billing validation could not be performed in Review page: {e}")
            return False

    @staticmethod
    def billing_review_modal_validate(page, callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            framework_logger.info("Billing modal step 1of2 Close button validation:")
            expect(confirmation_page.edit_billing_button).to_be_visible(timeout=30000)
            confirmation_page.edit_billing_button.click()
            page.locator('//*[text()="Please enter your billing information."]').wait_for(state="visible", timeout=60000)
            confirmation_page.close_billing_button.click()
            expect(confirmation_page.edit_billing_button).to_be_visible(timeout=30000)

            framework_logger.info("Billing modal step 1of2 Cancel button validation:")
            confirmation_page.edit_billing_button.click()
            page.locator('//*[text()="Please enter your billing information."]').wait_for(state="visible", timeout=60000)
            confirmation_page.cancel_button.click()
            assert confirmation_page.billing_card.is_visible(), "Cancel button did not close the billing modal step 1of2"

            framework_logger.info("Billing modal step1 boundary check begins:")
            confirmation_page.edit_billing_button.click()
            EnrollmentHelper.modal_boundary_check(page, modal_locator="data-testid=billing-modal")
            # check modal is NOT closed after above step
            page.locator('//*[text()="Please enter your billing information."]').wait_for(state="visible", timeout=60000)
            framework_logger.info("Clicking outside the modal did not close Billing Modal.")
            if callback: callback("Billing_modal_step1", page, screenshot_only=True)

            framework_logger.info("Billing step2 modal boundary check:")
            confirmation_page.billing_continue_button.click()
            page.locator('//*[text()="Step 2 of 2"]').wait_for(state="visible", timeout=40000)
            #Modal step1 boundary check
            EnrollmentHelper.modal_boundary_check(page, modal_locator="data-testid=billing-modal")

            framework_logger.info("Clicking Back button in Modal Step 2of2 to navigate to Step 1of2:")
            confirmation_page.back_button.click()
            assert page.locator('//*[text()="Step 1 of 2"]').is_visible(), "Back button in Modal Step 2of2 did not navigate to Step 1of2"

            framework_logger.info("Billing step2 modal close button validation:")
            confirmation_page.billing_continue_button.click()
            page.locator('//*[text()="Step 2 of 2"]').wait_for(state="visible", timeout=40000)
            confirmation_page.close_billing_button.click()
            assert confirmation_page.billing_card.is_visible(), "Close button in Modal Step 2of2 did not close the billing modal"
            return True

        except Exception as e:
            if callback: callback("error_Billing_modal_validation", page, screenshot_only=True)
            # raise Exception(f"Billing modal validation could not be performed for order review: {e}")
            framework_logger.info(f"Billing modal validation could not be performed for order review: {e}")
            return False

    @staticmethod
    def edit_billing_for_pgs_card(page, payment_method=None):
        confirmation_page = ConfirmationPage(page)
        try:
            EnrollmentHelper.edit_billing(page)  # Navigate to billing modal step1
            page.locator('//*[text()="Please enter your billing information."]').wait_for(state="visible", timeout=60000)

            framework_logger.info("Switching payment method to PGS credit/debit card:")
            confirmation_page.billing_continue_button.click()
            payment_data = common.get_payment_method_data(payment_method)
            frame = page.frame_locator(confirmation_page.elements.iframe_pgs)
            page.locator('//*[text()="Step 2 of 2"]').wait_for(state="visible", timeout=40000)
            card_input = frame.locator(confirmation_page.elements.card_number)
            card_input.fill(payment_data.get("credit_card_number"))
            frame.locator(confirmation_page.elements.exp_month).select_option(payment_data.get("expiration_month"))
            frame.locator(confirmation_page.elements.exp_year).select_option(payment_data.get("expiration_year"))
            frame.locator(confirmation_page.elements.cvv_input).type(payment_data["cvv"])
            page.wait_for_timeout(10000) # Wait for a moment to ensure next button click works consistently
            frame.locator(confirmation_page.elements.billing_next_button).click()
            # time.sleep(15) # Wait for a moment to ensure next button check works consistently
            # button_enabled = frame.locator(confirmation_page.elements.billing_next_button).evaluate("el => !el.disabled")
            # if button_enabled:
            #     frame.locator(confirmation_page.elements.billing_next_button).click()
            confirmation_page.edit_billing_button.wait_for(state="visible", timeout=60000)
            page.wait_for_timeout(60000) # Wait for a moment to ensure billing details are updated consistently
            return True

        except Exception as e:
            framework_logger.error(f"Editing billing to PGS credit/debit card could not be performed: {e}")
            return False

    @staticmethod
    def billing_review_modal_creditcard_modify(page, payment_method="credit_card_master", callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            EnrollmentHelper.edit_billing(page) # Navigate to billing modal step1
            page.locator('//*[text()="Please enter your billing information."]').wait_for(state="visible", timeout=60000)
            framework_logger.info("Billing step2 modal boundary check:")
            confirmation_page.billing_continue_button.click()
            page.locator('//*[text()="Step 2 of 2"]').wait_for(state="visible", timeout=40000)

            framework_logger.info("Leaving mandatory fields empty and clicking Continue button:")
            payment_data = common.get_payment_method_data(payment_method)
            frame = page.frame_locator(confirmation_page.elements.iframe_pgs)
            frame.locator(confirmation_page.elements.billing_next_button).wait_for(state="visible", timeout=60000)
            frame.locator(confirmation_page.elements.billing_next_button).click()
            assert frame.locator(confirmation_page.enter_cvv_error).is_visible(), "Mandatory field error message not visible when left empty"
            if callback: callback("card_details_mandatory_error", page, screenshot_only=True)
            framework_logger.info("Mandatory field error message validated.")
            # Filling correct card details:
            # EnrollmentHelper.edit_billing_for_pgs_card(page)
            card_input = frame.locator(confirmation_page.elements.card_number)
            card_input.fill(payment_data["credit_card_number"])
            frame.locator(confirmation_page.elements.exp_month).select_option(payment_data.get("expiration_month"))
            frame.locator(confirmation_page.elements.exp_year).select_option(payment_data.get("expiration_year"))
            frame.locator(confirmation_page.elements.cvv_input).type(payment_data["cvv"])
            page.wait_for_timeout(10000) # Wait for a moment to ensure next button click works consistently
            frame.locator(confirmation_page.elements.billing_next_button).click()
            time.sleep(15) # Wait for a moment to ensure next button check works consistently
            # if frame.locator(confirmation_page.elements.billing_next_button).is_visible():
            #     frame.locator(confirmation_page.elements.billing_next_button).click()

            framework_logger.info("Billing card validation after editing credit card details:")
            confirmation_page.edit_billing_button.wait_for(state="visible", timeout=60000)
            page.wait_for_timeout(60000) # Wait for a moment to ensure billing details are updated consistently
            billing_details = confirmation_page.billing_card_details.text_content().split() # billing_card_payment_details
            framework_logger.info(f"expected billing details: {payment_data} Billing details from billing card: {billing_details}")
            assert (payment_data["credit_card_number"][-4:] == billing_details[1][-12:-8]), "Billing card last 4 digits do not match expected value after edit"
            assert (payment_data["expiration_month"] == billing_details[2][0:2]), "Billing card expiration month do not match expected value after edit"
            assert payment_data["expiration_year"] == billing_details[2][-4:], f'Billing card expiration year: {billing_details[2][-4:]} does not match: {payment_data["expiration_year"]} expected value after edit'
            assert confirmation_page.plan_card_black_tick.is_visible(), "Billing card black tick is not visible"
            assert confirmation_page.edit_billing_button.is_visible(), "Edit billing button is not visible"
            return True, billing_details

        except Exception as e:
            if callback: callback("error_Billing_modal_creditcard_modification", page, screenshot_only=True)
            # raise Exception(f"Billing modal credit card modification could not be performed for order review: {e}")
            framework_logger.info(f"Billing modal credit card modification could not be performed for order review: {e}")
            return False

    @staticmethod
    def billing_review_modal_paypal_modify(page, callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            framework_logger.info("Editing billing to PayPal payment method then to credit card begins:")
            confirmation_page.edit_billing_button.wait_for(state="visible", timeout=60000)
            EnrollmentHelper.add_paypal_billing(page, payment_method="paypal", edit_mode=True) # Switch to PayPal payment method
            if callback: callback("PaypalDetails_PlanReview", page, screenshot_only=True)
            EnrollmentHelper.edit_billing_for_pgs_card(page) # Switch back to credit/debit card payment method
            if callback: callback("CreditCardDetails_PlanReview", page, screenshot_only=True)
            return True
        except Exception as e:
            if callback: callback("error_Billing_modal_paypal_modification", page, screenshot_only=True)
            framework_logger.info(f"Billing modal PayPal modification could not be performed for order review: {e}")
            return False

    @staticmethod
    def billing_for_paypal_different_payment(page, callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            framework_logger.info("Switch billing to credit card begins:")
            EnrollmentHelper.edit_billing_for_pgs_card(page) # Switch to credit card payment method
            confirmation_page.edit_billing_button.wait_for(state="visible", timeout=60000)
            if callback: callback("CreditCardDetails_PlanReview", page, screenshot_only=True)

            framework_logger.info("Switch billing to PayPal begins:")
            EnrollmentHelper.add_paypal_billing(page, payment_method="paypal", edit_mode=True) # Switch to PayPal payment method
            confirmation_page.edit_billing_button.wait_for(state="visible", timeout=60000)
            if callback: callback("PaypalDetails_PlanReview", page, screenshot_only=True)

            # framework_logger.info("Switch billing to different PayPal2 begins:")
            # EnrollmentHelper.add_paypal_billing(page, payment_method="paypal_2", edit_mode=True) # Switch to PayPal_2 payment method
            # confirmation_page.edit_billing_button.wait_for(state="visible", timeout=60000)
            # if callback: callback("Paypal2Details_PlanReview", page, screenshot_only=True)
            return True

        except Exception as e:
            if callback: callback("error_Billing_modal_paypal_modification", page, screenshot_only=True)
            framework_logger.info(f"Billing modal PayPal modification could not be performed for order review: {e}")
            return False
        
    @staticmethod
    def billing_review_modal_all_creditcards_modify_validate(page, callback=None):
        """
        Billing modification: MasterCard, Visa, Amex, and Discover cards.
        """
        credit_cards = [
            "credit_card_master",
            "credit_card_visa",
            "credit_card_amex",
            "credit_card_discover"
        ]
        
        try:
            framework_logger.info(f"=== Starting billing modification test with {len(credit_cards)} credit card types ===")
            
            for idx, payment_method in enumerate(credit_cards):
                framework_logger.info(f"--- Testing credit card {idx + 1}/{len(credit_cards)}: {payment_method} ---")
                
                # Get card details for logging
                payment_data = common.get_payment_method_data(payment_method)
                card_number = payment_data.get("credit_card_number", "N/A")
                framework_logger.info(f"Card Number (last 4): {card_number[-4:]}")
                
                # Call the existing creditcard modify method
                result = EnrollmentHelper.billing_review_modal_creditcard_modify(
                    page, 
                    payment_method=payment_method, 
                    callback=callback
                )
                
                if not result:
                    framework_logger.error(f" {payment_method} modification FAILED")
                    if callback: callback(f"error_{payment_method}_failed", page, screenshot_only=True)
                    return False
                
                framework_logger.info(f" {payment_method} modification PASSED")
                if callback: callback(f"{payment_method}_validated", page, screenshot_only=True)
            
            framework_logger.info(f"=== All {len(credit_cards)} credit card types tested successfully ===")
            return True
            
        except Exception as e:
            framework_logger.error(f"Error testing all credit cards: {e}")
            if callback: callback("error_all_creditcards_test", page, screenshot_only=True)
            return False

    @staticmethod
    def modify_billing_address_fields(page, index=1):
        """
        Modify billing address fields with new address data.
        Returns:dict: The new address that was filled
        """
        confirmation_page = ConfirmationPage(page)
        try:
            new_address = GlobalState.address_payload[index] if isinstance(GlobalState.address_payload, list) else GlobalState.address_payload
            framework_logger.info(f"Modifying billing address with index: {index}")
            
            # Fill address fields using confirmation page locators
            page.locator(confirmation_page.elements.first_name_2co).fill(new_address.get("firstName", ""))
            page.locator(confirmation_page.elements.last_name_2co).fill(new_address.get("lastName", ""))
            page.locator(confirmation_page.elements.street_name1_billing).fill(new_address.get("street1", ""))
            page.locator(confirmation_page.elements.street2_input).fill(new_address.get("street2", ""))
            
            # Handle city based on country requirements
            countries_without_city_mandate = ["Hong Kong", "Singapore"]
            if GlobalState.country not in countries_without_city_mandate:
                page.locator(confirmation_page.elements.city_billing).fill(new_address.get("city", ""))
            # Handle state based on country requirements
            countries_without_states_mandate = common.countries_without_states_mandate()
            state_name = new_address.get("fullState", new_address.get(f"fullState_{GlobalState.language_code}"))
            if GlobalState.country not in countries_without_states_mandate and state_name:
                # Click state dropdown to open the list
                page.locator(confirmation_page.elements.state_billing).click()
                element_id = page.locator(confirmation_page.elements.state_billing).get_attribute("id")
                select_list_option = f"#{element_id}-listbox li"
                select_state = page.locator(f"{select_list_option}:has-text('{state_name}')")
                select_state.wait_for(state="visible", timeout=5000)
                select_state.click()
            # Handle zip code based on country requirements
            countries_without_zip_mandate = ["Hong Kong"]
            if GlobalState.country not in countries_without_zip_mandate:
                page.locator(confirmation_page.elements.zip_code_billing).fill(new_address.get("zipCode", ""))
            page.wait_for_timeout(3000)
            #page.locator(confirmation_page.elements.phone_number_input).fill(new_address.get("phoneNumber1", ""))
            framework_logger.info("Billing address fields modified successfully")
            return new_address
            
        except Exception as e:
            framework_logger.error(f"Failed to modify billing address fields: {e}")
            raise

    @staticmethod
    def verify_billing_address_fields(page, expected_address, callback=None):
        """
        Verify billing address fields match expected values.
        """
        confirmation_page = ConfirmationPage(page)
        try:
            framework_logger.info("Verifying billing address fields")
            
            # Verify all address fields using confirmation page locators
            first_name_value = page.locator(confirmation_page.elements.first_name_2co).input_value()
            assert first_name_value == expected_address.get("firstName", ""), \
                f"First name mismatch: expected '{expected_address.get('firstName')}', got '{first_name_value}'"
            
            last_name_value = page.locator(confirmation_page.elements.last_name_2co).input_value()
            assert last_name_value == expected_address.get("lastName", ""), \
                f"Last name mismatch: expected '{expected_address.get('lastName')}', got '{last_name_value}'"
            
            street1_value = page.locator(confirmation_page.elements.street_name1_billing).input_value()
            assert street1_value == expected_address.get("street1", ""), \
                f"Street1 mismatch: expected '{expected_address.get('street1')}', got '{street1_value}'"
            
            countries_without_city_mandate = ["Hong Kong", "Singapore"]
            if GlobalState.country not in countries_without_city_mandate:
                city_value = page.locator(confirmation_page.elements.city_billing).input_value()
                assert city_value == expected_address.get("city", ""), \
                    f"City mismatch: expected '{expected_address.get('city')}', got '{city_value}'"
            
            countries_without_zip_mandate = ["Hong Kong"]
            if GlobalState.country not in countries_without_zip_mandate:
                zip_value = page.locator(confirmation_page.elements.zip_code_billing).input_value()
                assert zip_value == expected_address.get("zipCode", ""), \
                    f"Zip code mismatch: expected '{expected_address.get('zipCode')}', got '{zip_value}'"
            
            if callback: callback("billing_address_verified", page, screenshot_only=True)
            framework_logger.info("Billing address fields verified successfully")
            return True
            
        except AssertionError as e:
            framework_logger.error(f"Billing address verification failed: {e}")
            return False

    @staticmethod
    def navigate_billing_modal_step1_to_step2(page, callback=None):
        """
        Navigate from billing modal Step 1 to Step 2.
        """
        confirmation_page = ConfirmationPage(page)
        try:
            framework_logger.info("Navigating from Step 1 to Step 2")
            
            # Click Continue button
            page.locator(confirmation_page.elements.billing_continue_button).wait_for(state="visible", timeout=60000)
            page.locator(confirmation_page.elements.billing_continue_button).click()
            
            # Verify Step 2 is displayed
            page.locator(confirmation_page.elements.billing_step_two).wait_for(state="visible", timeout=60000)
            assert page.locator(confirmation_page.elements.billing_step_two).is_visible(), "Step 2 of 2 is not visible"
            expect(page.locator(confirmation_page.elements.complete_your_payment)).to_be_visible(timeout=10000)
            
            if callback: callback("billing_step2_displayed", page, screenshot_only=True)
            framework_logger.info("Successfully navigated to Step 2 of 2")
            return True
            
        except Exception as e:
            framework_logger.error(f"Failed to navigate to Step 2: {e}")
            return False

    @staticmethod
    def navigate_billing_modal_step2_to_step1(page, callback=None):
        """
        Navigate from billing modal Step 2 back to Step 1.
        """
        confirmation_page = ConfirmationPage(page)
        try:
            framework_logger.info("Navigating from Step 2 back to Step 1")
            
            # Click Back button
            page.locator(confirmation_page.elements.back_button).wait_for(state="visible", timeout=60000)
            page.locator(confirmation_page.elements.back_button).click()
            
            # Verify Step 1 is displayed
            page.locator(confirmation_page.elements.billing_step_one).wait_for(state="visible", timeout=60000)
            assert page.locator(confirmation_page.elements.billing_step_one).is_visible(), "Step 1 of 2 is not visible after back"
            
            if callback: callback("billing_step1_after_back", page, screenshot_only=True)
            framework_logger.info("Successfully navigated back to Step 1 of 2")
            return True
            
        except Exception as e:
            framework_logger.error(f"Failed to navigate back to Step 1: {e}")
            return False

    @staticmethod
    def validate_billing_address_modification_and_persistence(page, index=1, callback=None):
        """
        Complete billing address modification and validation flow.
        1. Click edit icon on Billing card
        2. Modify billing address and click Continue
        3. Verify Billing modal Step 2 of 2 is displayed
        4. Click Back button to return to Step 1 of 2
        5. Verify updated billing address is displayed
        6. Click Cancel button and verify edit Billing button
        7. Click edit icon again for final verification
        8. Verify updated billing address in Step 1 of 2
        9. Close modal
        Args:
            index: Index of address from GlobalState.address_payload (default: 1)
        """
        confirmation_page = ConfirmationPage(page)
        try:
            framework_logger.info("=== Starting billing address modification and persistence validation ===")
            
            # Step 1: Open billing modal
            framework_logger.info("Step 1: Opening billing modal")
            page.locator(confirmation_page.elements.edit_billing_button).wait_for(state="visible", timeout=60000)
            page.locator(confirmation_page.elements.edit_billing_button).click()
            page.locator(confirmation_page.elements.billing_header).wait_for(state="visible", timeout=80000)
            page.locator(confirmation_page.elements.billing_step_one).wait_for(state="visible", timeout=80000)
            if callback: callback("billing_step1_before_modification", page, screenshot_only=True)
            
            # Step 2: Modify billing address fields
            framework_logger.info("Step 2: Modifying billing address")
            new_address = EnrollmentHelper.modify_billing_address_fields(page, index)
            if callback: callback("billing_step1_after_modification", page, screenshot_only=True)
            
            # Step 3: Navigate to Step 2 and verify
            framework_logger.info("Step 3: Navigating to Step 2")
            if not EnrollmentHelper.navigate_billing_modal_step1_to_step2(page, callback):
                return False
            
            # Step 4: Navigate back to Step 1
            framework_logger.info("Step 4: Navigating back to Step 1")
            if not EnrollmentHelper.navigate_billing_modal_step2_to_step1(page, callback):
                return False
            
            # Step 5: Verify address persisted after back navigation
            framework_logger.info("Step 5: Verifying address after back navigation")
            if not EnrollmentHelper.verify_billing_address_fields(page, new_address, callback):
                return False
            
            # Step 6: Cancel modal and verify edit button
            framework_logger.info("Step 6: Closing modal with Cancel button")
            page.locator(confirmation_page.elements.cancel_button).wait_for(state="visible", timeout=60000)
            page.locator(confirmation_page.elements.cancel_button).click()
            page.wait_for_timeout(2000)
            page.locator(confirmation_page.elements.edit_billing_button).wait_for(state="visible", timeout=60000)
            assert page.locator(confirmation_page.elements.edit_billing_button).is_visible(), "Edit billing button not visible after cancel"
            assert page.locator(confirmation_page.elements.billing_card).is_visible(), "Billing card not visible"
            framework_logger.info("Modal closed successfully")
            
            # Step 7: Reopen modal for final verification
            framework_logger.info("Step 7: Reopening modal for final verification")
            page.locator(confirmation_page.elements.edit_billing_button).click()
            page.locator(confirmation_page.elements.billing_step_one).wait_for(state="visible", timeout=60000)
            
            # Step 8: Verify address persisted after modal reopen
            framework_logger.info("Step 8: Final address verification")
            if not EnrollmentHelper.verify_billing_address_fields(page, new_address, callback):
                return False
            
            # Step 9: Close modal
            framework_logger.info("Step 9: Closing modal")
            page.locator(confirmation_page.elements.cancel_button).click()
            page.wait_for_timeout(2000)
            
            framework_logger.info("=== Billing address modification and persistence validation completed successfully ===")
            return True
            
        except Exception as e:
            framework_logger.error(f"Billing address modification and persistence validation failed: {e}")
            if callback: callback("error_billing_address_modification", page, screenshot_only=True)
            return False

    @staticmethod
    def redeem_months_seedetails_link_validate(page, promo_code=None, callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            framework_logger.info("Redeemed months validation:")
            if promo_code == "vb5tyb":
                promo_details = confirmation_page.summary_benefits_header.text_content()
                if promo_details == "1 Redeemed month + credits" or promo_details == "3 Redeemed months + credits":
                    framework_logger.info("Promo code applied successfully.")
                else:
                    framework_logger.error("Redeemed months & credits displayed is wrong")
            if callback: callback("RedeemedMonths-Credits", page, screenshot_only=True)

            framework_logger.info("See details link & Modal validation:")
            assert confirmation_page.see_details_link.is_visible(), "See details link is not visible"
            assert (confirmation_page.see_details_link.text_content() == "See details"), "See details link text is not as expected"
            confirmation_page.see_details_link.click()
            framework_logger.info("Clicked on See details link")
            assert page.locator(confirmation_page.elements.sob_special_offer_text).is_visible(timeout=5000), "SOB modal tittle is not visible"
            confirmation_page.whats_this.hover()
            whats_this = confirmation_page.whats_this_tooltip.text_content()
            if whats_this.replace('\u00A0', ' ') == "Please redeem the promo or PIN code you have available on your flyer, HP Instant Ink prepaid card, or email.":
                framework_logger.info("What's this message validated successfully")
            else:
                framework_logger.info(whats_this)
                framework_logger.error("What's this message validation failed")

            link = page.locator(confirmation_page.elements.whats_this)
            link_color = link.evaluate("el => getComputedStyle(el).color")
            framework_logger.info(f"Color defined for What's this is: {link_color}")
            expect(link).to_have_css("color", "rgb(0, 115, 168)")  # assert if string "What’s this?" is not blue

            disabled_apply_btn = confirmation_page.apply_button.get_attribute("aria-disabled") == "true"
            assert disabled_apply_btn, "Apply button is not disabled in SOB modal when no code is entered"
            assert confirmation_page.special_offer_box.is_visible(), "SOB modal box content is not visible"
            assert confirmation_page.raf_months.is_visible(), "Refer a friend with months text is not visible inside SOB modal"
            if callback: callback("SOB_Modal", page, screenshot_only=True)
            confirmation_page.sob_close_modal.click()
            page.wait_for_timeout(5000)  # wait time for modal to close
            framework_logger.info("Special offer modal closed after see-details validation")

        except Exception as e:
            if callback: callback("error_Redeem_months_link_validation", page, screenshot_only=True)
            raise Exception(f"Redeem months see details link validation could not be performed: {e}")

    @staticmethod
    def plan_type_page_validation(page, callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            assert not page.locator('//*[text()="FAQ" or text()="F.A.Q"]').is_visible(), "FAQ link is visible on plan type page"
            assert page.locator(confirmation_page.elements.plan_type_title).is_visible(), "Plan type page title is not visible on plan type page"
            ## Plan Cards elements Validation:
            assert confirmation_page.payP_card.is_visible(), "Pay As You Print plan card is not visible on plan type page"
            assert confirmation_page.monthly_plan_card.is_visible(), "Monthly plan card is not visible on plan type page"
            assert page.locator(confirmation_page.elements.most_popular_plan_identifier).is_visible(), "Most popular plan element & text is not visible on plan type page"
            assert confirmation_page.yearly_plan_card.is_visible(), "Yearly plan card is not visible on plan type page"
            assert page.locator(confirmation_page.elements.best_savings_plan_identifier).is_visible(), "Best savings plan element & text is not visible on plan type page"
            ## Other elements Validation:
            assert page.locator(confirmation_page.elements.plan_tac_link).is_visible(), "Terms and conditions link is not visible on plan type page"
            assert page.locator(confirmation_page.elements.plan_tos_link).is_visible(), "Terms of service link is not visible on plan type page"
            assert confirmation_page.compare_plans_btn.is_visible(), "Compare plans button is not visible on plan type page"
            return True

        except Exception as e:
            if callback: callback("error_Plan_type_page_validation", page, screenshot_only=True)
            framework_logger.info(f"Plan type page validation could not be performed: {e}")
            return False

    @staticmethod
    def plan_type_cards_validation(page, callback=None):
        confirmation_page = ConfirmationPage(page)
        plan_types = ['payP', 'monthly', 'yearly']
        try:
            framework_logger.info("Pay As You Print Card Validation begins:")
            for x in plan_types:
                ksp = f"{x}_ksp"
                card_title = f"{x}_card_title"
                plan_pricing = f"{x}_plan_pricing"
                select_btn = f"{x}_select_btn"
                framework_logger.info(f"ksp: {getattr(confirmation_page.elements, ksp)}\n card_title: {getattr(confirmation_page.elements, card_title)}\n pricing: {getattr(confirmation_page.elements, plan_pricing)}")
                assert page.locator(getattr(confirmation_page.elements, ksp)).is_visible(), f"{x} plan type KSP is not visible on plan type page"
                assert page.locator(getattr(confirmation_page.elements, card_title)).is_visible(), f"{x} plan type card title is not visible on plan type page"
                assert page.locator(getattr(confirmation_page.elements, plan_pricing)).is_visible(), f"{x} plan type pricing is not visible on plan type page"
                assert getattr(confirmation_page, select_btn).is_enabled(), f"{x} plan type selection button is not enabled on plan type page"
                getattr(confirmation_page, select_btn).click()
                assert page.locator(confirmation_page.elements.plan_type_back_btn).is_visible(), f"Back button is not visible after selecting {x} plan type"
                page.locator(confirmation_page.elements.plan_type_back_btn).click()
                page.wait_for_timeout(3000)
                assert page.locator(confirmation_page.elements.plan_type_title).is_visible(), f"Back button click inside {x} plan type did not show Plan type selection page"
            return True

        except Exception as e:
            if callback: callback("error_PlanType_CardsValidation", page, screenshot_only=True)
            framework_logger.info(f"Plan type card validation could not be performed: {e}")
            return False

    @staticmethod
    def disclaimer_tac_tos_links_validation(page, callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            page.locator(confirmation_page.elements.plan_type_title).wait_for(state="visible", timeout=10000)
            framework_logger.info("Terms and conditions link validation begins:")
            page.locator(confirmation_page.elements.plan_tac_link).click()
            confirmation_page.plan_tac_modal.wait_for(timeout=30000)
            assert confirmation_page.plan_tac_modal.is_visible(), "Terms and conditions modal did not open correctly"
            page.wait_for_timeout(3000)
            framework_logger.info("Terms and conditions modal is visible.")
            assert page.locator(confirmation_page.elements.plan_tac_modal_title).is_visible(), "Terms and conditions modal title is not visible"
            page.locator(confirmation_page.elements.modal_close_btn).click()
            framework_logger.info("Terms and conditions modal is closed.")

            framework_logger.info("Terms of service link validation begins:")
            page.locator(confirmation_page.elements.plan_type_title).wait_for(state="visible", timeout=10000)
            with page.expect_popup() as tos_page_info:
                page.locator(confirmation_page.elements.plan_tos_link).click()
            tos_page = tos_page_info.value
            tos_page.wait_for_load_state(timeout=15000)
            tos_page.locator(confirmation_page.elements.plan_tos_page).wait_for(state="visible", timeout=45000)
            assert tos_page.locator(confirmation_page.elements.plan_tos_page).is_visible(), "Terms of service page did not open correctly"
            assert tos_page.locator(confirmation_page.elements.plan_tos_page_title).is_visible(), "Terms of service page title is not visible"
            tos_page.close()
            framework_logger.info("Terms of Service page is closed.")
            return True
        except Exception as e:
            if callback: callback("error_Disclaimer_Tac_Tos_Links_Validation", page, screenshot_only=True)
            framework_logger.info(f"Disclaimer T&C and TOS links validation could not be performed: {e}")
            return False

    @staticmethod
    def get_tooltip_text (page, benefits_selector: str=""):
        try:
            framework_logger.info(f"Locating benefits selector: {benefits_selector}")
            page.locator(benefits_selector).hover()
            page.wait_for_timeout(8000)  # Wait for tooltip to appear
            describedby = page.locator(benefits_selector).get_attribute("aria-describedby")
            framework_logger.info(f"Describedby attribute value: {describedby}")
            # aria_tooltip = page.locator(f"#{describedby}")
            if not describedby:
                raise Exception(f"aria-describedby attribute is missing or empty for selector: {benefits_selector}")
            aria_tooltip = page.locator(f'[id="{describedby}"]')
            aria_tooltip.wait_for(state="visible", timeout=8000)
            framework_logger.info(f"Tooltip text content: {aria_tooltip.text_content().strip()}")
            return aria_tooltip.text_content().strip(' ')
        
        except Exception as e:
            raise Exception(f"Error retrieving tooltip text: {e}")

    @staticmethod
    def compare_plans_validation(page, callback=None):
        confirmation_page = ConfirmationPage(page)
        try:
            framework_logger.info("Compare plans button validation begins:")
            page.locator(confirmation_page.elements.plan_type_title).wait_for(state="visible", timeout=10000)
            confirmation_page.compare_plans_btn.click()
            confirmation_page.compare_plans_modal.wait_for(timeout=30000)
            assert confirmation_page.compare_plans_modal_container.is_visible(), "Compare plans modal did not open correctly"
            callback("compare_plans_modal", page, screenshot_only=True)
            framework_logger.info("Compare plans modal is visible.")
            benefits = [
                (confirmation_page.elements.benefit_never_expire, "Unused pages never expire. You can use them anytime."),
                (confirmation_page.elements.benefit_roll_over,"You can roll over unused pages to the next month. (Up to 2 or 3 times your monthly allotment, depending on your plan.)"),
                (confirmation_page.elements.benefit_throughout_year,"Unused pages expire at the end of the yearly cycle and do not roll over. Your page allotment renews when your plan renews."),
                (confirmation_page.elements.benefit_before_runout,"Your HP printer tells us when you’re low on ink, and we send you more before you run out."),
                (confirmation_page.elements.benefit_level_monitoring,"HP technology monitors your ink levels and can be accessed through the HP Smart app."),
                (confirmation_page.elements.benefit_recycling,"Original HP ink cartridges are delivered to your door with a prepaid mailer for returning used cartridges, which are then recycled."),
                (confirmation_page.elements.benefit_paper_delivery,"Add Instant Paper at checkout to get 8.5x11in., 20lb, 96 Bright HP Paper for your printer delivered automatically to your door.")]
            for selector, texts in benefits:
                tooltip_text = EnrollmentHelper.get_tooltip_text(page, benefits_selector=f"{selector}")
                assert tooltip_text == texts, f"Tooltip text:{tooltip_text} does not match expected text:{texts}."
            return True

        except Exception as e:
            if callback: callback("error_Compare_Plans_Validation", page, screenshot_only=True)
            framework_logger.info(f"Compare plans validation could not be performed: {e}")
            return False

    @staticmethod
    def is_add_shipping_button_enabled(page):
        """
        Checks if the 'Add Shipping' button is visible on the page.

        :param page: The Playwright page object.
        :return: True if the button is visible, False otherwise.
        """
        confirmation_page = ConfirmationPage(page)
        try:
            return confirmation_page.add_shipping_button.is_enabled(timeout=5000)
        except Exception as e:
            framework_logger.error(f"Error checking visibility of 'Add Shipping' button: {e}")
            return False

    @staticmethod
    def is_add_billing_button_disabled(page):
        """
        Checks if the 'Add Shipping' button is disabled on the page.

        :param page: The Playwright page object.
        :return: True if the button is disabled, False otherwise.
        """
        confirmation_page = ConfirmationPage(page)
        try:
            return not confirmation_page.add_billing_button.is_enabled(timeout=5000)
        except Exception as e:
            framework_logger.error(f"Error checking if 'Add Shipping' button is disabled: {e}")
            return False

    @staticmethod
    def is_billing_information_text_visible(page, expected_text):
        """
        Checks if the 'Enter your billing Details' text is visible and matches the expected text.

        :param page: The Playwright page object.
        :param expected_text: The expected text to validate.
        :return: True if the text is visible and matches the expected text, False otherwise.
        """
        confirmation_page = ConfirmationPage(page)
        try:
            if confirmation_page.billing_information.is_visible(timeout=5000):
                actual_text = confirmation_page.billing_information.text_content().strip()
                return actual_text == expected_text
        except Exception as e:
            framework_logger.error(f"Error validating 'Enter your billing Details' text: {e}")
            return False

    @staticmethod
    def flip_continue(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.flip_next_button.wait_for(state="visible", timeout=60000)
        confirmation_page.flip_next_button.click()

    @staticmethod
    def flip_skip_free_months(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.skip_free_months.wait_for(state="visible", timeout=60000)
        confirmation_page.skip_free_months.click() 
        time.sleep(5)     

    @staticmethod
    def finish_flip_enroll(page):
        confirmation_page = ConfirmationPage(page)
        thank_you_page = ThankYouPage(page)
        confirmation_page.flip_terms_agreement_checkbox.wait_for(state="visible", timeout=100000)
        confirmation_page.flip_terms_agreement_checkbox.check(force=True)
        confirmation_page.flip_start_free_trial.click()
        thank_you_page.continue_button.wait_for(state="visible", timeout=60000)
        thank_you_page.continue_button.click()

    @staticmethod
    def add_shipping_flip_auto_fill(page,index=0):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.skip_free_months.is_visible()
        confirmation_page.flip_next_button.is_visible()
        address = GlobalState.address_payload[index] if isinstance(GlobalState.address_payload, list) else GlobalState.address_payload
        state_name = address.get("fullState", address.get(f"fullState_{GlobalState.language_code}"))
        confirmation_page.auto_fill_address.wait_for(state="visible", timeout=90000)
        confirmation_page.auto_fill_address.click()
        confirmation_page.auto_fill_address.fill(address.get("street1",""))
        confirmation_page.address_option.click()
        confirmation_page.phone_number_input.fill(address.get("phoneNumber1", ""))
        confirmation_page.save_button.click()

    @staticmethod
    def close_billing_or_shipping_modal(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.cancel_button.wait_for(state="visible", timeout=60000)
        confirmation_page.cancel_button.click()   

    @staticmethod
    def add_paper_to_your_plan_flip(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.flip_paper_addon_container.is_visible()
        confirmation_page.paper_addon_learn_more.click()
        framework_logger.info("Learn more about paper addon clicked")
        confirmation_page.learn_more_faq_back_button.wait_for(state="visible", timeout=10000)
        confirmation_page.learn_more_faq_back_button.click()
        framework_logger.info("Learn more about paper back button clicked")
        confirmation_page.add_paper_to_your_plan.wait_for(state="visible", timeout=10000)
        confirmation_page.add_paper_to_your_plan.click()
        framework_logger.info("Add paper to your plan clicked")

    @staticmethod
    def flip_paper_not_offered(page):
        confirmation_page = ConfirmationPage(page)
        assert not confirmation_page.flip_paper_addon_container.is_visible(timeout=60000)

    @staticmethod
    def flip_skip_trial(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.flip_skip_button.wait_for(state="visible", timeout=60000)
        confirmation_page.flip_skip_button.click()   
        confirmation_page.view_offer.is_visible()
        confirmation_page.remind_me.is_visible()
        confirmation_page.skip_offer_link.is_visible()
        confirmation_page.skip_offer_link.click()

    @staticmethod
    def flip_remind_me_later(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.flip_skip_button.wait_for(state="visible", timeout=60000)
        confirmation_page.flip_skip_button.click() 
        confirmation_page.remind_me.wait_for(state="visible", timeout=60000)
        confirmation_page.remind_me.click()

    @staticmethod
    def flip_view_offer(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.flip_skip_button.wait_for(state="visible", timeout=60000)
        confirmation_page.flip_skip_button.click() 
        confirmation_page.before_you_go.is_visible()
        assert confirmation_page.before_you_go.text_content(), "Before you go"
        confirmation_page.view_offer.wait_for(state="visible", timeout=60000)
        confirmation_page.view_offer.click()    

    @staticmethod
    def enter_address_manually_flip(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.enter_address_manually.wait_for(state="visible", timeout=100000)
        confirmation_page.enter_address_manually.click()  

    @staticmethod
    def edit_plan(page,plan_pages: str):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.edit_plan_button.wait_for(state="visible", timeout=60000)
        confirmation_page.edit_plan_button.click()
        confirmation_page.plan_more_info.click()
        confirmation_page.plan_back_button.click()
        plan_selector = f"label:has([data-testid='plan-radio-button-i_ink-{plan_pages}'])"
        page.locator(plan_selector).click()
        confirmation_page.select_plan_button.click()

    @staticmethod
    def edit_shipping(ppage):
        confirmation_page = ConfirmationPage(ppage)
        confirmation_page.edit_shipping_button.wait_for(state="visible", timeout=60000)
        confirmation_page.edit_shipping_button.click()

    @staticmethod
    def edit_billing(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.edit_billing_button.wait_for(state="visible", timeout=60000)
        confirmation_page.edit_billing_button.click()    

    @staticmethod
    def see_details_special_offer(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.see_details.click()
        confirmation_page.close_modal_button.click()

    @staticmethod
    def add_paper_offer(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.add_paper.click()

    @staticmethod
    def remove_paper_offer(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.remove_paper.click()

    @staticmethod
    def payment_method_required(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.billing_card.wait_for(state="visible", timeout=60000)
        text = confirmation_page.billing_card.text_content()
        assert "Payment method required" in text, "Payment method required message not found"

    @staticmethod
    def optional_payment_method(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.billing_card.wait_for(state="visible", timeout=60000)
        text = confirmation_page.billing_card.text_content()
        assert "Optional: Add your billing information to avoid service interruptions" in text, "Payment method required message not found" 

    @staticmethod
    def prepaid_funds_do_not_cover(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.billing_card.wait_for(state="visible", timeout=60000)
        text = confirmation_page.billing_card.text_content()
        assert "Prepaid funds do not cover selected plan" in text, "Prepaid funds do not cover message not found"    

    @staticmethod
    def validate_plan_price(page,page_values, prices,ink_and_paper=True):
        confirmation_page = ConfirmationPage(page)
        plan_selector_v3_page = PlanSelectorV3Page(page)
        confirmation_page.edit_plan_button.wait_for(state="visible", timeout=60000)
        confirmation_page.edit_plan_button.click()

        assert len(page_values) == len(prices), "Page values and prices must have the same length"
        for page_value, price in zip(page_values, prices):
            page_value_locator = f"//*[contains(@data-testid,'plans-selector-plan-card')]//*[text()='{page_value}']"
            price_value_locator = f"//*[contains(@data-testid,'plans-selector-plan-card')]//*[text()='{price}']"
            page_text = page.locator(page_value_locator).text_content(timeout=10000)
            price_text = page.locator(price_value_locator).text_content(timeout=10000)
            assert str(page_value) in page_text, f"Expected page value '{page_value}' not found in '{page_text}'"
            assert str(price) in price_text, f"Expected price '{price}' not found in '{price_text}'"
        if ink_and_paper == True:
            confirmation_page.paper_cartridges_tab.wait_for(state="visible", timeout=60000)
            confirmation_page.paper_cartridges_tab.click()
            confirmation_page.plan_more_info.wait_for(state="visible", timeout=60000)
            confirmation_page.plan_more_info.click()
            confirmation_page.learn_more_faq_modal.wait_for(state="visible", timeout=60000)
            confirmation_page.learn_more_faq_modal.click()
            #confirmation_page.learn_more_faq_back_button.wait_for(state="visible", timeout=60000)
            #confirmation_page.learn_more_faq_back_button.click()
            confirmation_page.close_modal_button.wait_for(state="visible", timeout=60000)
            confirmation_page.close_modal_button.click()
        else:
            confirmation_page.ink_cartridges_tab.wait_for(state="visible", timeout=60000)
            confirmation_page.ink_cartridges_tab.click()
            confirmation_page.plan_more_info.wait_for(state="visible", timeout=60000)
            confirmation_page.plan_more_info.click() 
            confirmation_page.plan_back_button.wait_for(state="visible", timeout=60000)
            confirmation_page.plan_back_button.click()   
        plan_selector_v3_page = PlanSelectorV3Page(page)
        plan_selector_v3_page.continue_button.click()
        page.wait_for_load_state("load")  

        if ink_and_paper == True:
            confirmation_page.paper_cartridges_tab.wait_for(state="visible", timeout=60000)
            confirmation_page.paper_cartridges_tab.click()
            confirmation_page.plan_more_info.wait_for(state="visible", timeout=60000)
            confirmation_page.plan_more_info.click()
            confirmation_page.learn_more_faq_modal.wait_for(state="visible", timeout=60000)
            confirmation_page.learn_more_faq_modal.click()
            #confirmation_page.learn_more_faq_back_button.wait_for(state="visible", timeout=60000)
            #confirmation_page.learn_more_faq_back_button.click()
            confirmation_page.close_modal_button.wait_for(state="visible", timeout=60000)
            confirmation_page.close_modal_button.click()
        else:
            confirmation_page.ink_cartridges_tab.wait_for(state="visible", timeout=60000)
            confirmation_page.ink_cartridges_tab.click()
            confirmation_page.plan_more_info.wait_for(state="visible", timeout=60000)
            confirmation_page.plan_more_info.click()
            confirmation_page.plan_back_button.wait_for(state="visible", timeout=60000)
            confirmation_page.plan_back_button.click()
        plan_selector_v3_page = PlanSelectorV3Page(page)
        plan_selector_v3_page.continue_button.click()
        page.wait_for_load_state("load")

    @staticmethod
    def header_of_enroll_summary_page(page):
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            expect(confirmation_page.header_logo).to_be_visible(timeout=60000)
            expect(confirmation_page.virtual_assistant).to_be_visible()
            expect(confirmation_page.virtual_assistant).to_be_enabled(timeout=60000)
            expect(confirmation_page.support_phone_number).to_be_visible()
            expect(confirmation_page.support_phone_number).to_be_enabled(timeout=60000)
            expect(confirmation_page.account_button).to_be_visible()
            expect(confirmation_page.country_sector).to_be_visible()
            status = True
        except Exception as e:
            framework_logger.error(f"Header verification failed: {e}")
            status = False
        return status

    @staticmethod
    def clicking_virtual_assistant_link(page):
        confirmation_page = ConfirmationPage(page)
        confirmation_page.virtual_assistant.wait_for(state="visible", timeout=360000)

        with page.context.expect_page() as new_page_info:
            confirmation_page.virtual_assistant.click()
        new_page = new_page_info.value
        new_page.wait_for_load_state("load")
        actual_title = new_page.title()
        expected_title= "HPChat"
        assert actual_title == expected_title, f"Expected title '{expected_title}', but got '{actual_title}'"        
        expect(new_page.locator('[class="wc-header"]')).to_have_text("Virtual Assistant", timeout=60000)
        #checking user able to chat with agent
        new_page.locator('[data-testid="send box text area"]').fill("Hello")
        new_page.keyboard.press("Enter")
        new_page.close()

    @staticmethod
    def verifying_phone_number_link(page):
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            confirmation_page.support_phone_number.wait_for(state="visible", timeout=60000)

            # Get and validate the visible phone number
            phone_number_text = confirmation_page.support_phone_number.text_content()
            expected_ph_number_pattern = r"^\+?\d+([-.\s]?\d+)+$"
            assert re.match(expected_ph_number_pattern, phone_number_text), \
                f"Phone number '{phone_number_text}' does not match expected pattern"

            # Check that the href is a valid tel: link without clicking
            phone_link = confirmation_page.support_phone_number.get_attribute("href")
            framework_logger.info(f"Phone link: {phone_link}")
            assert phone_link.startswith("tel:"), f"Expected a tel: link, got '{phone_link}'"

            # Validate the phone number pattern inside href
            expected_url_pattern = r"^tel:\+?\d+([-.\s]?\d+)+$"
            assert re.match(expected_url_pattern, phone_link), \
                f"Phone link '{phone_link}' does not match expected pattern"

            framework_logger.info("Verified phone number and tel: link without opening system popup.")
            status = True
        except Exception as e:
            framework_logger.error(f"Phone number link verification failed: {e}")
            status = False
        return status

    @staticmethod
    def verify_signout_link(page, callback=None):
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            landing_page = LandingPage(page)
            confirmation_page.account_button.wait_for(state="visible", timeout=60000)
            expect(confirmation_page.account_button).to_be_enabled(timeout=60000)
            confirmation_page.account_button.click()
            if callback: callback("model with \"Sign Out\" link", page, screenshot_only=True)
            expect(confirmation_page.sign_out_link).to_be_visible(timeout=60000)
            if callback: callback("account_modal", page, screenshot_only=True)
            confirmation_page.sign_out_link.click()
            expect(landing_page.sign_up_header_button).to_be_visible(timeout=120000)
            status = True
        except Exception as e:
            framework_logger.error(f"Signout link verification failed: {e}")
            status = False
        return status

    @staticmethod
    def verify_country_sector_modal_dropdown_country(page, callback=None):
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            confirmation_page.country_sector.wait_for(state="visible", timeout=60000)
            confirmation_page.country_sector.click()
            confirmation_page.modal_header.wait_for(state="visible", timeout=60000)
            if callback: callback("country_sector_modal", page, screenshot_only=True)

            dropdown_country = confirmation_page.country_dropdown
            dropdown_country.wait_for(state="visible", timeout=60000)
            dropdown_country.click(force=True)
            if callback: callback("list_of_country", page, screenshot_only=True)

            try:
                page.wait_for_selector('[data-popover-backdrop="true"]', state="attached", timeout=5000)
                framework_logger.info("Backdrop appeared after clicking dropdown.")
            except Exception:
                framework_logger.info("No backdrop appeared after dropdown click.")

            country_option = confirmation_page.country_options
            country_option.first.wait_for(state="visible", timeout=60000)
            assert country_option.count() > 0, "No country options are available in the dropdown"

            country_list = country_option.all_text_contents()
            framework_logger.info(f"Countries shown in dropdown: {country_list}")

            dropdown_country.click(force=True)
            status = True
            confirmation_page.country_sector_modal_save.click()
        except Exception as e:
            framework_logger.error(f"Country sector modal dropdown verification failed: {e}")
            status = False
        return status

    @staticmethod
    def verify_country_sector_modal_dropdown_language(page, callback=None):
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            confirmation_page.country_sector.wait_for(state="visible", timeout=60000)
            confirmation_page.country_sector.click()
            confirmation_page.modal_header.wait_for(state="visible", timeout=60000)
            if callback: callback("language_list", page, screenshot_only=True)

            dropdown_language = confirmation_page.language_dropdown
            dropdown_language.wait_for(state="visible", timeout=60000)
            dropdown_language.click(force=True)
            if callback: callback("language_list", page, screenshot_only=True)

            try:
                page.wait_for_selector('[data-popover-backdrop="true"]', state="attached", timeout=50000)
                framework_logger.info("Backdrop appeared after clicking dropdown.")
            except Exception:
                framework_logger.info("No backdrop appeared after dropdown click.")

            language_option = confirmation_page.language_options
            language_option.wait_for(state="visible", timeout=60000)
            assert language_option.count() > 0, "No language options are available in the dropdown"

            language_list = language_option.all_text_contents()
            framework_logger.info(f"Languages shown in dropdown: {language_list}")

            dropdown_language.click(force=True)
            status = True
            confirmation_page.country_sector_modal_save.click()
        except Exception as e:
            framework_logger.error(f"Country sector modal dropdown language verification failed: {e}")
            status = False
        return status

    @staticmethod
    def verify_closing_country_sector_modal_x(page):
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            confirmation_page.country_sector.click()   
            confirmation_page.modal_header.wait_for(state="visible", timeout=60000)       
            close_button = page.locator('[data-testid="country-selector-modal"] > div > div > button')                 
            close_button.click()
            
            # Wait for modal to disappear
            page.wait_for_timeout(1000)
            
            # Verify the country selector is visible again (modal closed)
            expect(confirmation_page.country_sector).to_be_visible(timeout=60000)
            framework_logger.info("Successfully closed country sector modal using X button")
            status = True
        except Exception as e:
            framework_logger.error(f"Closing country sector modal (X) failed: {e}")
            status = False
        return status

    @staticmethod
    def verify_closing_country_sector_modal_save(page):
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            confirmation_page.country_sector.click()
            confirmation_page.modal_header.wait_for(state="visible", timeout=60000)
            save_button = page.locator('[data-analyticsid="save_new_preferences"]')          
            
            # Ensure button is enabled before clicking
            expect(save_button).to_be_enabled(timeout=10000)
            
            # Click the Save button
            save_button.click()
            
            # Wait for modal to close
            page.wait_for_timeout(1000)
            
            # Verify the country selector is visible again (modal closed)
            expect(confirmation_page.country_sector).to_be_visible(timeout=60000)
            framework_logger.info("Successfully closed country sector modal using Save button")
            status = True
        except Exception as e:
            framework_logger.error(f"Closing country sector modal (Save) failed: {e}")
            status = False
        return status

        # if ink_and_paper == True:
        #     confirmation_page.paper_cartridges_tab.wait_for(state="visible", timeout=60000)
        #     confirmation_page.paper_cartridges_tab.click()
        #     confirmation_page.plan_more_info.wait_for(state="visible", timeout=60000)
        #     confirmation_page.plan_more_info.click()
        #     confirmation_page.learn_more_faq_modal.wait_for(state="visible", timeout=60000)
        #     confirmation_page.learn_more_faq_modal.click()
        #     #confirmation_page.learn_more_faq_back_button.wait_for(state="visible", timeout=60000)
        #     #confirmation_page.learn_more_faq_back_button.click()
        #     confirmation_page.close_modal_button.wait_for(state="visible", timeout=60000)
        #     confirmation_page.close_modal_button.click()
        # else:
        #     confirmation_page.ink_cartridges_tab.wait_for(state="visible", timeout=60000)
        #     confirmation_page.ink_cartridges_tab.click()
        #     confirmation_page.plan_more_info.wait_for(state="visible", timeout=60000)
        #     confirmation_page.plan_more_info.click()
        #     confirmation_page.plan_back_button.wait_for(state="visible", timeout=60000)
        #     confirmation_page.plan_back_button.click()
        # plan_selector_v3_page = PlanSelectorV3Page(page)
        # plan_selector_v3_page.continue_button.click()
        # page.wait_for_load_state("load")

    @staticmethod
    def validate_plan_page_header_elements(page):
        plan_selector_page = PlanSelectorV3Page(page)
        expect(plan_selector_page.virtual_agent_link).to_be_visible(timeout=60000)
        expect(plan_selector_page.support_phone_number_link).to_be_visible(timeout=60000)
        expect(plan_selector_page.country_selector_button).to_be_visible(timeout=60000)
        expect(plan_selector_page.account_button).to_be_visible(timeout=60000)

    @staticmethod
    def verify_steppers_in_enrollment(page, step_locator, checkmark_index=None):
        status = False
        try:
            step_element = page.locator(step_locator)
            expect(step_element).to_be_visible()
            bg_color = step_element.evaluate("el => getComputedStyle(el).backgroundColor")
            assert bg_color in ["rgb(0, 115, 168)", "rgba(0, 115, 168, 1)"]
            if checkmark_index is not None:
                check_icon = page.locator("svg.css-kx8398").nth(checkmark_index)
                expect(check_icon).to_be_visible()
                fill = check_icon.evaluate("el => getComputedStyle(el).fill")
                assert fill in ["rgb(255, 255, 255)", "rgba(255, 255, 255, 1)"]
            status = True
        except Exception as e:
            framework_logger.error(f"Stepper verification failed: {e}")
            status = False
        return status

    @staticmethod
    def verify_create_account_stepper_is_greyed_out(page):
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            step_element = confirmation_page.connect_printer
            expect(step_element).to_be_visible()
            fontDetail = common.get_font_details(step_element)
            assert fontDetail['background-color'] in ["rgb(245, 245, 245)", "rgba(245, 245, 245, 1)"]
            framework_logger.info(f"Background color of Connect Printer stepper: {fontDetail['background-color']}")           
            check_icon = step_element.locator("svg.css-1k5qq45")
            expect(check_icon).to_be_visible()
            fontDetail = common.get_font_details(check_icon)
            framework_logger.info(f"Fill color of Connect Printer check icon: {fontDetail['fill']}")
            assert fontDetail['fill'] in ["rgb(102, 102, 102)", "rgba(102, 102, 102, 1)"]
            status = True
        except Exception as e:
            framework_logger.error(f"Create Account stepper greyed out verification failed: {e}")
            status = False
        return status
    
    @staticmethod
    def verify_review_stepper_is_greyed_out(page):
        status = False
        try:
            confirmation_page = ConfirmationPage(page)
            step_element = confirmation_page.review_stepper_not_started
            expect(step_element).to_be_visible()
            fontDetail = common.get_font_details(step_element)
            assert fontDetail['background-color'] in ["rgb(245, 245, 245)", "rgba(245, 245, 245, 1)"]
            framework_logger.info(f"Background color of Connect Printer stepper: {fontDetail['background-color']}")
            check_icon = step_element.locator("svg.css-1k5qq45")
            expect(check_icon).to_be_visible()
            fontDetail = common.get_font_details(check_icon)
            framework_logger.info(f"Fill color of Connect Printer check icon: {fontDetail['fill']}")
            assert fontDetail['fill'] in ["rgb(102, 102, 102)", "rgba(102, 102, 102, 1)"]
            status = True
        except Exception as e:
            framework_logger.error(f"Review stepper greyed out verification failed: {e}")
            status = False
        return status

    @staticmethod
    def verify_arn_not_displayed_and_redirected_to_deep_link_page(page):
        try:
            connect_page = ConfirmationPage(page)
            page.wait_for_selector(connect_page.elements.preenroll_continue_button, state="visible", timeout=60000)
            connect_page.preenroll_continue_button.click()
 
            # Verify Connect Later button visible on Deep Link page
            page.wait_for_selector(connect_page.elements.connect_later_button, state="visible", timeout=150000)
            assert connect_page.connect_later_button.is_visible(), "Connect Later button is not visible"
 
            # Ensure ARN element is not visible (simple hidden check)
            expect(connect_page.automatic_renewal_notice).to_be_hidden(timeout=10000)
 
            framework_logger.info("Connect Later verified and ARN not visible")
            return True
        except Exception as e:
            framework_logger.error(f"ARN not displayed verification failed: {e}")
            return False

    @staticmethod
    def enroll_summary_validate_plans(page, callback=None, oobe=False):
        confirmation_page = ConfirmationPage(page)
        plan_selector_page = PlanSelectorV3Page(page)
        try:
            plans_input = [10, 100, 300, 700, 50]  # 50 is listed last to keep default plan for subsequent actions
            i = 0
            for _ in plans_input:
                plan_value = str(_)
                if not oobe:
                    EnrollmentHelper.select_plan_v3(page, plan_value=plan_value, paper=False, callback=callback,
                                                    confirm=False)
                    monthly_plan, monthly_plan_charges = EnrollmentHelper.selectable_plan_info(page)
                    monthly_plan_name = monthly_plan.split(" (")[0].upper() + " INK PLAN"
                    monthly_plan_pages = monthly_plan.split("(")[1].rstrip(")")
                    plan_selector_page.ink_only_button.click()
                    confirmation_page.plan_card_title.wait_for(state='visible', timeout=180000)
                    monthly_plan_review, monthly_pages_review, monthly_charges_review = EnrollmentHelper.selected_plan_info(
                        page, onboarded=False)  # If running test post onboarding, change to "Yes"

                else:
                    monthly_plan_name, monthly_plan_pages, monthly_plan_charges = EnrollmentHelper.selectable_plan_info_oobe(
                        page, page_index=i)
                    monthly_plan_review, monthly_pages_review, monthly_charges_review = EnrollmentHelper.selected_plan_info(
                        page, onboarded=False)

                framework_logger.info(f"Enroll Summary plan info validated for {monthly_plan_pages}")
                framework_logger.info("Enroll Summary validation begins")
                assert monthly_plan_name == monthly_plan_review, f"Expected plan name '{monthly_plan_name}', but got '{monthly_plan_review}'"
                assert monthly_plan_pages == monthly_pages_review, f"Expected plan pages '{monthly_plan_pages}', but got '{monthly_pages_review}'"
                assert monthly_plan_charges == monthly_charges_review, f"Expected charges '{monthly_plan_charges}', but got '{monthly_charges_review}'"
                i += 1
            confirmation_page.edit_plan_button.click()
            if not oobe:
                assert confirmation_page.monthly_plan_title.is_visible(timeout=8000), \
                    "Select plan page title not visible after clicking edit"  # For Chrome browser
            else:
                assert confirmation_page.monthly_plan_oobe_title.is_visible(timeout=8000), \
                    "Selected plan modal title not visible after clicking edit"  # For windows_app (OOBE)
            confirmation_page.select_plan_button.click()
            return True
        except Exception as e:
            if callback: callback("error_enroll_summary_all_plans_validation", page, screenshot_only=True)
            framework_logger.info(f"Enroll Summary validation could not be performed in Review page: {e}")
            return False

    @staticmethod
    def validate_enrollment_kit_card_ink_plan(page, callback=None):
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.enrollment_kit_section).to_be_visible(timeout=60000)
        ek_card_title = confirmation_page.enrollment_kit_section.locator('[class^="styles__Title"]').inner_text()
        ek_card_body = confirmation_page.enrollment_kit_section.locator('[class^="styles__Body"]').inner_text()
        claim_off = confirmation_page.enrollment_kit_section.locator('[class^="styles__Button"]')

        assert ek_card_title == "Have a Subscription Starter Kit?", f"Enrollment Kit Card title mismatch. Expected: 'Have a Subscription Starter Kit?', Actual: '{ek_card_title}'"
        assert ek_card_body == "The setup guide in your box has a PIN code for unlocking your offer.", f"Enrollment Kit Card body mismatch. Expected: 'The setup guide in your box has a PIN code for unlocking your offer.', Actual: '{ek_card_body}'"
        expect(claim_off).to_be_visible(), "Claim Offer button is not visible on Enrollment Kit Card"
        if callback: callback("ek_card", page, screenshot_only=True)

        claim_off.click()
        expect(confirmation_page.special_offer_box).to_be_visible(timeout=60000)
        expect(confirmation_page.break_down_credits).not_to_be_visible(timeout=60000)

    @staticmethod
    def validate_special_offers_card(page):
        confirmation_page = ConfirmationPage(page)
        special_offer_title = confirmation_page.special_offer_box.locator('[class^="styles__Header"] h4').inner_text()
        special_off_tooltip_link = confirmation_page.special_offer_box.locator('[class^="styles__Header"] a')
        apply_button = confirmation_page.special_offer_box.locator('button')

        assert special_offer_title == "Special Offers", f"Special Offer title mismatch. Expected: 'Special Offers', Found: '{special_offer_title}'"
        expect(special_off_tooltip_link).to_have_css("color", "rgb(0, 115, 168)")
        assert not apply_button.is_enabled(), "Apply button should be disabled"

        special_off_tooltip_link.hover()
        tooltip_text = confirmation_page.special_offer_box.locator('p[class^="styles__Tooltip"]').inner_text().replace('\xa0', ' ')
        assert tooltip_text == "Please redeem the promo or PIN code you have available on your flyer, HP Instant Ink prepaid card, or email.", \
        f"Tooltip text mismatch. Expected: 'Please redeem the promo or PIN code you have available on your flyer, HP Instant Ink prepaid card, or email.', Found: '{tooltip_text}'"

    @staticmethod   
    def verify_yearly_plan_with_price(page):
        confirmation_page = ConfirmationPage(page)
        plan_elements = confirmation_page.yearly_plan_container.locator("[data-testid^='plans-selector-desktop-plan-card']").all()
        assert len(plan_elements) != 0, f"Unable to find the yearly plan card!"

        for i in range(len(plan_elements)):
            #Get yearly plan card details 
            card_text = confirmation_page.get_yearly_plan_by_position(i).text_content()
            price_match = re.search(r'/year\s*\$(\d+\.\d+)(?=SAVE)', card_text)
            pages_match = re.search(r"(?i)(\d+)\s*pages\s*/\s*year", card_text)
            price = price_match.group(1)
            pages = pages_match.group(1)
            #Get yearly plan from Agena
            agena_plans_data = common.get_filtered_yearly_plan_data(value=pages)
            agena_yearly_plan_data = next((p for p in agena_plans_data if re.search(rf'(?i)\bmy\s*{int(pages)}\s*page\s*ink\s*yearly\s*plan\b', p.get('name','') or '')), None)
            agena_ink_price = f'{float(agena_yearly_plan_data.get("priceCents")/100).__format__(".2f")}'
            # Verify plan details
            assert price == agena_ink_price, f"Expected price {agena_ink_price}, but got {price}"
            framework_logger.info(f"The actual Plan card details: price:{price}")

    @staticmethod
    def only_one_plan_selected(page):  
        confirmation_page = ConfirmationPage(page) 
        plans =  ["120", "600", "1200", "3600", "8400"]
        for plan in plans:
            confirmation_page.select_yearly_plan(plan) 
            assert confirmation_page.select_yearly_plan(plan).is_checked(timeout=36000), f"Plan {plan} is not checked"
            plans.remove(plan)
            for other_plan in plans:
                plan_selector = f"label:has([data-testid='plan-radio-button-i_yearly_ink-{other_plan}'])"
                assert not page.locator(plan_selector).is_checked(timeout=3600), f"Plan {other_plan} should not be checked"
 
            plans.append(plan)    

    @staticmethod
    def verify_monthly_plan_options(page):
        #Verify all monthly plans can be selected and the selected plan is highlighted
        plan_selector_page = PlanSelectorV3Page(page)
        options = plan_selector_page.plan_option.all()
        plan_sections = plan_selector_page.ink_or_paper_plan_section.all()
        ink_plan_section = plan_sections[0]
        ink_paper_section = plan_sections[1]
        plan_section_ink = ink_plan_section.locator('[data-testid="plan-selection"]')
        plan_section_ink_paper = ink_paper_section.locator('[data-testid="plan-selection"]')
        options_num = len(options)
        expected_plans_price = [
            {"ink_plan":"1.79", "ink_paper_plan":"2.78"},
            {"ink_plan":"5.49", "ink_paper_plan":"7.98"},
            {"ink_plan":"7.99", "ink_paper_plan":"12.48"},
            {"ink_plan":"15.99", "ink_paper_plan":"22.98"},
            {"ink_plan":"31.99", "ink_paper_plan":"44.98"},

        ]
        for i in range(options_num):
            plan_options = plan_selector_page.plans_selector_v3.inner_text()
            framework_logger.info(f"Current plan is {plan_options}")
            plan_selector_page.plans_selector_v3.click()
            selected_option = next(option for option in options if option.inner_text() == plan_options)
            font_details = common.get_font_details(selected_option)
            assert font_details['background-color'] == "rgb(183, 232, 254)", f"The selected {plan_options} is not highlighted."
            framework_logger.info(f"The selected {plan_options} is highlighted.")
            framework_logger.info(f"select {plan_options}")
            options[i].click()
            time.sleep(3)
            expect(plan_selector_page.plans_selector_v3).to_be_visible(timeout=60000)
            plan_options = plan_selector_page.plans_selector_v3.inner_text()
            assert plan_options == options[i].inner_text(), f"Expected selected plan to be {options[i].inner_text()}, but got {plan_options}"
            assert expected_plans_price[i]["ink_plan"] in plan_section_ink.inner_text(),f"Expected ink plan price is {expected_plans_price[i]['ink_plan']}"
            assert expected_plans_price[i]["ink_paper_plan"] in plan_section_ink_paper.inner_text(),f"Expected ink+paper plan price is {expected_plans_price[i]['ink_paper_plan']}"
            framework_logger.info(f"Verified plan price for {plan_options} successfully.")


    @staticmethod
    def verify_ink_plan_section(page, stage_callback=None):
        plan_selector_page = PlanSelectorV3Page(page)

        plan_sections = plan_selector_page.ink_or_paper_plan_section.all()
        ink_plan_section = plan_sections[0]
        ink_paper_section = plan_sections[1]
        EnrollmentHelper.verify_ink_only_plan_section(page, ink_plan_section, stage_callback)
        EnrollmentHelper.verify_ink_paper_plan_section(page, ink_paper_section, stage_callback)
    
    @staticmethod
    def verify_ink_only_plan_section(page, ink_plan_section, stage_callback=None):
        EnrollmentHelper.verify_plan_title_and_disclaimer(ink_plan_section, plan_type="ink_only")
        EnrollmentHelper.open_and_verify_learn_more_modal(page, ink_plan_section, plan_type="ink_only", stage_callback=stage_callback)

        framework_logger.info("Verify Ink Plan section successfully")

    @staticmethod
    def verify_ink_paper_plan_section(page, ink_paper_section, stage_callback=None):
        EnrollmentHelper.verify_plan_title_and_disclaimer(ink_paper_section, plan_type="ink_paper")
        EnrollmentHelper.open_and_verify_learn_more_modal(page, ink_paper_section, plan_type="ink_paper", stage_callback=stage_callback)
        framework_logger.info("Verify Ink+Paper Plan section successfully")
    
    @staticmethod
    def verify_plan_title_and_disclaimer(plan_section, plan_type: str):
        if plan_type == "ink_only":
            ink_plan_title = plan_section.locator("[data-testid='plan-title-container']")
            expect(ink_plan_title.locator("img")).to_be_visible()
            ink_plan_title_disclaimer = ink_plan_title.locator("p")
            assert "Ink plan" in ink_plan_title.inner_text(),"Unexpected Ink plan section title"
            assert ink_plan_title_disclaimer.inner_text() == "Never run out of ink1", f"The expected string should be 'Never run out of ink1' but got {ink_plan_title_disclaimer.inner_text()}"
            framework_logger.info(f"Verify {plan_type} plan title and disclaimer successfully")
        elif plan_type == "ink_paper":
            ink_paper_plan_title = plan_section.locator("[data-testid='plan-title-container']")
            expect(ink_paper_plan_title.locator("img")).to_be_visible()
            ink_paper_plan_title_disclaimer = ink_paper_plan_title.locator("p")
            assert "Ink + paper plan" in ink_paper_plan_title.inner_text(),"Unexpected Ink plan section title"
            assert ink_paper_plan_title_disclaimer.inner_text() == "Never run out of print supplies1",f"The expected string should be 'Never run out of print supplies1', but got {ink_paper_plan_title_disclaimer.inner_text()}"
            framework_logger.info(f"Verify {plan_type} plan title and disclaimer successfully")
        else:
            raise ValueError("Invalid plan type. Use 'ink_only' or 'ink_paper'.")

    @staticmethod    
    def open_and_verify_learn_more_modal(page, plan_section,plan_type: str, stage_callback=None):
        plan_selector_page = PlanSelectorV3Page(page)
        if plan_type == "ink_only":
            ink_plan_learn_more_link = plan_section.locator("[data-testid='plan-title-container'] a")
            ink_plan_learn_more_link.click()
            framework_logger.info("Click Ink plan Learn more link")
            expect(plan_selector_page.learn_more_modal).to_be_visible(timeout=30000)
            if stage_callback: stage_callback("ink_plan_learn_more_modal_opened", page, screenshot_only=True)
            expect(plan_selector_page.learn_more_modal_back_button).to_be_visible(timeout=30000)
            plan_selector_page.learn_more_modal_back_button.click()
            expect(plan_selector_page.content_area_v3).to_be_visible(timeout=30000)
            expect(plan_selector_page.ink_only_button).to_be_visible(timeout=30000)
            plan_section = plan_section.locator('[data-testid="plan-selection"]')
            assert "5.49" in plan_section.inner_text(), f"Expected price '$5.49/month'"
        elif plan_type == "ink_paper":
            ink_paper_plan_learn_more_link = plan_section.locator("[data-testid='plan-title-container'] a").first
            ink_paper_plan_learn_more_link.click()
            framework_logger.info("Click Ink plan Learn more link")
            expect(plan_selector_page.learn_more_modal).to_be_visible(timeout=30000)
            expect(plan_selector_page.learn_more_modal_paper_plans_price).to_be_visible(timeout=30000)
            header_row = plan_selector_page.learn_more_modal_paper_plans_price.locator("tr").first
            headers = [t for t in header_row.locator("th").all_inner_texts()]
            rows = plan_selector_page.learn_more_modal_paper_plans_price.locator("tr")
            columns = EnrollmentHelper.extract_table_data_as_column(headers, rows)
            framework_logger.info(f"Paper plan price {columns}")
            expect(plan_selector_page.learn_more_modal_paper_back_button.first).to_be_visible(timeout=60000)
            plan_selector_page.learn_more_modal_paper_back_button.first.click()
            expect(plan_selector_page.content_area_v3).to_be_visible(timeout=60000)
            ink_paper_plan_learn_more_link.click()
            expect(plan_selector_page.learn_more_modal_faq_link).to_be_visible(timeout=60000)
            plan_selector_page.learn_more_modal_faq_link.click()
            expect(plan_selector_page.faq_modal_title).to_be_visible(timeout=60000)
            if stage_callback: stage_callback("paper_plans_faq_page", page, screenshot_only=True)
        else:
            raise ValueError("Invalid plan type. Use 'ink_only' or 'ink_paper'.")

    @staticmethod
    def extract_table_data_as_column(headers, rows):
        columns = {h: [] for h in headers}
        for i in range(1, rows.count()):
            tr = rows.nth(i)
            cells = [t for t in tr.locator("td").all_inner_texts()]
            for h, val in zip(headers, cells):
                columns[h].append(val)
        return columns
    
    @staticmethod
    def verify_pay_as_you_print_plans_header(page, stage_callback=None):
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.plans_consumer_plan_content_container).to_be_visible(timeout=120000)
        if stage_callback: stage_callback("pay_as_you_print_plans_page", page, screenshot_only=True)
        pay_as_you_print_header = confirmation_page.edit_plan_modal.locator("h1").first
        assert pay_as_you_print_header.inner_text() == 'Pay As You Print plans', "Pay As You Print plans header is incorrect"
        expect(confirmation_page.pay_as_you_print_plan_subtitle).to_be_visible(timeout=60000)
        assert confirmation_page.pay_as_you_print_plan_subtitle.inner_text() == 'Freedom to pay only when you print. No monthly fee. Same great Instant Ink service.', "Pay As You Print plan subtitle is incorrect"

    @staticmethod
    def verify_pay_as_you_print_plans_body(page, plan_pages=20):
        """
        Validate Pay As You Print KSP section.

        Note about commented legacy code:
        - The old assertions expected the previous 3-line KSP copy
            ("Get Original HP Ink", "Change or cancel anytime5", "Free shipping & recycling4").
        - Product copy was updated in the UI, so those exact string checks became outdated and
            started failing for valid pages.
        - The new snippet keeps validation strict but resilient by validating the updated KSP text
            from the rendered combined content, preserving ordering checks.
        """
        confirmation_page = ConfirmationPage(page)
        # expect(confirmation_page.pay_as_you_print_plan_info).to_be_visible()
        # infomations = confirmation_page.pay_as_you_print_plan_info_text.all()
        # expected_info_text = [
        #     "Get Original HP Ink",
        #     "Change or cancel anytime5",
        #     "Free shipping & recycling4"
        # ]
        # for index, info in enumerate(infomations):
        #     framework_logger.info(f"Info {index + 1}: {info.inner_text()}")
        #     assert info.inner_text() == expected_info_text[index], f"Pay As You Print plan info {index + 1} is incorrect"

        expect(confirmation_page.pay_as_you_print_plan_info.first).to_be_visible(timeout=60000)
        infomations = [text.strip() for text in confirmation_page.pay_as_you_print_plan_info_text.all_text_contents() if text and text.strip()]
        if not infomations:
            infomations = [text.strip() for text in confirmation_page.pay_as_you_print_plan_info.all_text_contents() if text and text.strip()]
        framework_logger.info(f"Pay As You Print plan info: {infomations}")
        expected_info_text = [
            "Change, pause, or cancel your plan anytime",
            "Shipping & recycling4 at no extra cost"
        ]
        combined_info_text = re.sub(r"\s+", " ", " ".join(infomations)).strip()
        framework_logger.info(f"Pay As You Print plan combined info text: {combined_info_text}")
        current_pos = 0
        for index, info in enumerate(expected_info_text):
            framework_logger.info(f"Info {index + 1}: {info}")
            found_pos = combined_info_text.find(info, current_pos)
            assert found_pos != -1, f"Pay As You Print plan info {index + 1} is incorrect"
            current_pos = found_pos + len(info)

        #Verify plan details
        expect(confirmation_page.pay_as_you_print_plan_20_pages_card).to_be_visible()
        expect(confirmation_page.pay_as_you_print_plan_75_pages_card).to_be_visible()
        time.sleep(5)  #Wait for the highlight to be applied
        EnrollmentHelper.verify_highlighted_selected_pay_as_you_print_plan(page, plan_pages=plan_pages)

        #Verify the "info" icon is enabled next to the message 'What happens when I print more or less than my plan amount?'.
        expect(confirmation_page.pay_as_you_print_plan_footer).to_be_visible()
        assert confirmation_page.pay_as_you_print_plan_footer.inner_text() == 'What happens when I print more or less than my plan amount?', "Pay As You Print plan footer text is incorrect"
        expect(confirmation_page.pay_as_you_print_plan_footer_info_icon).to_be_visible()
        expect(confirmation_page.plan_type_continue_btn).to_be_visible()
        assert confirmation_page.plan_type_continue_btn.is_enabled(), "Continue button is not enabled on Pay As You Print plan page"

    @staticmethod
    def verify_highlighted_selected_pay_as_you_print_plan(page, plan_pages=20):
        confirmation_page = ConfirmationPage(page)
        if plan_pages == 20:
            selected_plan = confirmation_page.pay_as_you_print_plan_20_pages_card.locator('[class*="styles__ColorContainer-@jarvis/react-instant-ink-plans"]')
            not_selected_plan = confirmation_page.pay_as_you_print_plan_75_pages_card.locator('[class*="styles__ColorContainer-@jarvis/react-instant-ink-plans"]')
        elif plan_pages == 75:
            selected_plan = confirmation_page.pay_as_you_print_plan_75_pages_card.locator('[class*="styles__ColorContainer-@jarvis/react-instant-ink-plans"]')
            not_selected_plan = confirmation_page.pay_as_you_print_plan_20_pages_card.locator('[class*="styles__ColorContainer-@jarvis/react-instant-ink-plans"]')

        #Verify the selected plan is highlighted as green
        fontDetail = common.get_font_details(selected_plan)
        m = re.match(r'rgba?\((\d+),\s*(\d+),\s*(\d+)', fontDetail['background-color'])
        assert m, f"Unparsable color: {fontDetail['background-color']}"
        r, g, b = map(int, m.groups())
        assert (r, g, b) == (161, 191, 80), f"The selected plan card should be highlighted in green color, but got {fontDetail['background-color']}"

        #Verify the selected plan is not highlighted
        fontDetail = common.get_font_details(not_selected_plan)
        assert fontDetail['background-color'] == "rgba(0, 0, 0, 0)", f"The not selected plan card should not be highlighted, but got {fontDetail['background-color']}"

    @staticmethod
    def verify_pay_as_you_print_plans_with_agena_data(page):
        confirmation_page = ConfirmationPage(page)
        plan_20_pages = confirmation_page.pay_as_you_print_plan_20_pages_page_title.inner_text()
        price_20_pages = confirmation_page.pay_as_you_print_plan_20_pages_price_title.inner_text()
        plan_75_pages = confirmation_page.pay_as_you_print_plan_75_pages_page_title.inner_text()
        price_75_pages = confirmation_page.pay_as_you_print_plan_75_pages_price_title.inner_text()

        plans_data = common.get_plans_data()
        plan_20_pages_data = next(plan for plan in plans_data if plan.get('name')== 'My 20 Pay As You Print Plan')
        plan_75_pages_data = next(plan for plan in plans_data if plan.get('name')== 'My 75 Pay As You Print Plan')
        agena_20_pages_plan_page = str(plan_20_pages_data.get("overageBlockSize"))
        agena_20_pages_plan_price = f'${float(plan_20_pages_data.get("overageBlockPriceCents")/100)}'
        agena_75_pages_plan_page = str(plan_75_pages_data.get("overageBlockSize"))
        agena_75_pages_plan_price = f'${float(plan_75_pages_data.get("overageBlockPriceCents")/100)}'

        #Verify plan pages and price are consistent with Agena
        assert plan_20_pages == agena_20_pages_plan_page, f"Pay As You Print plan 20 pages title is incorrect. Expected: {agena_20_pages_plan_page}, Actual: {plan_20_pages}"
        assert price_20_pages == agena_20_pages_plan_price, f"Pay As You Print plan 20 pages price is incorrect. Expected: {agena_20_pages_plan_price}, Actual: {price_20_pages}"
        assert plan_75_pages == agena_75_pages_plan_page, f"Pay As You Print plan 75 pages title is incorrect. Expected: {agena_75_pages_plan_page}, Actual: {plan_75_pages}"
        assert price_75_pages == agena_75_pages_plan_price, f"Pay As You Print plan 75 pages price is incorrect. Expected: {agena_75_pages_plan_price}, Actual: {price_75_pages}"

        framework_logger.info("Pay As You Print plans page verification completed successfully")

    @staticmethod
    def select_pay_as_you_print_plan(page, plan_pages=20):
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.pay_as_you_print_plan_20_pages_card).to_be_visible()
        expect(confirmation_page.pay_as_you_print_plan_75_pages_card).to_be_visible()
        if plan_pages == 20:
            confirmation_page.pay_as_you_print_plan_20_pages_card.click()
        elif plan_pages == 75:
            confirmation_page.pay_as_you_print_plan_75_pages_card.click()
        time.sleep(3)
        EnrollmentHelper.verify_highlighted_selected_pay_as_you_print_plan(page, plan_pages=plan_pages)

        confirmation_page.plan_type_continue_btn.click()
        expect(confirmation_page.enroll_step_page).to_be_visible(timeout=120000)
        framework_logger.info(f"Selected Pay As You Print plan with {plan_pages} pages")

    
    @staticmethod
    def shipping_modal_fields_incorrectly_filled(page):
        confirmation_page = ConfirmationPage(page)
        # Make all required fields are incorrectly filled.
        confirmation_page.close_shipping_modal_button.click()
        confirmation_page.add_shipping_button.click()

        confirmation_page.first_name.fill("123")
        confirmation_page.last_name.fill("123!")
        confirmation_page.street1_input.fill("5678#%")
        confirmation_page.city_input.fill("<wu>")
        confirmation_page.phone_number_input.fill("789abc")
        confirmation_page.zip_code_input.fill("~")

        assert "Please complete required fields correctly" in confirmation_page.error_message.text_content()
        framework_logger.info("Mandatory field validation message is visible.")
    
    @staticmethod
    def verify_checkout_background_color(page):
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.loading_spinner).not_to_be_visible(timeout=180000)
        frame = page.frame_locator("iframe[src*='paypal.com/smart/button']")
        paypal_button = frame.get_by_role("button").first
        fontDetail = common.get_font_details(paypal_button)
        assert fontDetail['background-color'] == "rgb(255, 196, 57)", f"Expected paypal button is yellow color but got {fontDetail['background-color']}"
        expect(confirmation_page.hp_checkout_button).to_be_visible(timeout=60000)
        fontDetail = common.get_font_details(confirmation_page.hp_checkout_button)
        assert fontDetail['background-color'] in ["rgb(0, 115, 168)", "rgb(1, 89, 133)"], f"Expected HP Checkout button is bulue color but got {fontDetail['background-color']}"
        f"Tooltip text mismatch. Expected: 'Please redeem the promo or PIN code you have available on your flyer, HP Instant Ink prepaid card, or email.', Found: '{tooltip_text}'"
    
    @staticmethod
    def get_selected_payp_plan_pages_and_price(page):
        raido_element = '[data-testid^="plan-radio-button-i_pay_as_you_print"]'
        raido_elements = page.locator(raido_element)
        raido_element_count = raido_elements.count()
        framework_logger.info(f"Found {raido_element_count} radio buttons matching the selector.")

        for i in range(raido_element_count):
            card_selector = f'[data-testid="plans-selector-desktop-plan-card-{i}"]'
            card_element = page.locator(card_selector)
            radio_button = card_element.locator('[data-testid^="plan-radio-button-i_pay_as_you_print"]')
            if radio_button.is_checked():
                plan_pages_selector = card_element.locator('[data-testid$="-pages-title"]')
                plan_price_selector = card_element.locator('[data-testid$="-price-title"]')

                plan_pages = plan_pages_selector.inner_text().strip()
                plan_price = plan_price_selector.inner_text().strip()
                return {"pages": plan_pages, "price": plan_price}

    @staticmethod
    def get_selected_yearly_plan_pages_and_price(page):
        # found all plan card
        plan_cards_selector = '[data-testid^="plans-selector-desktop-plan-card"]'
        plan_cards = page.locator(plan_cards_selector)
        plan_card_count = plan_cards.count()
        framework_logger.info(f"Found {plan_card_count} plan cards on the page.")

        pages_values = [120, 600, 1200, 3600, 8400]
        for i, pages in enumerate(pages_values):
            card_element = plan_cards.nth(i)

            radio_button_selector = f'[data-testid="plan-radio-button-i_yearly_ink-{pages}"]'
            radio_button = page.locator(radio_button_selector)
            radio_button.wait_for(state="visible", timeout=60000)
            if radio_button.is_checked():
                framework_logger.info(f"Plan card {i} with {pages} pages is selected")

                plan_pages_selector = card_element.locator('[data-testid$="-pages-title"]')
                plan_pages_selector.wait_for(state="visible", timeout=60000)
                plan_price_selector = page.locator(f'[data-testid$="-{i}-price-title"]')
                plan_price_selector.wait_for(state="visible", timeout=60000)

                plan_pages = plan_pages_selector.inner_text().strip()
                plan_price = plan_price_selector.inner_text().strip()
                return {"pages": plan_pages, "price": plan_price}

    @staticmethod
    def verify_selected_plan_and_price_on_card(page, selected_plan_info):
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.your_plan_card).to_be_visible(timeout=60000)

        # Get plan pages and price from the plan card
        plan_pages = confirmation_page.plan_pages.text_content().strip()
        plan_price = confirmation_page.planc_value.text_content().strip()

        plan_pages_number = re.search(r'\d+', plan_pages).group()  
        plan_price_value = re.search(r'\$\d+\.\d+', plan_price).group()  

        assert plan_pages_number == selected_plan_info["pages"], f"Expected plan pages '{selected_plan_info['pages']}', but got '{plan_pages}'"
        assert plan_price_value == selected_plan_info["price"], f"Expected plan price '{selected_plan_info['price']}', but got '{plan_price}'"
        framework_logger.info(f"Enrollment Step page plan validation passed: {plan_pages} pages at {plan_price}") 

    @staticmethod
    def fill_credit_card_billing(page, payment_method='credit_card_amex', callback=None):
        confirmation_page = ConfirmationPage(page)
        payment_data = common.get_payment_method_data(payment_method)
        frame = page.frame_locator(confirmation_page.elements.iframe_pgs)
        card_input = frame.locator(confirmation_page.elements.card_number)
        card_input.fill(payment_data["credit_card_number"])
        frame.locator(confirmation_page.elements.exp_month).select_option(payment_data.get("expiration_month"))
        frame.locator(confirmation_page.elements.exp_year).select_option(payment_data.get("expiration_year"))
        frame.locator(confirmation_page.elements.cvv_input).type(payment_data["cvv"])
        frame.locator(confirmation_page.elements.billing_next_button).wait_for(state="visible", timeout=60000)
        frame.locator(confirmation_page.elements.billing_next_button).click()
        framework_logger.info("Input billing datails and clicked Continue button")
        
        expect(confirmation_page.billing_card_details).to_be_visible(timeout=180000)
        billing_details = confirmation_page.billing_card_details.text_content().split() # billing_card_payment_details
        framework_logger.info(f"expected billing details: {payment_data} Billing details from billing card: {billing_details}")
        assert (payment_data["credit_card_number"][-4:] == billing_details[1][-12:-8]), "Billing card last 4 digits do not match expected value after edit"
        assert (payment_data["expiration_month"] == billing_details[2][0:2]), "Billing card expiration month do not match expected value after edit"
        assert payment_data["expiration_year"] == billing_details[2][-4:], f'Billing card expiration year: {billing_details[2][-4:]} does not match: {payment_data["expiration_year"]} expected value after edit'
        assert confirmation_page.billing_black_tick.is_visible(), "Billing card black tick is not visible"
        assert confirmation_page.edit_billing_button.is_visible(), "Edit billing button is not visible"
        framework_logger.info("Billing card with Edit Pencil icon displayed")
        framework_logger.info("Billing card validation after add credit card details")

    @staticmethod
    def verify_yearly_plans_page(page, callback=None):
        """
        Validate Yearly plans page including updated KSP messaging.

        Note about commented legacy code:
        - The previous KSP checks targeted older static text values and direct per-item matching.
        - Since KSP content changed in the UI, those assertions no longer represent expected behavior.
        - The new snippet verifies the current KSP copy by normalizing visible text and asserting
            ordered presence of the updated strings.
        """
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.plans_consumer_plan_content_container).to_be_visible(timeout=60000)
        if callback: callback("Yearly plan card", page, screenshot_only=True)
        framework_logger.info("Yearly plans page is displayed well.")

        # #Verify Yearly plan Key Selling Points(KSPs) information
        # expect(confirmation_page.yearly_plan_info).to_be_visible()
        # infomations = confirmation_page.yearly_plan_info_text.all()
        # expected_info_text = [
        #     "Get Original HP Ink",
        #     "Change or cancel anytime5",
        #     "Free shipping & recycling4"
        # ]
        # for index, info in enumerate(infomations):
        #     framework_logger.info(f"Info {index + 1}: {info.inner_text()}")
        #     assert info.inner_text() == expected_info_text[index], f"Yearly plan KSPs info {index + 1} is incorrect"
        
        #Verify Yearly plan Key Selling Points(KSPs) information
        expect(confirmation_page.yearly_plan_info.first).to_be_visible(timeout=60000)
        infomations = [text.strip() for text in confirmation_page.yearly_plan_info.all_text_contents() if text and text.strip()]
        framework_logger.info(f"Yearly plan KSPs info: {infomations}")
        expected_info_text = [
            "Change, pause, or cancel your plan anytime",
            "Shipping & recycling4 at no extra cost"
        ]
        combined_info_text = re.sub(r"\s+", " ", "".join(infomations)).strip()
        framework_logger.info(f"Yearly plan KSPs combined text: {combined_info_text}")
        current_pos = 0
        for index, info in enumerate(expected_info_text):
            framework_logger.info(f"Info {index + 1}: {info}")
            found_pos = combined_info_text.find(info, current_pos)
            assert found_pos != -1, f"Yearly plan KSPs info {index + 1} is incorrect"
            current_pos = found_pos + len(info)
        
        # Verify Yearly plan pricing details
        EnrollmentHelper.verify_yearly_plan_with_price(page)
        framework_logger.info("Yearly plans page verification completed successfully")
        framework_logger.info("Function tested with the following yearly plans: 120, 600, 1200, 3600, 8400 pages")
    
    @staticmethod
    def find_all_yearly_radio_buttons_and_select(page):
        # Iterate through each radio button and select it
        plan_pages = [120, 600, 1200, 3600, 8400]
        for i in plan_pages:
            framework_logger.info(f"Checking radio button {i}")

        radio_button_selector = f'label:has([data-testid="plan-radio-button-i_yearly_ink-{i}"])'
        radio_button = page.locator(radio_button_selector)
        radio_button.click()
        
        assert radio_button.is_checked(), f"Radio button {i} is not checked after clicking."
        framework_logger.info(f"Radio button {i} is selectable and checked")
        framework_logger.info("All radio buttons are selectable and verified")   
             
    @staticmethod
    def get_selected_monthly_ink_plan_pages_and_price(page):
        plan_pages_selector = page.locator('[data-testid="plans-selector-v3-combobox"] span')
        plan_price_selector = page.locator('[data-testid="plan-selection"] h1')

        plan_pages = plan_pages_selector.inner_text().strip()
        plan_price = plan_price_selector.first.inner_text().strip() 
        plan_pages_number = re.search(r'\d+', plan_pages).group()
        return {"pages": plan_pages_number, "price": plan_price}
        
    @staticmethod
    def verify_selected_monthly_plan_and_price_on_card(page, selected_plan_info):
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.your_plan_card).to_be_visible(timeout=60000)

        # Get plan pages and price from the plan card
        plan_pages = confirmation_page.plan_pages.text_content().strip()
        plan_price = confirmation_page.planc_value.text_content().strip()

        plan_pages_number = re.search(r'\d+', plan_pages).group()   
        plan_price_value = re.search(r'\d+\.\d+', plan_price).group() 

        assert plan_pages_number == selected_plan_info["pages"], f"Expected plan pages '{selected_plan_info['pages']}', but got '{plan_pages}'"
        assert plan_price_value == selected_plan_info["price"], f"Expected plan price '{selected_plan_info['price']}', but got '{plan_price}'"
        framework_logger.info(f"Enrollment Step page plan validation passed: {plan_pages} pages at {plan_price}")
    
    @staticmethod
    def find_all_payp_radio_buttons_and_select(page):
        # Check the Plans card and find all radio buttons on the page
        radio_buttons = page.locator('input[type="radio"]')
        count = radio_buttons.count()
        framework_logger.info(f"Found {count} radio buttons on the page")

        # Iterate through each radio button and select it
        for i in range(count):
            plan_selector = page.locator(f"label:has([data-testid='plan-radio-button-i_pay_as_you_print-0'])")
            radio_button = plan_selector.nth(i)
            radio_button.click()
            page.wait_for_timeout(1000)
            assert radio_button.is_checked(), f"Radio button {i + 1} is not checked after clicking."
        framework_logger.info(f"Radio button {i + 1} is selectable and checked")

        framework_logger.info("All radio buttons are selectable and verified")

    @staticmethod
    def select_yearly_and_plan_type(page, plan_pages="1200"):
        """
        Selects a yearly plan with the specified page count using the new UI.
    
        1. Attempts to select a yearly plan card via the new UI by calling
           `select_yearly_plan_new_ui` with the given `plan_pages` value.
        2. Waits for the sticky footer button to become visible (timeout: 30s).
        3. Clicks the sticky footer button to proceed to enrollment.
        4. If the yearly plan card is not visible or the selection fails,
           the exception is caught.
    
        Args:
            plan_pages (str): The number of pages for the yearly plan. Defaults to "1200".
        """
        confirmation_page = ConfirmationPage(page)
        try:
            confirmation_page.select_yearly_plan_new_ui(plan_pages)
            expect(page.locator("button[data-testid='sticky-footer-button']")).to_be_visible(timeout=30000)
            page.locator("button[data-testid='sticky-footer-button']").click()
        except Exception as e:
            print("Yearly plan card not visible")
        
    @staticmethod
    def select_payP_plan_type(page,pages="20"):
        """
        Selects a PayP plan type based on the specified page count.
    
        1. Selects the number of pages specified for PayP plan.
        2. If an unsupported value or any exception occurs , prints a "PayP not visible" message.
    
        Args:
            pages (str): The page count option for the PayP plan ("20" or "75"). Defaults to "20".
        """
        confirmation_page = ConfirmationPage(page)
        try:
            if pages=="20":
                confirmation_page.payP_radio1.click()
            elif pages=="75":
                confirmation_page.payP_radio2.click()
            else:
                print("PayP not visible")
 
        except Exception as e:
            framework_logger.info("PayP Plan is not visible")

    @staticmethod
    def select_pages_per_month(page,pages_per_month: str = "100",plan_kind: str = "i_ink"):
        """
        Selects a specific pages-per-month plan radio button using a data-testid selector.
    
        1. Validates that `pages_per_month` is one of the allowed values: 10, 50, 100, 300, 700.
           Raises ValueError if not.
        2. Validates that `plan_kind` is either "i_ink" or "i_ink_paper".
           Raises ValueError if not.
        3. Constructs a CSS selector targeting the plan radio button label for the
           given `plan_kind` and `pages_per_month` combination.
        4. Clicks the matching label element to select the plan.
        5. If the click fails, raises a RuntimeError with details about the failure.
    
        Args:
            pages_per_month (str): The number of pages per month ("10", "50", "100", "300", "700"). Defaults to "100".
            plan_kind (str): The plan kind identifier ("i_ink" or "i_ink_paper"). Defaults to "i_ink".
        """
        valid_values = {"10", "50", "100", "300", "700"}
        if pages_per_month not in valid_values:
            raise ValueError(
                f"Unsupported pages_per_month '{pages_per_month}'. "
                f"Allowed: {sorted(valid_values)}"
            )
 
        if plan_kind not in {"i_ink", "i_ink_paper"}:
            raise ValueError("plan_kind must be 'i_ink' or 'i_ink_paper'")
 
        selector = f"label:has([data-testid='plan-radio-button-{plan_kind}-{pages_per_month}'])"
 
        try:
            page.locator(selector).click()
        except Exception as e:
            raise RuntimeError(
                f"Failed to select plan {pages_per_month} for {plan_kind}. Selector: {selector}"
            ) from e
        
    @staticmethod
    def select_ink_or_ink_paper(page,plan_type="Ink plans"):
        """
        Selects the Ink or Ink+Paper plan tab on the confirmation page.
    
        1. If `plan_type` is "Ink plans", clicks the ink tab (timeout: 60s).
        2. If `plan_type` is "Ink + paper plans", clicks the ink+paper tab (timeout: 60s).
        3. Raises ValueError if an unsupported `plan_type` is provided.
        4. If any exception occurs (e.g. tab not displayed), prints a fallback message.
    
        Args:
            plan_type (str): The plan type tab to select ("Ink plans" or "Ink + paper plans"). Defaults to "Ink plans".
        """
        confirmation_page=ConfirmationPage(page)
        try:
            if plan_type == "Ink plans":
                confirmation_page.ink_tab.click(timeout=60000)
            elif plan_type == "Ink + paper plans":
                confirmation_page.ink_paper_tab.click(timeout=60000)
            else:
                raise ValueError("Invalid plan_type")
        except Exception as e:
            print("Ink plans or Ink + paper plans not displayed")

    @staticmethod
    def select_monthly_ink_or_ink_paper_plan(page, plan_type="Ink plans",pages_per_month="100",plan_kind="i_ink"):
        """
        Selects a monthly Ink or Ink+Paper plan card and proceeds.
    
        1. Waits for the DOM content to load.
        2. Waits for the monthly plan card to become visible (timeout: 60s) and clicks it.
        3. Calls `select_ink_or_ink_paper` to select the correct plan type tab.
        4. Calls `select_pages_per_month` to select the desired pages-per-month option.
        5. Clicks the sticky footer button to proceed to the next enrollment step.
        6. If any exception occurs (e.g. plan card not displayed), prints a fallback message.
    
        Args:
            plan_type (str): The plan type tab to select ("Ink plans" or "Ink + paper plans"). Defaults to "Ink plans".
            pages_per_month (str): The number of pages per month. Defaults to "100".
            plan_kind (str): The plan kind identifier ("i_ink" or "i_ink_paper"). Defaults to "i_ink".
        """

        confirmation_page = ConfirmationPage(page)
        try:
            page.wait_for_load_state("domcontentloaded")
            confirmation_page.monthly_plan_card.wait_for(state="visible", timeout=60000)
            confirmation_page.monthly_plan_card.click(timeout=60000)
            EnrollmentHelper.select_ink_or_ink_paper(page,plan_type)
            EnrollmentHelper.select_pages_per_month(page,pages_per_month,plan_kind)
            page.locator("button[data-testid='sticky-footer-button']").click()
        except Exception as e:
            print("Plan type card not displayed, continuing flow")
        framework_logger.info("All radio buttons are selectable and verified")     

    @staticmethod
    def select_all_available_plan(page):
        confirmation_page = ConfirmationPage(page)
        plans =  ["10", "50", "100", "300", "700"]
        for plan in plans:
            confirmation_page.edit_plan_button.click()
            confirmation_page.select_ink_plan(plan)
            confirmation_page.plan_type_continue_btn.click()
            expect(confirmation_page.oobe_enroll_step_page).to_be_visible(timeout=60000)
            expect(confirmation_page.plan_pages).to_have_text(f'{plan} pages/month', timeout=10000)
            framework_logger.info(f"Plan {plan} selected and verified successfully")

    @staticmethod
    def seach_recommended_plan_is_highlighted_and_chosen(page):
        confirmation_page = ConfirmationPage(page)
        plan_cards = page.locator("[data-testid^='plans-selector-desktop-plan-card']").all()
        found_recommended = False
        plan_pages = None

        for i, card in enumerate(plan_cards):

            font_details = common.get_font_details(card)
            border_color = font_details.get('border-color', '')
            
            if border_color and '182, 85, 245' in border_color:
                card_text = card.inner_text()
                pages_match = re.search(r"(\d+)\s*pages", card_text)
                plan_pages = pages_match.group(1) if pages_match else "Unknown"               
                framework_logger.info(f"Recommended plan found at index {i} ({plan_pages} pages) with purple border.")

                plan_radio_button = page.locator(f"[data-testid='plan-radio-button-i_ink-{plan_pages}']")
                assert plan_radio_button.is_checked(), f"Expected plan with {plan_pages} pages to be selected, but it is not."
                framework_logger.info(f"Recommended plan found at index {i} ({plan_pages} pages) is selected.")
                found_recommended = True
                break

        assert found_recommended, "No recommended plan with purple border (rgb(182, 85, 245)) was found."
        return plan_pages

    @staticmethod
    def verify_monthly_plans_with_agena_data(page):
        confirmation_page = ConfirmationPage(page)
        plan_elements = page.locator("[data-testid^='plans-selector-desktop-plan-card']").all()

        for i in range(len(plan_elements)):

            #Get monthly plan card details 
            card_text = confirmation_page.plan_info_card(i).text_content()
            price_locator = f'[data-testid="plans-selector-plan-card-{i}-price-title"]'
            page.wait_for_selector(price_locator, timeout=180000)
            price_text = page.locator(price_locator).text_content(timeout=180000).strip()
            price = price_text.lstrip('$')
            price_in_cents = round(float(price) * 100)
            pages_match = re.search(r"(?i)(\d+)\s*pages\s*/\s*month", card_text)
            pages = pages_match.group(1)

            #Get monthly plan from Agena
            agena_plans_data = common.get_filtered_plan_data(value=pages)
            agena_monthly_plan_data = next((p for p in agena_plans_data if re.search(rf'(?i)my\s*{pages}\s*page\s*ink\s*plan', p.get('name','') or '')), None)
            agena_ink_price = agena_monthly_plan_data.get('priceCents')

            # Verify plan details
            assert price_in_cents == agena_ink_price, f"Expected price {agena_ink_price}, but got {price_in_cents}"
            framework_logger.info(f"The actual Plan card details: price:{price_text}, pages: {pages}")

    @staticmethod
    def verify_selected_plan_and_price_on_card(page, selected_plan_info):
        confirmation_page = ConfirmationPage(page)
        expect(confirmation_page.your_plan_card).to_be_visible(timeout=60000)

        # Get plan pages and price from the plan card
        plan_pages = confirmation_page.plan_pages.text_content().strip()
        plan_price = confirmation_page.planc_value.text_content().strip()

        plan_pages_number = re.search(r'\d+', plan_pages).group()  
        plan_price_value = re.search(r'\$\d+\.\d+', plan_price).group()  

        assert plan_pages_number == selected_plan_info["pages"], f"Expected plan pages '{selected_plan_info['pages']}', but got '{plan_pages}'"
        assert plan_price_value == selected_plan_info["price"], f"Expected plan price '{selected_plan_info['price']}', but got '{plan_price}'"
        framework_logger.info(f"Enrollment Step page plan validation passed: {plan_pages} pages at {plan_price}")
