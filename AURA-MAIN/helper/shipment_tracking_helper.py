from pages.shipment_tracking_page import ShipmentTrackingPage
import test_flows_common.test_flows_common as common
from playwright.sync_api import expect
from core.settings import framework_logger
import time

class ShipmentTrackingHelper:
    @staticmethod
    def verify_cartridge_installed_message(page, cartridge):
        shipment_tracking_page = ShipmentTrackingPage(page)
        cartridges = cartridge.split(",")

        cartridge_locators = {
            "k": shipment_tracking_page.get_selector("kCartridgeItem"),
            "c": shipment_tracking_page.get_selector("cCartridgeItem"),
            "m": shipment_tracking_page.get_selector("mCartridgeItem"),
            "y": shipment_tracking_page.get_selector("yCartridgeItem"),
            "cmy": shipment_tracking_page.get_selector("cmyCartridgeItem")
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
            ShipmentTrackingHelper.verify_cartridge_installed_message(page, cartridge)
        except RuntimeError:
            ShipmentTrackingHelper.verify_cartridge_installed_message(page, cartridge2)

    @staticmethod
    def cartridge_installed_message(page):
        shipment_tracking_page = ShipmentTrackingPage(page)
        
        cartridge_locators = {
            "K": shipment_tracking_page.elements.kCartridgeItem,
            "C": shipment_tracking_page.elements.cCartridgeItem,
            "M": shipment_tracking_page.elements.mCartridgeItem,
            "Y": shipment_tracking_page.elements.yCartridgeItem,
            "CMY": shipment_tracking_page.elements.cmyCartridgeItem
        }

        for cartridge_type in common.printer_colors():
            cartridge_type = cartridge_type.strip()
            if cartridge_type not in cartridge_locators:
                raise RuntimeError(f"Invalid cartridge type: {cartridge_type}")

            cartridge_element = page.wait_for_selector(cartridge_locators[cartridge_type], timeout=20000)
            assert cartridge_element.is_visible(), f"Cartridge {cartridge_type} is not visible."

    @staticmethod
    def click_view_entire_history(page):
        shipment_tracking_page = ShipmentTrackingPage(page)
        shipment_tracking_page.shipment_history_table.wait_for(state="visible", timeout=30000)
        shipment_tracking_page.shipment_history_table.click()

    @staticmethod
    def verify_shipment_tracking_table(page):
        shipment_tracking_page = ShipmentTrackingPage(page)
        shipment_tracking_page.shipment_history_table.wait_for(state="visible", timeout=30000)
        shipment_tracking_page.shipment_history_table.click()

        colors = common.printer_colors()

        page.wait_for_selector(shipment_tracking_page.elements.shipment_history_description, state="visible", timeout=10000)
        rk_k_cmy_text = shipment_tracking_page.shipment_history_description.first.text_content(timeout=1000)
        cartridge_numbers = common.extract_numbers_from_text(rk_k_cmy_text)
        assert len(colors) == len(cartridge_numbers), f"Expected {len(colors)} cartridge numbers, found {len(cartridge_numbers)}"
        assert cartridge_numbers[0] == '1', f"Expected 1 cartridge, found {cartridge_numbers[0]}"
        assert cartridge_numbers[1] == '1', f"Expected 1 cartridge, found {cartridge_numbers[1]}"
        if len(colors) == 4:
            assert cartridge_numbers[2] == '1', f"Expected 1 cartridge, found {cartridge_numbers[2]}"
            assert cartridge_numbers[3] == '1', f"Expected 1 cartridge, found {cartridge_numbers[3]}"

        wk_text = shipment_tracking_page.shipment_history_description.last.text_content(timeout=1000)
        wk_numbers = common.extract_numbers_from_text(wk_text)
        assert len(wk_numbers) == 1, f"Expected 1 Welcome Kit number, found {len(wk_numbers)}"
        assert wk_numbers[0] == '1', f"Expected 1 Welcome Kit, found {wk_numbers[0]}"

    @staticmethod
    def verify_shipment_tracking_header(page, stage_callback=None):
        shipment_tracking_page = ShipmentTrackingPage(page)
        try:
            expect(shipment_tracking_page.page_title).to_be_visible(timeout=90000)
            expect(shipment_tracking_page.page_header_subtitle).to_be_visible(timeout=90000)
            assert shipment_tracking_page.page_title.inner_text() == "Shipment Tracking", f"Page title does not match. Expected: 'Shipment Tracking', Actual: '{shipment_tracking_page.page_title.inner_text()}'"
            assert "Replacement ink cartridges are shipped automatically" in shipment_tracking_page.page_header_subtitle.inner_text(), \
                f"Page subtitle does not match. Expected to contain: 'Replacement ink cartridges are shipped automatically', Actual: '{shipment_tracking_page.page_header_subtitle.inner_text()}'"
            expect(shipment_tracking_page.enroll_printer_link).to_be_visible(timeout=90000)
            shipment_tracking_page.enroll_printer_link.click()
            expect(shipment_tracking_page.enroll_printer_modal).to_be_visible(timeout=90000)
            if stage_callback:stage_callback("enroll_replace_printer_modal", page, screenshot_only=True)
            page.mouse.click(0, 0)
            expect(shipment_tracking_page.printer_selector).to_be_visible(timeout=90000)
            shipment_tracking_page.printer_selector.click()
            time.sleep(2)  # Wait for dropdown to open
            if stage_callback:stage_callback("printer_selector_dropdown", page, screenshot_only=True)
            framework_logger.info("Shipment tracking header verified successfully")
            return True
        except Exception as e:
            framework_logger.error(f"An error occurred during shipment tracking header verification: {e}")
            return False
    
    def get_cartridge_card_background_color(page, cartridge_selector, cartridge_type="four_cartridges"):
        card_container = cartridge_selector.locator('[class*="-container"]').first
        if cartridge_type == "four_cartridges":
            background_color = card_container.evaluate("""element => window.getComputedStyle(element, '::before').backgroundColor""")
        elif cartridge_type == "two_cartridges":
            background_color = card_container.evaluate("""element => window.getComputedStyle(element, '::after').background""")
        else:
            raise ValueError("Invalid cartridge_type. Use 'four_cartridges' or 'two_cartridges'.")
        return background_color
    
    def verify_cartridge_card_details(page, cartridge_color: str):
        shipment_tracking_page = ShipmentTrackingPage(page)
        if cartridge_color.lower() == "k":
            cartridge_card = shipment_tracking_page.kCartridgeItem
            cartridge_card_title = shipment_tracking_page.get_cartridge_card_title(cartridge_card)
            cartridge_card_shipped_date = shipment_tracking_page.get_cartridge_card_shipment_date(cartridge_card)
            cartridge_card_ink_message = shipment_tracking_page.get_cartridge_card_ink_message(cartridge_card)
            assert cartridge_card_title.inner_text() == "Black", f"Expected 'Black', got '{cartridge_card_title.inner_text()}'"
            expect(cartridge_card_shipped_date).to_be_visible(timeout=90000)
            cartridge_card_background_color = ShipmentTrackingHelper.get_cartridge_card_background_color(page, cartridge_card)
            assert cartridge_card_background_color in ["rgb(0, 0, 0)", "rgba(0, 0, 0, 0)"], f"Expected background color is black, got '{cartridge_card_background_color}'"
            assert "is on its way! Expect a delivery in about 10 business days." in cartridge_card_ink_message.inner_text(), \
                f"Expected ink message to contain 'is on its way! Expect a delivery in about 10 business days.', got '{cartridge_card_ink_message.inner_text()}'"
            framework_logger.info("Black cartridge card details verified successfully")
        elif cartridge_color.lower() == "c":
            cartridge_card = shipment_tracking_page.cCartridgeItem
            cartridge_card_title = shipment_tracking_page.get_cartridge_card_title(cartridge_card)
            cartridge_card_shipped_date = shipment_tracking_page.get_cartridge_card_shipment_date(cartridge_card)
            cartridge_card_ink_message = shipment_tracking_page.get_cartridge_card_ink_message(cartridge_card)
            assert cartridge_card_title.inner_text() == "Cyan", f"Expected 'Cyan', got '{cartridge_card_title.inner_text()}'"
            expect(cartridge_card_shipped_date).to_be_visible(timeout=90000)
            cartridge_card_background_color = ShipmentTrackingHelper.get_cartridge_card_background_color(page, cartridge_card)
            assert cartridge_card_background_color == "rgb(27, 164, 240)", f"Expected background color 'rgb(0, 153, 204)', got '{cartridge_card_background_color}'"
            assert "is on its way! Expect a delivery in about 10 business days." in cartridge_card_ink_message.inner_text(), \
                f"Expected ink message to contain 'is on its way! Expect a delivery in about 10 business days.', got '{cartridge_card_ink_message.inner_text()}'"
            framework_logger.info("Cyan cartridge card details verified successfully")
        elif cartridge_color.lower() == "m":
            cartridge_card = shipment_tracking_page.mCartridgeItem
            cartridge_card_title = shipment_tracking_page.get_cartridge_card_title(cartridge_card)
            cartridge_card_shipped_date = shipment_tracking_page.get_cartridge_card_shipment_date(cartridge_card)
            cartridge_card_ink_message = shipment_tracking_page.get_cartridge_card_ink_message(cartridge_card)
            assert cartridge_card_title.inner_text() == "Magenta", f"Expected 'Magenta', got '{cartridge_card_title.inner_text()}'"
            expect(cartridge_card_shipped_date).to_be_visible(timeout=90000)
            cartridge_card_background_color = ShipmentTrackingHelper.get_cartridge_card_background_color(page, cartridge_card)
            assert cartridge_card_background_color == "rgb(247, 68, 139)", f"Expected background color 'rgb(247, 68, 139)', got '{cartridge_card_background_color}'"
            assert "is on its way! Expect a delivery in about 10 business days." in cartridge_card_ink_message.inner_text(), \
                f"Expected ink message to contain 'is on its way! Expect a delivery in about 10 business days.', got '{cartridge_card_ink_message.inner_text()}'"
            framework_logger.info("Magenta cartridge card details verified successfully")
        elif cartridge_color.lower() == "y":
            cartridge_card = shipment_tracking_page.yCartridgeItem
            cartridge_card_title = shipment_tracking_page.get_cartridge_card_title(cartridge_card)
            cartridge_card_shipped_date = shipment_tracking_page.get_cartridge_card_shipment_date(cartridge_card)
            cartridge_card_ink_message = shipment_tracking_page.get_cartridge_card_ink_message(cartridge_card)
            assert cartridge_card_title.inner_text() == "Yellow", f"Expected 'Yellow', got '{cartridge_card_title.inner_text()}'"
            expect(cartridge_card_shipped_date).to_be_visible(timeout=90000)
            cartridge_card_background_color = ShipmentTrackingHelper.get_cartridge_card_background_color(page, cartridge_card)
            assert cartridge_card_background_color == "rgb(254, 217, 49)", f"Expected background color 'rgb(255, 221, 0)', got '{cartridge_card_background_color}'"
            assert "is on its way! Expect a delivery in about 10 business days." in cartridge_card_ink_message.inner_text(), \
                f"Expected ink message to contain 'is on its way! Expect a delivery in about 10 business days.', got '{cartridge_card_ink_message.inner_text()}'"
            framework_logger.info("Yellow cartridge card details verified successfully")
        elif cartridge_color.lower() == "cmy":
            cartridge_card = shipment_tracking_page.cmyCartridgeItem
            cartridge_card_title = shipment_tracking_page.get_cartridge_card_title(cartridge_card)
            cartridge_card_shipped_date = shipment_tracking_page.get_cartridge_card_shipment_date(cartridge_card)
            cartridge_card_ink_message = shipment_tracking_page.get_cartridge_card_ink_message(cartridge_card)
            assert cartridge_card_title.inner_text() == "Tri-Color", f"Expected 'Tri-Color', got '{cartridge_card_title.inner_text()}'"
            expect(cartridge_card_shipped_date).to_be_visible(timeout=90000)
            cartridge_card_background_color = ShipmentTrackingHelper.get_cartridge_card_background_color(page, cartridge_card, cartridge_type="two_cartridges")
            expect_cyan_color = "rgb(27, 164, 240)"
            expect_magenta_color = "rgb(247, 68, 139)"
            expect_yellow_color = "rgb(254, 217, 49)"
            assert expect_cyan_color in cartridge_card_background_color and \
                   expect_yellow_color in cartridge_card_background_color and \
                   expect_magenta_color in cartridge_card_background_color, \
                f"Expected background color to contain '{expect_cyan_color}', '{expect_magenta_color}', and '{expect_yellow_color}', got '{cartridge_card_background_color}'"
            assert "is on its way! Expect a delivery in about 10 business days." in cartridge_card_ink_message.inner_text(),\
                f"Expected ink message to contain 'is on its way! Expect a delivery in about 10 business days.', got '{cartridge_card_ink_message.inner_text()}'"
            framework_logger.info("Tri-Color cartridge card details verified successfully")

    def verify_multiple_cartridge_card_details(page):
        try:
            colors = common.printer_colors()
            for color in colors:
                ShipmentTrackingHelper.verify_cartridge_card_details(page, color)
            framework_logger.info("All cartridge card details verified successfully")
            return True
        except Exception as e:
            framework_logger.error(f"An error occurred during cartridge card details verification: {e}")
            return False

    def verify_shipment_info_after_welcome_kit_shipment(page):
        shipment_tracking_page = ShipmentTrackingPage(page)
        colors = common.printer_colors()
        for color in colors:
            cartridge_card = shipment_tracking_page.get_cartridge_card_by_color(color)
            cartridge_card_ink_message = shipment_tracking_page.get_cartridge_card_ink_message(cartridge_card)
            assert "recently shipped." in cartridge_card_ink_message.inner_text(), f"{color} Cartridge ink message is incorrect after welcome kit shipment."
            framework_logger.info(f"{color} Cartridge ink message verified successfully after welcome kit shipment.")
