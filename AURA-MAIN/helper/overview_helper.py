import re
from pages.overview_page import OverviewPage
from helper.enrollment_helper import EnrollmentHelper
from pages.confirmation_page import ConfirmationPage
from playwright.sync_api import expect
from core.settings import framework_logger
import re
import os
import time
import test_flows_common.test_flows_common as common
from pages.dashboard_side_menu_page import DashboardSideMenuPage

class OverviewHelper:

    @staticmethod
    def verify_cartridge_installed_message(page, cartridge):
        overview_page = OverviewPage(page)
        cartridges = cartridge.split(",")

        cartridge_locators = {
            "k": overview_page.get_selector("kCartridgeItem"),
            "c": overview_page.get_selector("cCartridgeItem"),
            "m": overview_page.get_selector("mCartridgeItem"),
            "y": overview_page.get_selector("yCartridgeItem"),
            "cmy": overview_page.get_selector("cmyCartridgeItem")
        }

        for cartridge_type in cartridges:
            cartridge_type = cartridge_type.strip()
            if cartridge_type not in cartridge_locators:
                raise RuntimeError(f"Invalid cartridge type: {cartridge_type}")

            cartridge_element = page.wait_for_selector(cartridge_locators[cartridge_type], timeout=20000)
            assert cartridge_element.is_visible(), f"Cartridge {cartridge_type} is not visible."

    @staticmethod
    def verify_multiple_cartridge_types_installed_message(page, cartridge, cartridge2):
        try:
            OverviewHelper.verify_cartridge_installed_message(page, cartridge)
        except RuntimeError:
            OverviewHelper.verify_cartridge_installed_message(page, cartridge2)

    @staticmethod
    def number_of_printers_in_section(page, group, number):
        overview_page = OverviewPage(page)

        printers_status_section = overview_page.printers_grouped_by_status.all()
        printers_grouped = None

        for element in printers_status_section:
            if group in element.inner_text():
                printers_grouped = element
                break

        assert printers_grouped is not None and printers_grouped.is_visible(), f"Section '{group}' not found or not visible"
        assert group in printers_grouped.inner_text(), f"Section text does not contain '{group}'"

        printer_selected_array = printers_grouped.locator(overview_page.printer_selector_option).all()

        if number == "only one":
            assert len(printer_selected_array) == 1, "Expected only one printer in the section"
        elif number == "more than one":
            assert len(printer_selected_array) > 1, "Expected more than one printer in the section"
        else:
            raise Exception("Invalid number of printers")

    @staticmethod
    def verify_plan_suggestion_banner(page, banner_type="downgrading"):                 
        overview_page = OverviewPage(page)  

        banner_selector = overview_page.get_selector("plan_suggestion_banner")
        banner_locator = page.locator(banner_selector)
        banner_locator.wait_for(state="visible", timeout=30000)
     
        expect(banner_locator).to_be_visible()
    
        banner_text = banner_locator.text_content().lower()
        
        if banner_type.lower() == "downgrading":
            downgrade_keywords = ["downgrading", "lower plan", "reduce", "save money", "smaller plan"]
            assert any(keyword in banner_text for keyword in downgrade_keywords), \
                f"Downgrading banner text not found. Banner content: {banner_text}"
        elif banner_type.lower() == "upgrading":
            upgrading_keywords = ["upgrading", "higher plan", "more pages", "increase", "larger plan"]
            assert any(keyword in banner_text for keyword in upgrading_keywords), \
                f"Upgrading banner text not found. Banner content: {banner_text}"
        else:
            raise ValueError(f"Invalid banner_type: {banner_type}. Must be 'downgrading' or 'upgrading'")

        print(f"✓ Plan suggestion banner ({banner_type}) verified successfully")
        return banner_locator
    
    @staticmethod
    def sees_plan_upgraded_information_on_overview_page(page, plan: str):
        overview_page = OverviewPage(page)

        expect(overview_page.plan_information).to_be_visible(timeout=120000)
        plan_info_text = overview_page.plan_information.inner_text().replace('.', '').replace(',', '')

        plan_info_numbers = re.findall(r'\d+', plan_info_text)
        plan_pages = plan_info_numbers[1]
        assert str(plan_pages) == str(plan)
    
    @staticmethod
    def verify_unsubscribed_status_card(page):      
        overview_page = OverviewPage(page)

        expect(overview_page.unsubscribed_enroll_printer_again_button).to_be_visible(timeout=150000)
        expect(overview_page.unsubscribed_hp_shop_ink_button).to_be_visible(timeout=30000)
        expect(overview_page.unsubscribed_download_past_invoices).to_be_visible(timeout=30000)   

    @staticmethod
    def click_hp_shop_ink_and_verify_url(page, callback=None):
        overview_page = OverviewPage(page)
   
        expect(overview_page.unsubscribed_hp_shop_ink_button).to_be_visible(timeout=30000)
       
        with page.context.expect_page() as new_page_info:
            overview_page.unsubscribed_hp_shop_ink_button.click()      
        new_tab = new_page_info.value     
        expect(new_tab).to_have_url(re.compile(r'/shop/pdp'), timeout=30000) 
        if callback: callback(f"overview_page",  page, screenshot_only=True)     
        new_tab.close()      
        
    @staticmethod
    def click_enroll_printer_again_and_verify_enrollment(page, callback=None):           
        overview_page = OverviewPage(page)      
        
        with page.context.expect_page() as new_page_info:         
            overview_page.unsubscribed_enroll_printer_again_button.click()   
            
        enrollment_page = new_page_info.value
        enrollment_page.bring_to_front()       
        
        try:
            EnrollmentHelper.accept_automatic_printer_updates(enrollment_page)
            framework_logger.info("User clicks on continue button on automatic printer updates page")
        except Exception as e:
            framework_logger.info(f"Automatic printer updates page not found or already passed: {e}")

        confirmation_page = ConfirmationPage(enrollment_page)        
        expect(confirmation_page.v3_content_area).to_be_visible(timeout=120000)  
        if callback: callback("enroll_details_page", page, screenshot_only=True)     
        enrollment_page.close()          

    @staticmethod
    def download_past_invoices_on_status_card(page, invoices_directory="/tmp/downloads"):
        overview_page = OverviewPage(page)
        
        expect(overview_page.unsubscribed_download_past_invoices).to_be_visible(timeout=30000)
        os.makedirs(invoices_directory, exist_ok=True)    
                        
        with page.context.expect_page() as new_page_info:
                overview_page.unsubscribed_download_past_invoices.click()            
        pdf_page = new_page_info.value
        pdf_page.bring_to_front()
            
        time.sleep(3)
        pdf_file = os.path.join(invoices_directory, "invoice.pdf")
        pdf_page.pdf(path=pdf_file)
        pdf_page.close()
        
        time.sleep(2)
        assert os.path.exists(pdf_file), f"Invoice PDF file not found at {pdf_file}"
        
        page.screenshot(path=f"{invoices_directory}/invoice_pdf_file_screenshot.png")
        framework_logger.info(f"Invoice PDF downloaded successfully: {pdf_file}")

    @staticmethod
    def navigate_to_overview_page(page):
        overview_page = OverviewPage(page)
        expect(overview_page.printer_card).to_be_visible(timeout=200000)
        expect(overview_page.hp_instant_ink_card).to_be_visible(timeout=90000)
        overview_page.hp_instant_ink_card.click()
        expect(overview_page.overview_page_menu).to_be_visible(timeout=90000)
        overview_page.overview_page_menu.click()
        expect(overview_page.status_card_title).to_be_visible(timeout=100000)
        framework_logger.info("Navigated to HP Instant Ink Overview page successfully")

    @staticmethod
    def overview_page_validation(page):
        overview_page = OverviewPage(page)
        try:
            expect(overview_page.status_card_title).to_be_visible()
            expect(overview_page.cartridge_status_card).to_be_visible()
            expect(overview_page.paper_status).to_be_visible()
            expect(overview_page.plan_details_card).to_be_visible()
            expect(overview_page.special_offer_card).to_be_visible()
            framework_logger.info("Verified Overview cards successfully")

            assert not page.locator("text=Monthly price includes paper and ink").is_visible(), \
                "The text 'Monthly price includes paper and ink' should not be visible on the Overview page"
            framework_logger.info(
                "The text 'Monthly price includes paper and ink' is not visible on the Overview page as expected")

            assert not page.locator("text=Disclaimer").is_visible(), \
                "The text 'Disclaimer' should not be visible on the Overview page"
            framework_logger.info("The text 'Disclaimer' is not visible on the Overview page as expected")

            return True
        except Exception as e:
            framework_logger.error(f"ERROR: Overview page: {e}")
            return False

    @staticmethod
    def status_card_validation(page, plan_type="monthly_ink_paper"):
        overview_page = OverviewPage(page)
        try:
            expect(overview_page.status_card_printer_name).to_be_visible()
            printer_status = overview_page.printer_status_tooltip.text_content()
            assert printer_status == "Ready to print", f"Printer is not in 'Ready to print' but got '{printer_status}'."
            framework_logger.info("Verified Printer Name and status successfully.")

            expect(overview_page.printer_details_link).to_be_visible()
            assert not page.locator("text='View Print History'").is_visible(), \
                "The 'View Print History' link should not be visible on the Overview page"
            framework_logger.info(
                "'Printer Details' link is visible and 'View Print History' link is not visible as expected.")
            
            expect(overview_page.ink_monthly_summary).to_be_visible()
            if plan_type == "monthly_ink_paper":
                expect(overview_page.paper_monthly_summary).to_be_visible()
                framework_logger.info("Verified Monthly Ink and Paper Summary titles successfully.")
            elif plan_type == "yearly_ink_only":
                expect(overview_page.plan_pages_bar).not_to_be_visible()
                framework_logger.info("Verified Yearly Ink summary title successfully.")
            elif plan_type == "monthly_ink_only":
                expect(overview_page.plan_pages_bar).not_to_be_visible()
                framework_logger.info("Verified Monthly Ink summary title successfully.")

            expect(overview_page.status_card_sync_date).to_be_visible()
            sync_date = overview_page.status_card_sync_date.text_content()
            framework_logger.info(sync_date)
            assert re.match(r"^Synced [A-Z][a-z]{2} \d{1,2}, \d{4} \d{1,2}:\d{2} [AP]M$",
                            sync_date.replace('\xa0', ' ')), f"Sync date format is incorrect: {sync_date}"
            framework_logger.info("Verified Sync date successfully.")
            return True
        except Exception as e:
            framework_logger.error(f"ERROR: Status Card Validation: {e}")
            return False

    @staticmethod
    def monthly_paper_summary_section_validation(page):
        overview_page = OverviewPage(page)
        try:
            expect(overview_page.paper_no_pens_message).to_be_visible()
            paper_msg = overview_page.paper_no_pens_message.text_content()
            framework_logger.info(f"Monthly Paper Message: {paper_msg}")
            actual_paper_msg = "Your paper Welcome Kit will ship after you install the first subscription " \
                "cartridges. Once you receive the Paper Welcome Kit, your trial month of paper will start."
            assert paper_msg.strip() == actual_paper_msg, \
                f"Monthly Paper message is incorrect. Expected: '{actual_paper_msg}', but got: '{paper_msg.strip()}'"
            framework_logger.info("Verified Monthly Paper message successfully.")

            expect(overview_page.paper_ream_icon).to_be_visible()
            framework_logger.info("Verified Paper icon is visible successfully.")

            return True
        except Exception as e:
            framework_logger.error(f"ERROR: Monthly Paper Summary Section Validation: {e}")
            return False

    @staticmethod
    def monthly_ink_summary_section_validation(page, stage_callback=None):
        overview_page = OverviewPage(page)
        try:
            ink_msg = overview_page.notification_status_card.text_content()
            framework_logger.info(f"Monthly Ink Message: {ink_msg}")
            actual_ink_msg = "You're enrolled in HP Instant Ink! Your page count starts when " \
                    "you insert the first subscription cartridges."
            assert ink_msg.strip() == actual_ink_msg, \
                f"Monthly Ink message is incorrect. Expected: '{actual_ink_msg}', but got: '{ink_msg.strip()}'"
            framework_logger.info("Verified Monthly Ink message successfully.")

            expect(overview_page.ink_ream_icon).to_be_visible()
            framework_logger.info("Verified Ink icon is visible successfully.")
            if stage_callback:stage_callback("monthly_ink_summary_section", page, screenshot_only=True)

            return True
        except Exception as e:
            framework_logger.error(f"ERROR: Monthly Ink Summary section validation: {e}")
            return False

    @staticmethod
    def plan_details_card_validation(page):
        overview_page = OverviewPage(page)
        try:
            expect(overview_page.plan_details_card).to_be_visible()
            expect(overview_page.subscription_id).to_be_visible()
            framework_logger.info("Verified Plan Details title and subscription ID successfully.")

            expect(overview_page.billing_section_plan_details).to_be_visible()
            expect(overview_page.shipping_section_plan_details).to_be_visible()
            framework_logger.info("Verified Billing and Shipping section titles successfully.")

            expect(overview_page.plan_information).to_be_visible()
            expect(overview_page.free_months).to_be_visible()
            expect(overview_page.paper_free_months).to_be_visible()
            framework_logger.info(
                "Verified Plan information, Free months message and Paper trial month message successfully.")

            plan_trail_msg = overview_page.paper_free_months.text_content()
            actual_plan_trail_msg = "Your trial month of paper will start when you receive your Paper Welcome Kit."
            assert plan_trail_msg.strip() == actual_plan_trail_msg, \
                f"Plan trial message is incorrect. Expected: '{actual_plan_trail_msg}',"\
                f"but got: '{plan_trail_msg.strip()}'"
            framework_logger.info("Verified Plan trial message successfully.")

            expect(overview_page.redeem_code_link).to_be_visible()
            expect(overview_page.transfer_subscription_link).to_be_visible()
            expect(overview_page.cancel_instant_ink).to_be_visible()
            expect(overview_page.cancel_paper_add_on).to_be_visible()
            framework_logger.info("Verified Plan Details card links successfully.")

            expect(overview_page.shipping_information).to_be_visible()
            framework_logger.info("Verified Shipping information successfully.")

            expect(overview_page.billing_section_plan_details).to_be_visible()
            framework_logger.info("Verified Billing information successfully.")

            return True
        except Exception as e:
            framework_logger.error(f"ERROR: Plan details card validation: {e}")
            return False

    @staticmethod
    def cartridge_status_card_validation(page):
        overview_page = OverviewPage(page)
        try:
            expect(overview_page.cartridge_status_card).to_be_visible()
            title = overview_page.cartridge_card_title.text_content()
            assert title.strip() == "Ink Cartridge Status", \
                f"Cartridge Status card title is incorrect. Expected: 'Ink Cartridge Status', "\
                f"but got: '{title.strip()}'"
            expect(overview_page.cartridge_divider).to_be_visible()
            framework_logger.info("Verified Ink Cartridge Status card title and divider successfully.")

            cartridge_msg_1 = overview_page.cartridge_title.text_content()
            actual_cartridge_msg_1 = "Your service hasn't started yet."
            assert cartridge_msg_1.strip() == actual_cartridge_msg_1, \
                f"Cartridge Status message is incorrect. Expected: '{actual_cartridge_msg_1}', "\
                f"but got: '{cartridge_msg_1.strip()}'"

            cartridge_msg_2 = overview_page.cartridge_status_card_description.text_content()
            actual_cartridge_msg = "We shipped you ink, however your billing won't begin until you install an HP "\
                                   "Instant Ink cartridge. Use your current cartridges until empty, then install "\
                                   "the shipped cartridge."
            assert cartridge_msg_2.strip() == actual_cartridge_msg, \
                f"Cartridge Status description is incorrect. Expected: '{actual_cartridge_msg}', "\
                f"but got: '{cartridge_msg_2.strip()}'"
            framework_logger.info("Verified Ink Cartridge Status messages successfully.")

            expect(overview_page.recycle_your_cartridge_link).to_be_visible()
            framework_logger.info("Verified 'Recycle your cartridge' link successfully.")

            return True
        except Exception as e:
            framework_logger.error(f"ERROR: Cartridge Status Card validation: {e}")
            return False

    @staticmethod
    def paper_status_card_validation(page):
        overview_page = OverviewPage(page)
        try:
            expect(overview_page.paper_status).to_be_visible()
            paper_title = overview_page.paper_status_title.text_content()
            assert paper_title.strip() == "Paper Status", \
                f"Paper Status card title is incorrect. Expected: 'Paper Status', but got: '{paper_title.strip()}'"
            framework_logger.info("Verified Paper Status card title successfully.")

            paper_msg = overview_page.paper_card_message.text_content()
            actual_paper_msg = "We’ll send your first paper shipment after you install your HP Instant Ink cartridges."
            assert paper_msg.strip() == actual_paper_msg, \
                f"Paper Status message is incorrect. Expected: '{actual_paper_msg}', but got: '{paper_msg.strip()}'"
            framework_logger.info("Verified Paper Status message successfully.")

            expect(overview_page.paper_last_shipment).to_be_visible()
            framework_logger.info("Verified Paper Status last shipment link successfully.")

            overview_page.paper_last_shipment.click()
            page.locator("text='Shipment Tracking'").wait_for(state='visible', timeout=120000)
            framework_logger.info("Verified Paper Status last shipment tracking page successfully.")

            page.go_back()
            overview_page.status_card_title.wait_for(state='visible', timeout=120000)

            return True
        except Exception as e:
            framework_logger.error(f"ERROR: Paper Status Card validation: {e}")
            return False

    @staticmethod
    def special_offers_card_validation(page):
        overview_page = OverviewPage(page)
        try:
            expect(overview_page.special_offer_card).to_be_visible()
            page.locator("text='Special offers'").wait_for(state='visible', timeout=120000)
            framework_logger.info("Verified Special Offers card and title successfully.")

            expect(overview_page.facebook).to_be_visible()
            expect(overview_page.twitter).to_be_visible()
            expect(overview_page.whatsapp).to_be_visible()
            expect(overview_page.linkedin).to_be_visible()
            expect(overview_page.copy_link).to_be_visible()
            expect(overview_page.email).to_be_visible()
            framework_logger.info("Verified all social media icons successfully.")

            expect(overview_page.terms_link).to_be_visible()
            framework_logger.info("Verified Terms link successfully.")

            return True
        except Exception as e:
            framework_logger.error(f"ERROR: Paper Status Card validation: {e}")
            return False

    @staticmethod
    def yearly_plan_summary_validation(page, stage_callback=None):
        overview_page = OverviewPage(page)
        try:
            if stage_callback:stage_callback("Yearly Summary", page, screenshot_only=True)
            expect(overview_page.ink_ream_icon).to_be_visible(timeout=60000)
            expect(overview_page.plan_pages_bar).not_to_be_visible(timeout=60000)
            expect(overview_page.trial_pages_bar).not_to_be_visible(timeout=60000)
            assert "Yearly Summary" in overview_page.monthly_ink_summary_title.inner_text(), "Yearly Summary title is not displayed correctly."
            expect(overview_page.notification_status_card).to_be_visible(timeout=60000)
            notification_icon = overview_page.notification_status_card.locator('svg')
            font_details = common.get_font_details(notification_icon)
            assert font_details['fill'] == 'rgb(0, 153, 85)', f"Notification icon color is {font_details['fill']}, expected rgb(0, 153, 85)"
            framework_logger.info("Verified Notification icon color successfully.")
            return True
        except Exception as e:
            framework_logger.error(f"ERROR: Yearly Plan Summary validation: {e}")
            return False

    @staticmethod
    def printer_details_modal_validation(page, stage_callback=None):
        overview_page = OverviewPage(page)
        side_menu = DashboardSideMenuPage(page)
        try:
            expect(overview_page.printer_details_link).to_be_visible(timeout=60000)
            overview_page.printer_details_link.click()
            expect(overview_page.printer_details_modal).to_be_visible(timeout=60000)
            if stage_callback:stage_callback("Printer Details Modal", page, screenshot_only=True)
            expect(overview_page.printer_details_modal_title).to_be_visible(timeout=60000)
            assert overview_page.printer_details_modal_title.inner_text() == "My Printer", f"Printer Details modal title is '{overview_page.printer_details_modal_title.inner_text()}', expected 'My Printer'"
            expect(overview_page.printer_details_modal_printer_info).to_be_visible(timeout=60000)
            expect(overview_page.printer_details_hp_connected_account_link).to_be_visible(timeout=60000)
            overview_page.printer_details_hp_connected_account_link.click()
            expect(page).to_have_url(re.compile(r'my-printer'), timeout=60000)
            side_menu.click_overview()
            expect(overview_page.printer_details_modal).not_to_be_visible(timeout=60000)

            framework_logger.info("Verified Printer Details modal and its contents successfully.")
            return True
        except Exception as e:
            framework_logger.error(f"ERROR: Printer Details Modal validation: {e}")
            return False
