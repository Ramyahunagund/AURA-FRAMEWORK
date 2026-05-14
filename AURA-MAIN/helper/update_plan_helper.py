import time
from typing import Union
from pages.cancellation_page import CancellationPage
from pages.update_plan_page import UpdatePlanPage
from pages.confirmation_page import ConfirmationPage
import test_flows_common.test_flows_common as common
from pages.overview_page import OverviewPage
from playwright.sync_api import expect
import re
from core.settings import framework_logger

class UpdatePlanHelper:
    @staticmethod
    def select_plan_by_pages(page, plan_pages: Union[int, str]):
        update_plan_page = UpdatePlanPage(page)
        plan_card = update_plan_page.filter_plan_card_by_pages(plan_pages)
        plan_button = plan_card.locator(update_plan_page.elements.select_plan_button_selector)
        plan_button.click()

    @staticmethod
    def doesnt_see_free_months(page):
        update_plan_page = UpdatePlanPage(page)
        expect(update_plan_page.free_trial_info_card).not_to_be_visible()
        expect(update_plan_page.free_trial_plan_details).not_to_be_visible()

    @staticmethod
    def verify_available_plans(page, expectedPlans = [10, 25, 50, 100, 300, 500, 700, 1500], plan_type: str = None):
        update_plan_page = UpdatePlanPage(page)
        expect(update_plan_page.plan_card_container).to_be_visible(timeout=120000)
        plan_elements = update_plan_page.plan_card_container.locator("[data-testid^='plans-selector-plan-card-container']").all()
        plan_count = len(plan_elements)
        assert plan_count == len(expectedPlans), f"Expected {len(expectedPlans)} plan cards, but found {plan_count} cards"

        for i in range(plan_count):
            card_text = update_plan_page.get_plan_by_position(i).text_content()
            card_text_numbers = re.findall(r"\d+\.\d+|\d+", card_text)
            actual_plan = int(card_text_numbers[0])
            expected_plan = expectedPlans[i]
            assert actual_plan == expected_plan, f"Expected plan {expected_plan} pages, but got {actual_plan} pages"
            if plan_type == "ink_and_paper":
                assert "Includes ink and paper" in card_text, f"Expected 'Includes ink and paper' in plan card text, but got '{card_text}'"
            elif plan_type is None:
                assert "Includes ink and paper" not in card_text, f"Expected 'Includes ink and paper' not to be in plan card text, but got '{card_text}'"
    
    def verify_monthly_plan_with_papers_price(page):
        update_plan_page = UpdatePlanPage(page)
        plan_elements = update_plan_page.plan_card_container.locator("[data-testid^='plans-selector-plan-card-container']").all()

        for i in range(len(plan_elements)):

            #Get plan card details from update plan page
            card_text = update_plan_page.get_plan_by_position(i).text_content()
            price_match = re.search(r"\$\d+\.\d{2}", card_text)
            pages_match = re.search(r"(?i)(\d+)\s*pages\s*/\s*month", card_text)
            rollover_pages_match = re.search(r'(?i)rollover\s+up\s+to\s+(\d+)\s+pages?', card_text)
            additional_pages_match = re.search(r'(?i)additional\s*(\d+)\s*pages?', card_text)
            additional_price_match = re.search(r"(?i)additional\s*\d+\s*pages\s*for\s*(\$\d+\.\d{2})", card_text)
            price = price_match.group(0)
            pages = pages_match.group(1)
            rollover_pages = rollover_pages_match.group(1)
            additional_pages = additional_pages_match.group(1)
            additional_price = additional_price_match.group(1)
            
            #Get ink+paper plan data from Agena
            agena_plans_data = common.get_filtered_plan_data(value=pages)
            agena_monthly_plan_data = next((p for p in agena_plans_data if re.search(rf'(?i)\bmy\s*{int(pages)}\s*page\s*ink\s*plan\b', p.get('name','') or '')), None)
            agena_ink_price = agena_monthly_plan_data.get('priceCents')
            agena_ink_overage_price = agena_monthly_plan_data.get('overageBlockPriceCents')
            agena_ink_overage_paper = agena_monthly_plan_data.get('overageBlockSize')
            agena_ink_rollover_pages = agena_monthly_plan_data.get('rollover')
            instant_paper = next((a for a in agena_monthly_plan_data.get('addons', []) if a.get('name') == 'InstantPaper'), None)
            agena_paper_price = next(price for price in instant_paper.get('attributes', []) if price.get('name') == 'base_price').get('value')
            overage_paper_price = next(price for price in instant_paper.get('attributes', []) if price.get('name') == 'overage_price').get('value')
            agena_ink_paper_price = f'${str(float((agena_ink_price + agena_paper_price)/100).__format__(".2f"))}'
            agena_additional_price = f'${str(float((agena_ink_overage_price + overage_paper_price)/100).__format__(".2f"))}'

            # Verify plan details
            assert price == agena_ink_paper_price, f"Expected price {agena_ink_paper_price}, but got {price}"
            assert rollover_pages == str(agena_ink_rollover_pages), f"Expected rollover pages {agena_ink_rollover_pages}, but got {rollover_pages}"
            assert additional_pages == str(agena_ink_overage_paper), f"Expected additional pages {agena_ink_overage_paper}, but got {additional_pages}"
            assert additional_price == agena_additional_price, f"Expected additional price {agena_additional_price}, but got {additional_price}"

            framework_logger.info(f"Plan with {pages} pages verified successfully.")

    @staticmethod
    def verify_current_plan(page, expectedPlan: int):
        update_plan_page = UpdatePlanPage(page)
        plan_card = update_plan_page.get_plan_by_pages(expectedPlan)
        expect(plan_card.locator('[data-testid$="plan-tag-container"]')).to_be_visible()        
        
    @staticmethod
    def select_plan(page, plan_pages: int):
        update_plan_page = UpdatePlanPage(page)
        plan_card = update_plan_page.get_plan_by_pages(plan_pages)
        plan_button = plan_card.locator("button")
        plan_button.click()

    @staticmethod
    def select_plan_button(page, plan_button: int):
        update_plan_page = UpdatePlanPage(page)
        plan_button = update_plan_page.get_select_plan_button(plan_button) 
        plan_button.wait_for(state="visible", timeout=90000)
        plan_button.click()
        plan_button.wait_for(state="detached", timeout=90000)

    @staticmethod
    def select_plan_by_position(page, position: int):
        update_plan_page = UpdatePlanPage(page)
        plan_locator = update_plan_page.get_plan_by_position(position-1)
        plan_locator.locator("button").click()

    def update_plan_pages_year(page, plan_button: int):
        update_plan_page = UpdatePlanPage(page)        
        plan_button = update_plan_page.get_select_plan_year_button(plan_button) 
        plan_button.wait_for(state="visible", timeout=90000)
        plan_button.click()          
        update_plan_page.terms_agreement_checkbox.click(timeout=90000)         
        update_plan_page.terms_agreement_checkbox.wait_for(state="attached")  
        update_plan_page.confirm_plan_button.click(timeout=90000)
        expect(update_plan_page.change_plan_success_modal).to_be_visible(timeout=90000)
        update_plan_page.change_plan_success_modal_done_btn.click(timeout=90000)
       
    @staticmethod
    def cancellation_subscription(page):
        dashboard_page = UpdatePlanPage(page)
        cancellation_page = CancellationPage(page)
        dashboard_page.cancel_instant_ink.wait_for(state="visible", timeout=120000)
        dashboard_page.cancel_instant_ink.click()
        cancellation_page.confirm_cancellation_button.wait_for(state="visible", timeout=120000)
        cancellation_page.confirm_cancellation_button.click()
        try:
            cancellation_page.continue_button.wait_for(state="visible", timeout=90000)
            print("Continue button is visible on Cancellation Feedback Page")
            time.sleep(5)
            status=True
        except Exception:
            cancellation_page.confirm_cancellation_button.click()
            status=False
        return status

    @staticmethod
    def validate_terms_of_service_page(page):
        update_plan_page = UpdatePlanPage(page)
        with page.expect_popup(timeout=30000) as popup_info:
            update_plan_page.terms_and_service_link.click()
        terms_page = popup_info.value
        expect(terms_page).to_have_url(re.compile(r'/terms'), timeout=90000)
        terms_page.close()

    @staticmethod
    def sees_plan_upgraded_or_downgraded_message_on_banner(page, plan: str):
        update_plan_page = UpdatePlanPage(page)
        expect(update_plan_page.pending_change_plan).to_be_visible(timeout=90000)
        actual_text = update_plan_page.pending_change_plan.inner_text()
        numbers = re.findall(r'\d+', actual_text)
        assert plan in numbers, f"Expected plan '{plan}' not found in '{numbers}'"    

    @staticmethod
    def click_button_on_undo_your_plan_modal(page, button: str):
        update_plan_page = UpdatePlanPage(page)
        update_plan_page.cancel_change_plan_link.click()

        if button == "Cancel":
            update_plan_page.undo_plan_change_cancel_button.click(timeout=90000)
            expect(update_plan_page.undo_plan_change_cancel_button).not_to_be_visible() 
        elif button == "Undo Upgrade":
            update_plan_page.undo_plan_change_confirmation.click(timeout=90000)   
            expect(update_plan_page.undo_plan_change_confirmation).not_to_be_visible() 

    @staticmethod
    def verify_plan_info(page, plan_value: str, plan_pages: str):
        update_plan_page = UpdatePlanPage(page)
        expect(update_plan_page.plan_details_card).to_be_visible(timeout=90000)
        plan_info = update_plan_page.plan_information.text_content()
        numbers = common.extract_numbers_from_text(plan_info)
        assert numbers[0] == plan_value, f"Expected plan value to be {plan_value}, but got {numbers[0]}"
        assert numbers[1] == plan_pages, f"Expected plan pages to be {plan_pages}, but got {numbers[1]}"
    
    @staticmethod   
    def verify_monthly_plan_with_papers_price(page):
        update_plan_page = UpdatePlanPage(page)
        plan_elements = update_plan_page.plan_card_container.locator("[data-testid^='plans-selector-plan-card-container']").all()

        for i in range(len(plan_elements)):

            #Get plan card details from update plan page
            card_text = update_plan_page.get_plan_by_position(i).text_content()
            price_match = re.search(r"\$\d+\.\d{2}", card_text)
            pages_match = re.search(r"(?i)(\d+)\s*pages\s*/\s*month", card_text)
            rollover_pages_match = re.search(r'(?i)rollover\s+up\s+to\s+(\d+)\s+pages?', card_text)
            additional_pages_match = re.search(r'(?i)additional\s*(\d+)\s*pages?', card_text)
            additional_price_match = re.search(r"(?i)additional\s*\d+\s*pages\s*for\s*(\$\d+\.\d{2})", card_text)
            price = price_match.group(0)
            pages = pages_match.group(1)
            rollover_pages = rollover_pages_match.group(1)
            additional_pages = additional_pages_match.group(1)
            additional_price = additional_price_match.group(1)
            
            #Get ink+paper plan data from Agena
            agena_plans_data = common.get_filtered_plan_data(value=pages)
            agena_monthly_plan_data = next((p for p in agena_plans_data if re.search(rf'(?i)\bmy\s*{int(pages)}\s*page\s*ink\s*plan\b', p.get('name','') or '')), None)
            agena_ink_price = agena_monthly_plan_data.get('priceCents')
            agena_ink_overage_price = agena_monthly_plan_data.get('overageBlockPriceCents')
            agena_ink_overage_paper = agena_monthly_plan_data.get('overageBlockSize')
            agena_ink_rollover_pages = agena_monthly_plan_data.get('rollover')
            instant_paper = next((a for a in agena_monthly_plan_data.get('addons', []) if a.get('name') == 'InstantPaper'), None)
            agena_paper_price = next(price for price in instant_paper.get('attributes', []) if price.get('name') == 'base_price').get('value')
            overage_paper_price = next(price for price in instant_paper.get('attributes', []) if price.get('name') == 'overage_price').get('value')
            agena_ink_paper_price = f'${str(float((agena_ink_price + agena_paper_price)/100).__format__(".2f"))}'
            agena_additional_price = f'${str(float((agena_ink_overage_price + overage_paper_price)/100).__format__(".2f"))}'

            # Verify plan details
            assert price == agena_ink_paper_price, f"Expected price {agena_ink_paper_price}, but got {price}"
            assert rollover_pages == str(agena_ink_rollover_pages), f"Expected rollover pages {agena_ink_rollover_pages}, but got {rollover_pages}"
            assert additional_pages == str(agena_ink_overage_paper), f"Expected additional pages {agena_ink_overage_paper}, but got {additional_pages}"
            assert additional_price == agena_additional_price, f"Expected additional price {agena_additional_price}, but got {additional_price}"

    def verify_selected_yearly_plan_highlighted(page, plan_pages: int):
        yearly_plan_pages = [120, 600, 1200, 3600, 8400]
        plan_card_index = int(next(i for i in range(len(yearly_plan_pages)) if yearly_plan_pages[i] == plan_pages))
        plan_card = page.locator(f"[data-testid='plans-selector-desktop-plan-card-{plan_card_index}']")
        plan_select_color = plan_card.locator('[class*="styles__ColorContainer-@jarvis/react-instant-ink-plans"]')
        plan_radio_button = page.locator(f"[data-testid='plan-radio-button-i_yearly_ink-{plan_pages}']")
        expect(plan_radio_button).to_be_visible(timeout=60000)
        assert plan_radio_button.is_checked(timeout=60000), f"Expected plan with {plan_pages} pages to be selected, but it is not."
        expect(plan_select_color).to_have_css("background-color", "rgb(84, 158, 247)")

    @staticmethod   
    def verify_yearly_plan_with_price(page):
        update_plan_page = UpdatePlanPage(page)
        plan_elements = update_plan_page.yearly_plans_container.locator("[data-testid^='plans-selector-plan-card-container']").all()
        assert len(plan_elements) != 0, f"Unable to find the yearly plan card!"

        for i in range(len(plan_elements)):
            #Get yearly plan card details 
            card_text = update_plan_page.get_plan_by_position(i).text_content()
            price_match = re.search(r'/year\s*\$(\d+\.\d+)', card_text)
            pages_match = re.search(r"(?i)(\d+)\s*pages\s*/\s*year", card_text)
            price = price_match.group(1)
            pages = pages_match.group(1)
            #Get yearly plan from Agena
            agena_plans_data = common.get_filtered_yearly_plan_data(value=pages)
            agena_yearly_plan_data = next((p for p in agena_plans_data if re.search(rf'(?i)\bmy\s*{int(pages)}\s*page\s*ink\s*yearly\s*plan\b', p.get('name','') or '')), None)
            agena_ink_price = f'{float(agena_yearly_plan_data.get("priceCents")/100).__format__(".2f")}'
            # Verify plan details
            assert price == agena_ink_price, f"Expected price {agena_ink_price}, but got {price}"
            framework_logger.info(f"The actual Plan card details: plan page:{pages}; price:{price}")

    @staticmethod   
    def verify_all_yearly_plan_cards_bottom_color(page):
        color_containers = page.locator(".styles__ColorContainer-jWPdmi.hMGaRN").all()
        assert len(color_containers) == 8, f"Expected 8 color containers, but found {len(color_containers)}"

        for index, container in enumerate(color_containers):
            font_details = common.get_font_details(container)
            bg_color = font_details.get('background-color')
            expected_blue = "rgb(84, 158, 247)" 
            assert bg_color == expected_blue, f"Container at index {index} expected {expected_blue}, but got {bg_color}"
            framework_logger.info(f"Verified plan card at index {index} has correct bottom background color: {bg_color}")

    @staticmethod   
    def verify_all_enable_yearly_plan_cards_select_plan_button(page):
        update_plan_page = UpdatePlanPage(page)
        plan_cards = page.locator(update_plan_page.elements.plan_card_container_selector).all()
        assert len(plan_cards) == 8, f"Expected 8 plan cards, but found {len(plan_cards)}"

        verified_count = 0
        for index, card in enumerate(plan_cards):
            if "CURRENT PLAN" in card.inner_text():
                framework_logger.info(f"Skipping the currently selected plan card at position {index}")
                continue

            select_button = card.locator(update_plan_page.elements.select_plan_button_selector)
            font_details = common.get_font_details(select_button)
            expected_blue = "rgb(2, 74, 216)"
            border_sides = ['border-top-color', 'border-bottom-color', 'border-left-color', 'border-right-color']
            assert all(font_details[side] == expected_blue for side in border_sides), \
                f"Border color is incorrect. Got: { {side: font_details[side] for side in border_sides} }"
            framework_logger.info(f"Verified Select Plan button border color for plan card index {index}")

            font_color = font_details.get('color') 
            assert font_color == expected_blue, f"Font color is incorrect. index {index} expected font color {expected_blue}, but got {font_color}"
            framework_logger.info(f"Verified Select Plan button font color for plan card index {index}")

            verified_count += 1
        assert verified_count == 7, f"Expected to verify 7 cards, but actually verified {verified_count}"

    @staticmethod   
    def verify_hover_over_plan_card_except_current_plan_card(page):
        update_plan_page = UpdatePlanPage(page)
        plan_cards = page.locator(update_plan_page.elements.plan_card_container_selector).all()
        assert len(plan_cards) == 8, f"Expected 8 plan cards, but found {len(plan_cards)}"

        verified_count = 0
        for index, card in enumerate(plan_cards):
            if "CURRENT PLAN" in card.inner_text():
                assert not card.locator(update_plan_page.elements.select_plan_button_selector).is_enabled(), "Select Plan button should be disabled"
                framework_logger.info(f"Skipping the currently selected plan card at position {index}")
                continue

            card.hover()
            select_button = card.locator(update_plan_page.elements.select_plan_button_selector)
            assert select_button.is_enabled(), "Select Plan button should be enabled"
            expect(select_button).to_have_css(
                "background-color", 
                re.compile(r'^rgba\(0, 118, 173'), 
                timeout=180000
            )
            font_details = common.get_font_details(select_button)
            bg_color = font_details.get('background-color')
            framework_logger.info(f"Verified plan card at index {index} is still activated on hover: {bg_color}")  

            verified_count += 1
        assert verified_count == 7, f"Expected to verify 7 cards, but actually verified {verified_count}"

    @staticmethod   
    def verify_all_yearly_plan_cards_checkmarks(page):
        update_plan_page = UpdatePlanPage(page)
        plan_cards = page.locator(update_plan_page.elements.plan_card_container_selector).all()
        assert len(plan_cards) == 8, f"Expected 8 plan cards, but found {len(plan_cards)}"

        for index, card in enumerate(plan_cards):
            checkmark_icons = card.locator('svg.css-uffjbr').all()
            assert len(checkmark_icons) == 2, f"Expected 2 checkmark_icons in the plan card at index {index}, but found {len(checkmark_icons)}"
            info1_text = card.locator('[data-testid="plans-selector-plan-card-info1"]').inner_text().strip()
            exp1 = "Use pages anytime throughout the year"
            assert info1_text == exp1, f"Index {index} Info1 mismatch. Expected '{exp1}', got '{info1_text}'"

            info2_text = card.locator('[data-testid="plans-selector-plan-card-info2"]').inner_text().strip()
            exp2 = "One easy annual payment"
            assert info2_text == exp2, f"Index {index} Info2 mismatch. Expected '{exp2}', got '{info2_text}'"
            framework_logger.info(f"Verified all plan card has two checkmarks at index {index}")

    @staticmethod   
    def click_all_yearly_plan_cards(page):
        update_plan_page = UpdatePlanPage(page)
        plan_cards = page.locator(update_plan_page.elements.plan_card_container_selector).all()
        assert len(plan_cards) == 8, f"Expected 8 plan cards, but found {len(plan_cards)}"

        for index, card in enumerate(plan_cards):
            if "CURRENT PLAN" in card.inner_text():
                framework_logger.info(f"Skipping index {index}: This is the current plan.")
                continue

            button = card.locator(update_plan_page.elements.select_plan_button_selector)
            
            button.scroll_into_view_if_needed()
            button.click()
            framework_logger.info(f"Clicked Select Plan button at index {index}")

            try:
                cancel_selector = "button:has-text('Cancel'), [data-testid='plan-change-confirmation-modal-cancel-btn'], .modal-container button"
                cancel_btn = page.locator(cancel_selector).first
                cancel_btn.wait_for(state="visible", timeout=5000)
                cancel_btn.click()
                cancel_btn.wait_for(state="hidden", timeout=5000)
                framework_logger.info(f"Closed confirmation modal for index {index}")
            except Exception as e:
                framework_logger.info(f"No modal appeared or already closed for index {index}")
                page.keyboard.press("Escape")

    @staticmethod
    def get_current_plan_info(page):
        update_plan_page = UpdatePlanPage(page)
        cards = page.locator(update_plan_page.elements.plan_card_container_selector).all()
        card = page.locator("div[data-testid='plans-selector-plan-card-container-1']")
        current_plan_details = None
        for card in cards:
            if "CURRENT PLAN" in card.inner_text():
                plan_name = card.locator("[data-testid$='-plan-name-title']").first.inner_text().strip()                
                pages_info = card.locator("[data-testid$='-pages-title']").inner_text().strip()
                price_match = card.locator("[data-testid$='-price-container']").inner_text().strip()
                match = re.search(r"(\d+\.\d+)", price_match) 
                price_info = match.group(1) if match else "N/A"

                current_plan_details = {
                    "name": plan_name,
                    "pages": pages_info,
                    "price": price_info
                }
                framework_logger.info(f"Current Plan Details: {current_plan_details}")
        
        return current_plan_details
        if current_plan_details == None:
            framework_logger.error("Could not find a plan card marked as 'CURRENT PLAN'")
        
