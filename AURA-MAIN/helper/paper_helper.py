import re
from pages.overview_page import OverviewPage
from playwright.sync_api import expect
from core.settings import framework_logger
import re

from pages.paper_portal_page import PaperPortalPage


class PaperHelper:

    @staticmethod
    def claim_free_month_by_offer_modal(page):
        overview_page = OverviewPage(page)
        overview_page.wait.paper_modal_claim_free_month(timeout=120000).click()

        paper_portal_page = PaperPortalPage(page)
        paper_portal_page.paper_claim_continue_button.click()
        paper_portal_page.paper_claim_confirm_button.click()
        paper_portal_page.paper_terms_checkbox.click()
        paper_portal_page.paper_enroll_button.click()
        paper_portal_page.wait.paper_enrolled_text(timeout=300000)
