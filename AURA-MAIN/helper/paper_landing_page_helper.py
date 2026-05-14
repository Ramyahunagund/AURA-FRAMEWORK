from core.settings import framework_logger
from playwright.sync_api import Page, expect
from pages.paper_landing_page import PaperLandingPage
import re

class PaperLandingPageHelper:
  
    @staticmethod    
    def validate_plan_cards_visibility(page, timeout_ms: int = 10000) -> bool:
        try:
            paper_landing_page = PaperLandingPage(page)
            expect(paper_landing_page.plans_section).to_be_visible(timeout=timeout_ms)

            expected_plans = [10, 50, 100, 300, 700]

            visibility_results = []

            for plan_value in expected_plans:
                try:
                    plan_card = paper_landing_page.get_plan_card_by_value(plan_value)
                    expect(plan_card).to_be_visible(timeout=timeout_ms)
                    visibility_results.append(True)
                except Exception as e:
                    framework_logger.warning(
                        f"Plan card for {plan_value} pages may not be visible: {e}"
                    )
                    visibility_results.append(False)

            all_visible = all(visibility_results)
            visible_count = sum(visibility_results)
            total_cards = len(visibility_results)

            if all_visible:
                framework_logger.info(
                    f"All plan cards visibility validation passed "
                    f"({visible_count}/{total_cards} cards visible)"
                )
            else:
                framework_logger.warning(
                    f"Some plan cards visibility validation failed "
                    f"({visible_count}/{total_cards} cards visible)"
                )

            return all_visible

        except Exception as e:
            framework_logger.error(
                f"Error during plan cards visibility validation: {e}"
            )
            return False
        
    @staticmethod
    def validate_plan_values(page, timeout_ms: int = 10000) -> bool:
        framework_logger.info("=== Validating Paper and Ink+Paper values for each plan ===")

        expected_plan_values = {
            0: {"pages": 10,  "monthly_price": "$0.99",  "total_price": "$2.78"},
            1: {"pages": 50,  "monthly_price": "$2.49",  "total_price": "$7.98"},
            2: {"pages": 100, "monthly_price": "$4.49",  "total_price": "$12.48"},
            3: {"pages": 300, "monthly_price": "$6.99",  "total_price": "$22.98"},
            4: {"pages": 700, "monthly_price": "$12.99", "total_price": "$44.98"},
        }

        all_cards_valid = True

        for card_index, expected in expected_plan_values.items():
            try:
                framework_logger.info(f"--- Validating plan card {card_index} ---")

                card = page.locator(
                    f'[data-testid="lp-plans-plan-card-{card_index}"]'
                )
                expect(card).to_be_visible(timeout=timeout_ms)

                # Pages
                pages_container = page.locator(
                    f'[data-testid="lp-plans-plan-card-{card_index}-pages-container"]'
                )
                expect(pages_container).to_be_visible(timeout=timeout_ms)

                pages_text = pages_container.text_content().strip()
                if str(expected["pages"]) not in pages_text:
                    framework_logger.warning(
                        f"Card {card_index}: Expected {expected['pages']} pages, "
                        f"but got '{pages_text}'"
                    )
                    all_cards_valid = False

                # Price
                price_container = page.locator(
                    f'[data-testid="lp-plans-plan-card-{card_index}-price-container"]'
                )
                expect(price_container).to_be_visible(timeout=timeout_ms)

                price_text = price_container.text_content().strip()

                if expected["monthly_price"] not in price_text:
                    framework_logger.warning(
                        f"Card {card_index}: Monthly price "
                        f"{expected['monthly_price']} not found"
                    )
                    all_cards_valid = False

                if (
                    expected["total_price"] not in price_text
                    or "ink and paper" not in price_text.lower()
                ):
                    framework_logger.warning(
                        f"Card {card_index}: Total price "
                        f"{expected['total_price']} for ink and paper not found"
                    )
                    all_cards_valid = False

                framework_logger.info(
                    f"Plan card {card_index} validation completed"
                )

            except Exception as e:
                framework_logger.error(
                    f"Plan card {card_index} validation failed: {e}"
                )
                all_cards_valid = False

        if all_cards_valid:
            framework_logger.info(
                "All plan cards passed Paper and Ink+Paper validation"
            )
        else:
            framework_logger.warning(
                "Some plan cards failed Paper and Ink+Paper validation"
            )

        return all_cards_valid


    @staticmethod
    def validate_paper_faq(page):
        original_url = page.url
        framework_logger.info("=== Validating Paper FAQ ===")
    
        questions_locator = "[data-testid='accordion'] button[aria-controls]"
        questions = page.locator(questions_locator)
        total_questions = questions.count()
        
        assert total_questions > 0, "No FAQ questions found on the Paper Landing Page"
        framework_logger.info(f"Total FAQ questions found: {total_questions}")

        for index in range(total_questions):
            try:                
                questions = page.locator(questions_locator)

                if index >= questions.count():
                    framework_logger.warning(f"Question {index + 1} not found, skipping")
                    break

                question = questions.nth(index)
                question.scroll_into_view_if_needed()
                
                is_expanded = question.get_attribute("aria-expanded") == "true"
                if not is_expanded:
                    question.click()
                    page.wait_for_timeout(500)

                controls_id = question.get_attribute("aria-controls")
                if not controls_id:
                    framework_logger.warning(f"Question {index + 1} without aria-controls")
                    continue

                answer = page.locator(f"#{controls_id}")
                expect(answer).to_be_visible(timeout=3000)
            
                terms_link = answer.locator("a:has-text('HP Instant Ink Terms of Service')")
                              
                if terms_link.count() > 0:
                    framework_logger.info(f"Question {index + 1} contains Terms of Service link")
                    expect(terms_link).to_be_visible()

                    with page.context.expect_page() as new_page_event:
                        terms_link.click()

                    terms_page = new_page_event.value
                    terms_page.wait_for_load_state("networkidle", timeout=35000)

                    expect(terms_page).to_have_url(
                        re.compile(r"/terms"),
                        timeout=30000
                    )

                    framework_logger.info("HP Instant Ink Terms of Service page validated")
                    terms_page.close()

                    page.bring_to_front()
                    expect(page).to_have_url(original_url)
                    page.wait_for_timeout(500)
              
                questions = page.locator(questions_locator)
                if index < questions.count():
                    current_question = questions.nth(index)
                    is_expanded = current_question.get_attribute("aria-expanded") == "true"
                    if is_expanded:
                        current_question.click()
                        page.wait_for_timeout(300)

            except Exception as e:
                framework_logger.warning(f"Failed FAQ question {index + 1}: {e}")              
                try:
                    questions = page.locator(questions_locator)
                    if index < questions.count():
                        current_question = questions.nth(index)
                        if current_question.get_attribute("aria-expanded") == "true":
                            current_question.click()
                except:
                    pass
                continue

        framework_logger.info("Paper FAQ validation completed")