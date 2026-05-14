from playwright.sync_api import Page
from pages.base_page_object import BasePageObject

class ShipmentTrackingPage(BasePageObject):
    def __init__(self, page: Page):
        super().__init__(page)
        self.elements.faq_question = '[data-testid="accordion"] button'
        self.elements.faq_answer1 = "#item-0"
        self.elements.faq_answer2 = "#item-1"
        self.elements.faq_answer3 = "#item-2"
        self.elements.faq_answer4 = "#item-3"
        self.elements.tracking_cards = '[class^="shippingTrackingSection__four-cartridges-grid_"], [class^="shippingTrackingSection__default-cartridges"]'
        self.elements.kCartridgeItem = "[data-testid='tracking-card-k']"
        self.elements.cCartridgeItem = "[data-testid='tracking-card-c']"
        self.elements.mCartridgeItem = "[data-testid='tracking-card-m']"
        self.elements.yCartridgeItem = "[data-testid='tracking-card-y']"
        self.elements.cmyCartridgeItem = "[data-testid='tracking-card-cmy']"
        self.elements.paper_tracking_item = '[class^="shippingTrackingSection__paper-card-container"]'
        self.elements.page_title = "#ink-shipment-ucde [data-testid='page-title']"
        self.elements.page_header_subtitle = "[data-testid='page-header-subtitle']"
        self.elements.faq_card = "[data-testid='ink-shipment-jarvis-faq']"
        self.elements.faq_section_title = "[data-testid='show-title']"
        self.elements.faq_overview_link = "[data-testid='shipment-faq-2-plan-overview-link']"
        self.elements.faq_update_plan_link = "[data-testid='shipment-faq-2-change-plan-link']"
        self.elements.faq_recycle_link = "#item-3 a"
        self.elements.cartridge_support_card = "[class='cartridge-container']"
        self.elements.recycle_your_cartridge_link = "[data-testid='recycle-link']"
        self.elements.missing_ink_link = "[data-testid='missing-cartridge-link']"
        self.elements.table_date = "#date button"
        self.elements.table_description = "#description"
        self.elements.table_tracking_number = "#urlText"
        self.elements.table_selector = "[class^='historyTable__selector']"
        self.elements.table_selector_list = "[data-testid='history-table-select-options']"
        self.elements.table_all_history_option = "li[data-value='all']"
        self.elements.table_last_12_months_option = "li[data-value='last_12_months']"
        self.elements.table_2026_option = "li[data-value='2026']"
        self.elements.shipment_history_title = "#Shipment-History"
        self.elements.shipment_history_table = "[data-testid='history-table-container']"
        self.elements.shipment_history_arrow = "[data-testid='history-table-container'] svg"
        self.elements.shipment_history_description = "[class*='activity-description']"
        self.elements.enroll_printer_link = "[data-testid='enroll-printer-link']"
        self.elements.enroll_printer_modal = "[data-testid='enroll-replace-modal']"
        self.elements.printer_selector = "[data-testid='printer-selector']"
        self.elements.tracking_number_link = "[data-testid='tracking-number'] a"
        self.elements.k_cartridge_tracking_card_arrow = "[data-testid='arrow-tracking-card-k']"
        self.elements.c_cartridge_tracking_card_arrow = "[data-testid='arrow-tracking-card-c']"
        self.elements.m_cartridge_tracking_card_arrow = "[data-testid='arrow-tracking-card-m']"
        self.elements.y_cartridge_tracking_card_arrow = "[data-testid='arrow-tracking-card-y']"
        self.elements.page_selector = 'button[aria-label="Select page size"]'
        self.elements.current_page = 'button[aria-label="Page 1"]'
        self.elements.next_page_button = 'button[aria-label="Next page"]'
        self.elements.previous_page_button = 'button[aria-label="Previous page"]'

    
    def get_page_title(self, wait=60000):
        return self.page.wait_for_selector(self.elements.page_title, timeout=wait)
    
    def faq_question(self, index):
        """Returns the locator for a specific FAQ question by index (0-based)."""
        return self.page.locator(self.elements.faq_question).nth(index)
    
    def get_selector(self, name):
        if name in self.elements:
            return self.elements[name]
        raise AttributeError(f"'{self.__class__.__name__}' object has no selector '{name}'")

    def get_cartridge_card_title(self, element):
        return element.locator('[class^="shippingTrackingCard__title"]')
    
    def get_cartridge_card_shipment_date(self, element):
        return element.locator('[class^="shippingTrackingCard__date"]')
    
    def get_cartridge_card_ink_message(self, element):
        return element.locator('[class^="nextShipment__shipmentment-ink-message"]')

    def get_cartridge_card_by_color(self, color: str):
        color_map = {
            "K": self.elements.kCartridgeItem,
            "C": self.elements.cCartridgeItem,
            "M": self.elements.mCartridgeItem,
            "Y": self.elements.yCartridgeItem,
            "CMY": self.elements.cmyCartridgeItem
        }
        if color.upper() in color_map:
            return self.page.locator(color_map[color.upper()])
        else:
            raise ValueError(f"Invalid cartridge color: {color}. Valid options are K, C, M, Y, CMY.")
