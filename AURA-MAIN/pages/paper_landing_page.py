from playwright.sync_api import Page
from pages.base_page_object import BasePageObject

class PaperLandingPage(BasePageObject):
    """
    Page Object Model for HP Instant Ink Paper Landing Page (Origami)
    This page is accessible at: {base_url}/paper
    """
    def __init__(self, page: Page):
        super().__init__(page)

        # Hero Banner Section - TC C49177058
        self.elements.hero_banner_section = "#intro"
        self.elements.hero_banner_title = '[data-testid="instant-paper-hero-banner-title"]'
        self.elements.hero_banner_subtitle = '[data-testid="instant-paper-hero-banner-subtitle"]'
        self.elements.hero_banner_description = "[data-testid='hero-description'], [class*='hero'] [class*='description']"
        self.elements.not_subscribed_enroll_link = 'a[data-linkid="ii_paper_hero_cta"]'
        self.elements.add_paper_to_plan_button = '[data-testid="instant-paper-hero-banner-button"]'
        self.elements.hero_banner_image = "[data-testid='instant-paper-hero-image-container-kraft']"

        # Plans Section - TC C49177061
        self.elements.plans_section = "[data-testid='instant-paper-pricing-section']"
        self.elements.plans_section_title = '[data-testid="instant-paper-pricing-title"]'
        self.elements.plan_cards_container = '[data-testid="landing-page-plans-container"]'
        self.elements.plan_card = '[data-testid^="lp-plans-plan-card-"] [class^="styles__PagesContainer-"]'
        self.elements.plan_card_10 = '[data-testid="lp-plans-plan-card-0"]'
        self.elements.plan_card_50 = '[data-testid="lp-plans-plan-card-1"]'
        self.elements.plan_card_100 = '[data-testid="lp-plans-plan-card-2"]'
        self.elements.plan_card_300 = '[data-testid="lp-plans-plan-card-3"]'
        self.elements.plan_card_700 = '[data-testid="lp-plans-plan-card-4"]'
        self.elements.plans_not_subscribed_link = '[data-testid="instant-paper-pricing-enroll-button"]'
        self.elements.plans_add_paper_button = '[data-testid="instant-paper-pricing-add-paper-button"]'
        
        # HP Paper Optimized Section - TC C49177062
        self.elements.hp_paper_optimized_section = "#optimized"
        self.elements.hp_paper_optimized_container = '[data-testid="optimized-section-container"]'
        self.elements.hp_paper_title = '[data-testid="optimized-section-title"]'
        self.elements.hp_paper_text = '[data-testid="our-versatile-paragraph"]'
        self.elements.hp_paper_image = '[data-testid="optimized-section-image"]'

        # Forest Stewardship Section - TC C49177063
        self.elements.forest_stewardship_section = '#eco-friendly'
        self.elements.forest_stewardship_container = '[data-testid="eco-friendly-section-container"]'
        self.elements.forest_stewardship_icon = '#eco-friendly > div > div > svg'
        self.elements.forest_stewardship_title = "#eco-friendly > div > div > h1"
        self.elements.forest_stewardship_text = "#eco-friendly > div > div > p"
        self.elements.forest_stewardship_image = "#eco-friendly > div > img"

        # FAQ Section - TC C49177064
        self.elements.faq_section = "#faq"
        self.elements.faq_title = '[data-testid="fs-title"]'
        self.elements.faq_show_more_button = '[data-testid="show-more-button"]'
        self.elements.faq_question = '[data-testid="accordion"]'
        self.elements.faq_answer = "[id*='item-']"
        self.elements.faq_arrow = '[aria-controls*="item-"]'
        self.elements.faq_tos_link = "a[href*='terms']"
        self.elements.faq_footnotes = '[data-testid="faq-lp-footer-container"]'

        # Common elements
        self.elements.privacy_banner = "[data-testid='privacy-banner'], [class*='cookie-banner']"
        self.elements.accept_privacy_button = "button:has-text('Accept'), [data-testid='accept-cookies']"

    def get_plan_card_by_value(self, plan_value: int):
        """Get a specific plan card by its value (10, 50, 100, 300, 700)"""
        # Map plan values to their corresponding card indices based on HTML structure
        plan_card_mapping = {
            10: 0,   # lp-plans-plan-card-0
            50: 1,   # lp-plans-plan-card-1  
            100: 2,  # lp-plans-plan-card-2
            300: 3,  # lp-plans-plan-card-3
            700: 4   # lp-plans-plan-card-4
        }
        
        if plan_value in plan_card_mapping:
            card_index = plan_card_mapping[plan_value]
            # Use specific data-testid for the plan card
            return self.page.locator(f'[data-testid="lp-plans-plan-card-{card_index}"]')
        else:
            # Fallback to original method if plan value not mapped
            return self.page.locator(f"[data-testid*='plan-card']:has-text('{plan_value}')")

    def get_faq_question_by_index(self, index: int):
        """Get FAQ question by index using BasePageObject's locator access"""
        return self.faq_question.nth(index)

    def get_faq_answer_by_index(self, index: int):
        """Get FAQ answer by index using BasePageObject's locator access"""
        return self.faq_answer.nth(index)