from playwright.sync_api import Page
from pages.base_page_object import BasePageObject

class ChangePlanCancellationPage(BasePageObject):
    def __init__(self, page: Page):
        super().__init__(page)
        # Change Plan modal
        self.elements.change_plan_link = '[class^="changePlanModalContent__change-plan-container"]'
        self.elements.return_to_cancellation_button = '#jarvis-plans-retention-plan-selector-content button[class^="styles__ReturnButton-"], [data-testid="return-to-cancellation"]'
        self.elements.change_plan_modal = '[class^="changePlanModalContent__change-plan-container"], [data-testid="change-plan-card"] h3'
        self.elements.change_plan_title = '#jarvis-plans-retention-plan-selector-content > [class^="styles__Title-"], [data-testid="change-plan-card"] h3'
        self.elements.change_plan_subtitle = '#jarvis-plans-retention-plan-selector-content p[class*="styles__Description-"], [class^="changePlanModalContent__change-plan-header-content"] > p'
        self.elements.change_plan_icon = '#jarvis-plans-retention-plan-selector-content [class^="styles__BenefitsContainer-"] [class^="styles__IconTextContainer-"]:first-child svg, [class^="changePlanModalContent__change-cancel-info-icon_"] svg'
        self.elements.change_plan_shipping_icon = '#jarvis-plans-retention-plan-selector-content [class^="styles__BenefitsContainer-"] [class^="styles__IconTextContainer-"]:nth-child(2) svg, [class^="changePlanModalContent__shipping-info-icon_"] svg'
        self.elements.print_less_message = '#jarvis-plans-retention-plan-selector-content [class^="styles__OptionsContainer-"] > p[class^="styles__OptionsText-"], [class^="changePlanModalContent__footer-text"]'
        self.elements.additional_pages_tooltip = 'p[class^="styles__OptionsText-"] svg, [class^="changePlanModalContent__tooltip-container_"] > svg'
        self.elements.additional_pages_tooltip_content = '[class^="styles__PrintMoreContainer-"] [id^="floating-ui"] div, [data-testid="tooltip-content"]'
        self.elements.upgrade_plan_title = '[data-testid="upgrade-plan-title"]'
        self.elements.upgrade_plan_subtitle = '[data-testid="upgrade-plan-subtitle"]'
        self.elements.current_bc_card = '[data-testid="upgrade-plan-current-bc-card"]'
        self.elements.current_bc_icon = '[data-testid="upgrade-plan-current-bc-card"] svg'
        self.elements.current_bc_radio = '[id="current-billing-cycle-radio"], [data-testid="upgrade-plan-current-bc-card"] input'
        self.elements.next_bc_card = '[data-testid="upgrade-plan-next-bc-card"]'
        self.elements.next_bc_icon = '[data-testid="upgrade-plan-next-bc-card"] svg'
        self.elements.next_bc_radio = '[id="next-billing-cycle-radio"], [data-testid="upgrade-plan-next-bc-card"] input'
        self.elements.back_button_choose_plan = '[class^="confirmPlanChange__confirm-buttons-container_"] button:nth-child(1), [class*="changePlanConfirmModalContent__choose-plan-confirm-buttons-container"] > button:nth-child(1)'
        self.elements.confirm_button_choose_plan = '[data-testid="upgrade-plan-confirm-button"]'
        self.elements.change_plan_10_button = '[data-testid="change-plan-10-pages"]'
        self.elements.change_plan_25_button = '[data-testid="change-plan-25-pages"]'
        self.elements.change_plan_50_button = '[data-testid="change-plan-50-pages"]'
        self.elements.change_plan_100_button = '[data-testid="change-plan-100-pages"]'
        self.elements.change_plan_300_button = '[data-testid="change-plan-300-pages"]'
        self.elements.change_plan_500_button = '[data-testid="change-plan-500-pages"]'
        self.elements.change_plan_700_button = '[data-testid="change-plan-700-pages"]'
        self.elements.change_plan_1500_button = '[data-testid="change-plan-1500-pages"]'
        self.elements.dot_icon_ink = '[class^="changePlanCard__change-plan-card-bullet-ink"]'

    def select_ink_plan(self, plan_pages: str):
        try:
            # new version
            locator = self.page.locator(f'[class^="styles__PlanCardContainer-"]:has-text("{plan_pages}") button')
            locator.click()
        except Exception as e:
            # fallback to old version
            locator = self.page.locator(f'[data-testid="change-plan-{plan_pages}-pages"]')
            locator.click()
