
import re
from typing import Union
from playwright.sync_api import Page
from pages.base_page_object import BasePageObject

class UpdatePlanPage(BasePageObject):
    def __init__(self, page: Page):
        super().__init__(page)
        # Plan Details card
        self.elements.plan_details_title = '[class^="planDetailsParity__plan-details-title"]'
        self.elements.plan_details_subtitle = 'p[class^="planDetailsParity__plan-details-info-title"]'
        self.elements.plan_details_card = "[data-testid='plan-details-container']"
        self.elements.subscription_id = "[data-testid='subscription-id']"
        self.elements.plan_details_title = '[class^="planDetailsParity__plan-details-title"]'
        self.elements.plan_details_subtitle = 'p[class^="planDetailsParity__plan-details-info-title"]'
        self.elements.replace_printer_link = "[data-testid='replace-printer-link']"
        self.elements.cancel_instant_ink = '[data-testid="cancel-your-plan"]'
        self.elements.cancel_instant_ink = '[data-testid="plan-details-container"] [data-testid="cancel-your-plan"],[data-testid="cancel-your-plan"]'
        self.elements.cancel_paper_add_on = '[data-testid="open-paper-cancelation"]'
        self.elements.contact_support_link = "[data-testid='contact-hp-support']"
        self.elements.shipping_section_title = "p[data-testid='shipping-section-title']"
        self.elements.change_shipping_link = "[data-testid='change-shipping-info']"
        self.elements.billing_section_title = "h5[data-testid='billing-section-title']"
        self.elements.change_billing_info_link = "[data-testid='change-billing-info']"
        self.elements.prepaid_code_link = "[data-testid='redeem-new-offer-button']"
        self.elements.prepaid_code_checkbox = "[data-testid='promo-code-agreement']"
        self.elements.prepaid_modal = "[data-testid='prepaid-modal']"
        self.elements.free_trial_plan_details = "[data-testid='free-months-message']"
        self.elements.paper_free_months = "[data-testid='paper-trial-month-message']"
        self.elements.pause_plan_info = '[data-testid="paused-plan-information"]'
        self.elements.prepaid_code_checkbox = "[data-testid='promo-code-agreement']"
        self.elements.resume_plan_link = '[data-testid="resume-link"]'
        self.elements.plan_details_card_resume_plan_link = '[data-testid="plan-details-container"] [data-testid="resume-link"]'
        self.elements.special_offers_balance = "[data-testid='special-offer-info-text']"
        self.elements.plan_information = "[data-testid='plan-information']"
        self.elements.yearly_plan_information = "[data-testid='yearly-plan-description']"
        self.elements.update_plan_page_content = '[class^="ucde-layout change-plan-layout"]'
        self.elements.yearly_plan_banner = '[data-testid="yearly-plan-information-card-container"]'
        self.elements.change_plan_link_current_plan_card = '[class^="PlanInformationSection__yearly-plan-information-card-section-link"]'
        self.elements.cancel_instant_ink_link_current_plan_card = '[class^="PlanInformationSection__yearly-plan-information-card-section-link"] a'
        self.elements.plan_info_current_plan_card = 'div[class^="PlanInformationSection__yearly-plan-information-card-plan-info"]'
        self.elements.yearly_plan_name_current_plan_card = '[class^="PlanInformationSection__yearly-plan-information-card-plan-name"]'
        self.elements.yearly_plan_page_current_plan_card = '[class^="PlanInformationSection__yearly-plan-information-card-plan-info-pages"] span'
        self.elements.yearly_plan_price_current_plan_card = '[class^="PlanInformationSection__yearly-plan-information-card-plan-info-price"] span'
        self.elements.auto_renew_tooltip = 'div.planDetailsParity__plan-details-info___3yYc_ > div > div:nth-child(1) > div:nth-child(1) > div > div > svg'
        self.elements.disable_now_link = '[data-testid="yearly-plan-disable-now-button"]'
        # Plan Cards
        self.elements.plan_10 = "[data-testid='plans-selector-plan-card-container-0']"
        self.elements.plan_25 = "[data-testid='plans-selector-plan-card-container-1']"
        self.elements.plan_50 = "[data-testid='plans-selector-plan-card-container-2']"
        self.elements.plan_100 = "[data-testid='plans-selector-plan-card-container-3']"
        self.elements.plan_300 = "[data-testid='plans-selector-plan-card-container-4']"
        self.elements.plan_500 = "[data-testid='plans-selector-plan-card-container-5']"
        self.elements.plan_700 = "[data-testid='plans-selector-plan-card-container-6']"
        self.elements.plan_1500 = "[data-testid='plans-selector-plan-card-container-7']"
        self.elements.plan_details_card_billing = '[data-testid = "billing-section-credit-card-number"]'
        self.elements.plans_card = '[id="jarvis-plan-selector"]'
        # Downgrade Plan Modal
        self.elements.downgrade_plan_confirmation = '[data-testid="downgrade-plan-confirmation-modal"]'
        self.elements.cancel_change_plan_button = '[data-testid^="cancel-change-plan-button"]'
        self.elements.cancel_change_plan_link = '[data-testid="pending-plan-banner"] [data-testid="cancel-change-plan-link"]'
        self.elements.undo_plan_change_cancel_button = '[data-testid^="undo-plan-change-cancel-button"]'
        self.elements.undo_plan_change_confirmation = '[data-testid="undo-plan-change-cancel-button"]'
        self.elements.change_plan_button = '[data-testid^="change-plan-button"]'
        self.elements.plan_downgrade_close_modal_button = '[data-testid="downgrade-plan-confirmation-modal"] [class^="vn-modal__close"]'
        # Upgrade Plan Modal
        self.elements.upgrade_plan_confirmation = '[data-testid="upgrade-plan-confirmation-modal"]'
        self.elements.upgrade_next_month = '[data-testid="upgrade-next"]'
        self.elements.upgrade_current_month = '[data-testid="upgrade-current"]'
        self.elements.upgrade_plan_close_modal_button = '[data-testid="choose-plan-yearly"]'
        # Yearly plan and yearly plan confirmation modal
        self.elements.use_another_payment_method_link = '[data-testid="use-another-payment-method-link"]'
        self.elements.new_yearly_tab = '[role=tab][id="1"]'
        self.elements.yearly_plans_card_section = '#jarvis-plan-selector'
        self.elements.yearly_plans_container = '[class^="styles__PlanCardContainer"]'
        self.elements.confirm_monthly_to_yearly_plan_chang_model='[data-testid="yearly-plan-selector-arn-step"]'
        self.elements.yearly_plan_model_cancel = '[data-testid="cancel-terms-agreement-button"]'
        self.elements.yearly_plan_Term_of_link= '[class^="label vn-checkbox"] a'
        self.elements.payment_method_text = '#stepper-right-container-1 h1'
        self.elements.new_plan_pending_column = '[class^="PlanInformationSection__yearly-plan-card-information-column"]:nth-child(2)'
        self.elements.yearly_plan_600_tag = '[data-testid="plans-selector-plan-card-2-plan-tag-container"]'
        self.elements.yearly_current_plan_tag_title = "[data-testid$='-plan-tag-title']"
        self.elements.yearly_confirm_your_new_plan_continue_button = '[class="css-1pb3b8k"]'
        self.elements.yearly_plan_change_confirmed_done_button = '[class="css-1pb3b8k"]'
        self.elements.yearly_plan_change_pending_banner = '[class^="yearlyPlan__container"]'
        self.elements.yearly_plan_change_pending_banner_title = '[class^="yearlyPlan__title"]'
        self.elements.yearly_cancel_plan_change_button = '[class^="yearlyPlan__container"] [class="css-1r458h0"]'
        self.elements.yearly_undo_your_plan_upgrade_modal = '[data-testid="undo-plan-change-modal"]'
        self.elements.yearly_undo_upgrade_button = '[data-testid="undo-plan-change-button"]'
        # Pause Plan
        self.elements.plan_100_resume_tag = '[data-testid="plans-selector-plan-card-3-plan-tag-container"]'
        self.elements.plan_100_resume_button = '[data-testid="plans-selector-resume-plan-button-3"]'
        # Header
        self.elements.header_cancel_link = "[data-testid='page-header-subtitle'] [data-testid='cancel-your-plan']"
        self.elements.header_remove_paper_link = "[data-testid='page-header-subtitle'] [data-testid='legal-remove-paper-link']"
        self.elements.paper_and_ink_header = "[data-testid='page-header-subtitle']"
        # Page elements
        self.elements.page_title = "[id='change-plan'] [data-testid='page-title']"
        self.elements.plan_card_container = "[class^='styles__PlanSelectorContainer']"
        self.elements.plans_card = '[id="jarvis-plan-selector"]'
        self.elements.free_trial_info_card = "[class^='remainingTrialMonthsCard__content']"
        self.elements.free_trial_info = '[class^="remainingTrialMonthsCard__title"]'
        self.elements.disclaimer_card = "[class='disclaimer-container']"
        self.elements.disclaimer_section_yearly = '[class="disclaimer-container-yearly"]'
        self.elements.print_history_link = "[class='disclaimer-container'] > p:nth-child(1) > a"
        self.elements.terms_and_service_link = "[class='disclaimer-container'] > p:nth-child(2) > a"
        self.elements.yearly_disclaimer_session = '[class="disclaimer-container-yearly"]'
        self.elements.yearly_print_history_link = '[data-testid="update-plan-plan-is-listed"]'
        self.elements.yearly_terms_and_service_link = '[class="disclaimer-container-yearly"] > p:nth-child(2) > a'
        self.elements.pending_change_plan = '[data-testid="pending-plan-banner"]'
        self.elements.pending_change_plan_description = '[data-testid="pending-plan-banner"] [data-testid="pending-card-description"]'
        self.elements.change_plan_button_10 = '[data-testid="change-plan-button-10"]'
        self.elements.change_plan_button_25 = '[data-testid="change-plan-button-25"]'
        self.elements.change_plan_button_50 = '[data-testid="change-plan-button-50"]'
        self.elements.change_plan_button_100 = '[data-testid="change-plan-button-100"]'
        self.elements.change_plan_button_300 = '[data-testid="change-plan-button-300"]'
        self.elements.change_plan_button_500 = '[data-testid="change-plan-button-500"]'
        self.elements.change_plan_button_700 = '[data-testid="change-plan-button-700"]'
        self.elements.change_plan_button_1500 = '[data-testid="change-plan-button-1500"]'
        self.elements.dashboard_plan_selector_paper_card_button = '[data-testid="dashboard-plan-selector-paper-card-button"]'
        self.elements.yearly_tab = "[aria-controls='default-1']"
        self.elements.select_plan_year_button_120 = '[data-testid="plans-selector-select-plan-button-0"]'
        self.elements.select_plan_year_button_300 = '[data-testid="plans-selector-select-plan-button-1"]'
        self.elements.select_plan_year_button_600 = '[data-testid="plans-selector-select-plan-button-2"]'
        self.elements.terms_agreement_checkbox = '[data-testid="terms-agreement"]'
        self.elements.confirm_plan_button = '[data-testid="confirm-terms-agreement-button"]'
        self.elements.change_plan_success_modal = '[data-testid="change-plan-modal"]'
        self.elements.change_plan_success_modal_done_btn = '[class*="planChangeSuccessModalContent__button"] button'
        self.elements.pending_change_plan_banner = '[data-testid="pending-plan-banner"]'
        self.elements.cancel_yearly_plan_change = '[data-testid="cancel-change-plan-link"]'
        self.elements.yearly_plan_change_message = '[id="change-plan-success-message"]'
        # Plan Locators by pages
        self.elements.plan_card_container_selector = "div[data-testid^='plans-selector-plan-card-container']"
        self.elements.plan_pages_title_selector = "h1[data-testid$='-pages-title']"
        self.elements.plan_pages_title_general = "h1[data-testid$='-pages-title']"
        self.elements.select_plan_button_selector = "button[data-testid^='plans-selector-select-plan-button']"
        #Pause Plan
        self.elements.resume_plan_modal = '[data-testid="link-plan-resume-modal"]'
        self.elements.plan_paused_banner = '[data-testid="pause-plan-banner"]'
        self.elements.pause_plan_banner_subtitle = '[data-testid="paused-plan-banner-subtitle"]'
        self.elements.cancel_plan_pause_link = '[data-testid="resume-plan-pause-link"]'
        self.elements.resume_plan_button = '[data-testid="resume-plan-button-modal"]'
        self.elements.keep_paused_button = '[data-testid="keep-paused-button-modal"]'
        self.elements.cancel_plan_change_modal = "[data-testid='undo-plan-change-modal']"
        self.elements.undo_upgrade_button = "[data-testid='undo-plan-change-button']"
        self.elements.undo_plan_change_cancel_button = "[data-testid='undo-plan-change-cancel-button']"

    def get_select_plan_year_button(self, pages: int):
        plan_attr = f"select_plan_year_button_{pages}"
        if hasattr(self, plan_attr):
            return getattr(self, plan_attr)
        else:
            raise ValueError(f"Plan with {pages} pages not found in UpdatePlanPage.")
        
    def get_select_plan_button(self, pages: int):
        plan_attr = f"change_plan_button_{pages}"
        if hasattr(self, plan_attr):
            return getattr(self, plan_attr)
        else:
            raise ValueError(f"Plan with {pages} pages not found in UpdatePlanPage.")

    def get_plan_by_position(self, plan_number: int):
        return self.page.locator(f"[data-testid='plans-selector-plan-card-container-{plan_number}']")
    
    def get_plan_by_name(self, plan_name: int):
        return self.page.locator(f"[data-testid='plans-selector-plan-card-{plan_name}-pages-title']")
    
    def get_plan_by_price(self, plan_price: int):
        return self.page.locator(f"[data-testid='plans-selector-plan-card-{plan_price}-price-title']")

    def get_plan_by_pages(self, pages: int):
        plan_attr = f"plan_{pages}"
        if hasattr(self, plan_attr):
            return getattr(self, plan_attr)
        else:
            raise ValueError(f"Plan with {pages} pages not found in UpdatePlanPage.")

    def choose_yearly_button(self, index: int):
        return self.page.locator(f'[data-testid="plans-selector-select-plan-button-{index}"]')

    def filter_plan_card_by_pages(self, plan_pages: Union[int, str]):
        return self.plan_card_container_selector.filter(
            has=self.page.locator(f"{self.elements.plan_pages_title_general}").filter(has_text=re.compile(f"^{plan_pages}$"))
        )
    @property
    def cancel_instant_ink(self):
        return self.page.locator(self.elements.cancel_instant_ink).last
    
    @property
    def cancel_instant_ink_update_plan_header(self):
        return self.page.locator(self.elements.cancel_instant_ink).first

    @property
    def free_trial_info_card(self):
        return self.page.locator(self.elements.free_trial_info_card).first
    
    def click_yearly_plan_here(self):
        here_link = self.page.locator("#ii-arn-component-cancel-url-id")
        with self.page.context.expect_page() as new_page_info:
            here_link.click()
        new_tab = new_page_info.value
        new_tab.wait_for_load_state()
        return new_tab