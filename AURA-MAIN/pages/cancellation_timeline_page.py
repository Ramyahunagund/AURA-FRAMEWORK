from playwright.sync_api import Page
from pages.base_page_object import BasePageObject

class CancellationTimelinePage(BasePageObject):
    def __init__(self, page: Page):
        super().__init__(page)
        self.elements.close_button = "[data-testid='close-timeline-modal']"
        self.elements.timeline_modal = "[data-testid='cancellation-timeline-modal'],[data-testid='jarvis-react-consumer-layout__jarvis-react-consumer-layout__layout-scrollable-container']"
        self.elements.stepper = "[class^='timelineStepperItem__step-item-info-title_']"
        self.elements.header_icon = '[class^="cancellationTimelineContent__timeline-content-header-icon"], [class^="optimizedCancelPlanBanner__cancel-plan-banner-icon-container"]'
        self.elements.header_title = '[class^="cancellationTimelineContent__timeline-content-header-title"], [data-testid="see-cancellation-timeline"], [class*="optimizedCancelPlanBanner__cancel-plan-banner-goodbye-message"]'
        self.elements.header_subtitle = '[class^="cancellationTimelineContent__timeline-content-header-subline"], [class*="optimizedCancelPlanBanner__cancel-plan-banner-restore-message"]:nth-child(1)'
        self.elements.restore_subscription = '[data-testid="restore-your-subscription"], [data-testid^="restore_subscription"],[class*="optimizedCancelPlanBanner__cancel-plan-banner-restore-message-link"]'
        self.elements.timeline_img = '[data-testid="timeline-header-img"],[class="tradePriceCard__image-content___1HPxH"]'
        self.elements.whats_happens_next = '[data-testid="timeline-header-info"],[class^="cancellationSuccessTimeline__text-title"]'
        self.elements.cancellation_step = '[class^="timelineStepperItem__step-item-info-container"],[class="timelineStepper__timeline-step-container___taxeh"]'
        self.elements.cancellation_step_title = '[class^="timelineStepperItem__step-item-info-title"],[data-testid="undefined-title"]'
        self.elements.first_step_icon = 'div[class*="timelineStepperItem__complete-step"],div[class*="timelineStepper__complete-step"]'
        self.elements.second_step_icon = 'div[class*="timelineStepperItem__current-step"],div[class*="timelineStepper__current-step"], [class^="timelineStepperItem__checkmark-container"]:has-text("2")'
        self.elements.third_step_icon = 'div.timelineStepper__timeline-stepper-container___1LTza > div:nth-child(3), [class^="timelineStepperItem__checkmark-container"]:has-text("3")'
        self.elements.fourth_step_icon =  'div.timelineStepper__timeline-stepper-container___1LTza > div:nth-child(4),[class^="timelineStepperItem__checkmark-container"]:has-text("4")'
        self.elements.fifth_step_icon =  'div.timelineStepper__timeline-stepper-container___1LTza > div:nth-child(5)'
        self.elements.step_icon = '[class^="timelineStepperItem__checkmark-container"]'
        self.elements.whats_happens_next = '[class^="cancellationSuccessTimeline__text-title___2nx-T"],[data-testid="timeline-header-info"]'
        self.elements.cancellation_step = '[class^="timelineStepperItem__step-item-info-container"], [class^="timelineStepper__timeline-step-content"]'
        self.elements.cancellation_step_title = '[class^="timelineStepperItem__step-item-info-title"], [class^="timelineStepper__timeline-step-title"]'
        self.elements.change_your_mind = '[data-testid="cancellation-retention-title"],[class="optimizedCancelPlanBanner__cancel-plan-banner-restore-message___2O6Wu"]'
        self.elements.keep_subscription_as_it_was = '[data-testid="keep-subscription-as-it-was"], [data-testid="cancellation-alternative-keep-subscription-as-it-was"]'
        self.elements.transfer_subscription_link = '[data-testid="transfer-subscription-to-another-printer"],[data-testid="cancellation-alternative-transfer-subscription-to-another-printer"]'
        self.elements.shop_hp_button = '[data-testid="purchase-ink-at-hp-store"],[data-testid="shop_ink-desktop"],[data-testid="purchase-ink-at-hp-store"]'
        self.elements.preview_upcoming_button = '[data-testid="preview-upcoming-bill"],[data-testid="timeline-step3-button-ink"]'
        self.elements.request_recycling_button = '[data-testid="request-recycling-materials"],[data-testid="timeline-step4-button-ink"],[data-testid="request-recycling-materials"]'
        self.elements.cancellation_timeline_close_button = '[class^="vn-modal__close"], [data-testid="close-timeline-modal"]'
        self.elements.back_to_cancel_confirmation = '[data-testid="back-to-cancel-confirmation"]'
        self.elements.resume_instant_ink_subscription = '[data-testid="resume-instant-ink-subscription"],[data-testid="confirm-subscription-resume"]'
        self.elements.see_cancellation_timeline = '[data-testid="see-cancellation-timeline"]'
        self.elements.change_your_mind_description_text = '[data-testid="change-your-mind-description-title"], [class^="cancellationCard__cancellation-card-content-title"],[data-testid="optimized-cancellation-alternative-card"],[data-testid="confirm-subscription-resume-modal-content-resume-button"]'
        self.elements.cancellation_feedback_survey = '[data-testid="optimized-cancellation-feedback-survey-card"]'

    @property
    def shop_hp_button(self):
        return self.page.locator(self.elements.shop_hp_button).first
    
    @property
    def request_recycling_button(self):
        return self.page.locator(self.elements.request_recycling_button).first

    def timeline_stepper_header(self, index: int) -> str:
        self.page.wait_for_selector(self.elements.stepper, timeout=60000)
        return self.page.locator(self.elements.stepper).nth(index)

    def cancellation_step(self, index, timeout=5000):
        self.page.wait_for_selector(self.elements.cancellation_step, timeout=timeout)
        steps = self.page.locator(self.elements.cancellation_step)
        count = steps.count()
        if index >= count:
            raise IndexError(f"Cancellation step index {index} out of range (found {count} steps)")
        step = steps.nth(index)
        step.wait_for(state="visible", timeout=timeout)
        return step
    
    def cancellation_step_title(self, index):
        return self.page.locator(self.elements.cancellation_step_title).nth(index)
    
    def step_icons(self, index):
        return self.page.locator(self.elements.step_icon).nth(index)
    