from playwright.sync_api import Page
from pages.base_page_object import BasePageObject

class PaperPortalPage(BasePageObject):
    def __init__(self, page: Page):
        super().__init__(page)
        self.elements.paper_claim_continue_button = '[data-testid="instant-paper-pre-enroll-content-continue-button"]'
        self.elements.paper_claim_confirm_button = '[data-testid="instant-paper-plan-review-confirm-button"]'
        self.elements.paper_terms_checkbox = '[data-testid="checkbox-redeem"]'
        self.elements.paper_enroll_button = '[data-testid="redeem-paper-button"]'
        self.elements.paper_enrolled_text = '[data-testid="instant-paper-enrolled-content-enrolled-title"]'