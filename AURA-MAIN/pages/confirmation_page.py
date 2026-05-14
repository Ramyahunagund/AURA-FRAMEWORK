from playwright.sync_api import Page
from pages.base_page_object import BasePageObject
import re
class ConfirmationPage(BasePageObject):
    def __init__(self, page: Page):
        super().__init__(page)
        # Plan selection elements
        self.elements.monthly_plan = "[data-testid='i_ink-plan-type-card-select-button']"
        self.elements.ink_cartridges_tab = "[data-testid='ink-only-image-tab']"
        self.elements.paper_cartridges_tab = "[data-testid='ink-paper-image-tab']"
        self.elements.select_plan_button = '[data-testid="consumer-plans-select-plans"], [data-testid="sticky-footer-button"]'
        self.elements.v3_content_area = '[data-testid="v3-content-area"]'
        self.elements.learn_more_ink = "(//a[contains(@class, 'LearnMore')])[1]"
        self.elements.learn_more_ink_paper = "(//a[contains(@class, 'LearnMore')])[2]"
        self.elements.how_it_works = "//div[@role='dialog' and @aria-hidden='false']//div[.='How it works']"  
        self.elements.close_x_button = '//button[@aria-label="Close modal" and not(ancestor::*[@aria-hidden="true"])]'
        self.elements.blue_inf_icon = '[data-testid="plan-card-tooltip"]'
        self.elements.current_monthly_plan = '//div[@class="label css-iv5ce9" and @tabindex="0"]'
        self.elements.current_monthly_charges = '//*[text()="Ink + paper plan"]/preceding::div[@class="styles__PlanPriceContainer-@jarvis/react-instant-ink-plans__sc-r333w4-1 bxcBWX"]/h1'
        self.elements.review_trial_period = 'text=This is your plan when your trial ends on'
        self.elements.review_monthly_plan = '//h6[@class="styles__Frequency-@jarvis/react-smb-instant-ink-signup__sc-1hs3r93-12 iiPtQq"]'
        self.elements.review_monthly_pages = '//p[@class="styles__PagesPerMonth-@jarvis/react-smb-instant-ink-signup__sc-1hs3r93-15 byqQfq"]'
        self.elements.review_monthly_charges = '//p[@class="styles__PricePerMonth-@jarvis/react-smb-instant-ink-signup__sc-1hs3r93-16 jvaxLt"]'
        self.elements.review_trial_period = '//*[text()="This is your plan when your trial ends on"]'
        self.elements.confirmation_page_title = '//*[text()="Confirm your details to receive ink"]'
        self.elements.plan_card_title = '//*[text()="Your Plan"]'
        self.elements.plan_card_black_tick = '//*[@data-testid="plan-card"]/div/*[@fill="currentColor"]'
        self.elements.auto_printer_update = '[data-testid="auto-printer-page"]'
        self.elements.auto_printer_continue = '[data-testid="btn-continue"]'
        self.elements.edit_modal_text = "text=Select your printing plan"
        self.elements.close_plan_modal_button = '[data-testid="plan-modal"] [aria-label="Close modal"]'
        self.elements.plan_more_info = "[data-testid='plans-selector-plan-cards-more-info']"
        self.elements.plan_back_button = "[data-testid='learn-more-ink-back-button']"
        self.elements.learn_more_faq_modal = "[data-testid='learn-more-faq-modal']"
        self.elements.learn_more_faq_back_button = "[data-testid='learn-more-faq-back-button']"
        self.elements.plan_tooltip_icon = '[data-testid="plan-card-tooltip"]'
        self.elements.billing_tooltip_icon = '[data-analyticsid="billing-card-tooltip"]'
        self.elements.pages_per_month = "[class^='styles__PagesPerMonth']"
        # Plan card elements
        self.elements.plan_card = '[data-testid="plan-card"]'
        self.elements.plan_card_title = '[data-testid="plan-card"] [class^="styles__Title"]'
        self.elements.plan_card_info = '[data-testid="plan-card"] [class^="styles__Content"]'
        self.elements.plan_box_footer = '[data-testid="planbox-footer"]'
        #Pay As You Print plan elements
        self.elements.payP_info_icon = '[data-testid="plans-consumer-plan-content-info-icon"]'
        self.elements.payP_info_popup = '[data-testid="plans-desktop-modal-info"]'
        self.elements.payP_info_close = '[data-testid="consumer-plans-details-back"]'
        self.elements.payP_info_X_close = '[class="vn-modal__close css-kgtk0o"]'
        # Shipping elements
        self.elements.shipping_card = '[data-testid="shipping-card"]'
        self.elements.shipping_card_title = '[data-testid="shipping-card"] [class^="styles__Title"]'
        self.elements.shipping_card_description = '[data-testid="shipping-card"] [class^="styles__Description"]'
        self.elements.shipping_address_details = '[data-testid="shipping-card"] [class^="styles__Content"]'
        self.elements.add_shipping_button = "[data-testid='add-shipping'],[data-testid='edit-shipping']"
        self.elements.oobe_add_shipping_button = "[data-testid='add-shipping']"
        self.elements.oobe_add_billing_button = "[data-testid='add-billing']"
        self.elements.shipping_modal = "[data-testid='shipping-modal'] [class^='vn-modal--content']"
        self.elements.shipping_modal_title = '[data-testid="shipping-form"] h4'
        self.elements.shipping_modal_add_phone_string = '[class^="styles__AddPhoneNumber-@jarvis/react-shipping"]'
        self.elements.first_name = 'input[name="firstName"]'
        self.elements.last_name = 'input[name="lastName"]'
        self.elements.company_name_input = '[data-testid="company"]'
        self.elements.phone_number_input = "[data-testid='phoneNumberSmall']"
        self.elements.street1_input = "[data-testid='street1'], #street1"
        self.elements.street2_input = "[data-testid='street2'], #street2"
        self.elements.city_input = "[data-testid='city'], #city"
        self.elements.state_dropdown = "#state"
        self.elements.zip_code_input = "[data-testid='zip-code'], #zip"
        self.elements.country = '[data-testid="country"]'
        self.elements.checkbox_text_message = '[data-testid="text-message-opt-in"]'
        self.elements.checkbox_section_message = '[class^="label vn-checkbox__span"]'
        # self.elements.shipping_checkbox_status = 'input[type="checkbox"][data-testid="text-message-opt-in"]'
        self.elements.shipping_checkbox_status = "[class^='styles__TextMessageOptIn'] span[class^='vn-checkbox__span']"
        self.elements.cancel_button = '[data-testid="cancel-button"]'
        self.elements.skip_button = '[data-testid="refuse-button"]'
        self.elements.save_button = "[data-testid='save-button']"
        self.elements.suggested_address_modal = "div[data-testid='suggested-address-modal']"
        self.elements.suggested_address_option = "#suggested-address"
        self.elements.original_address_option = "#original-address"
        self.elements.ship_to_address_button = "[data-testid='ship-to-address-button']"
        self.elements.ship_to_address_button = "[data-testid='ship-to-address-button']"
        self.elements.error_message = '[class^="styles__ErrorMessage"]'
        self.elements.close_shipping_modal_button = '[data-testid="shipping-modal"] [aria-label="Close modal"]'
        self.elements.receive_update_msg = "text=Add your mobile phone to receive updates about your shipments and subscription status."
        self.elements.receive_update_checkbox = "[data-testid='text-message-opt-in'] input[type='checkbox']"
        self.elements.receive_update_checkbox = "[data-testid='text-message-opt-in'] input[type='checkbox'], [data-testid='text-message-opt-in']"
        self.elements.receive_update_checkbox_text = "text=I'd like to sign up for text messages to receive updates on my HP Instant Ink account."
        self.elements.blacklist_zipcode_error_text = "text=We’re sorry for the inconvenience"
        self.elements.blacklist_zipcode_back_button = "[data-testid='unsupported-postal-code-modal-go-back-button']"
        self.elements.error_message_no_longer_eligible = '[data-testid="error-msg"]'
        self.elements.shipping_card_black_tick = '//*[@data-testid="shipping-card"]/div/*[@fill="currentColor"]'
        self.elements.shipping_form_container = '[data-testid="shipping-form-container"]'
        self.elements.oobe_shipping_card_address_lines = "[data-testid='shipping-card'] [class*='styles__Address'] p"
        self.elements.oobe_billing_card_credit_card_info = "[data-testid='billing-card'] [class*='styles__CreditCardInfo']"
        # Billing PGS elements
        self.elements.billing_modal = "[class^='vn-modal--content']"
        self.elements.billing_box = '[data-testid="billing-modal"] [class^="vn-modal--content"]'
        self.elements.credit_card_radio_option = "[data-testid='credit-card-payment-box'] label"
        self.elements.use_shipping_address = "[data-testid='use-shipping-address'] input[type='checkbox']"
        self.elements.add_billing_button = "[data-testid='add-billing'], [data-testid='edit-billing']"
        self.elements.billing_information = "[data-testid='billing-card'] div p"
        self.elements.billing_company_input = '[data-testid="company-name"]'
        self.elements.tax_id_input = "#tax-id"
        self.elements.tax_id_tooltip = '[class="vn-input__icon"]'
        self.elements.tax_id_tooltip_msg = '[role=tooltip]'
        self.elements.tax_id_tooltip_msg_text = "[data-testid='tax-id-helper-text']"
        self.elements.billing_continue_button = "[data-testid='continue-button']"
        self.elements.iframe_pgs = "#pgs-iframe"
        self.elements.link_payment_provider = "[data-testid='linkpaymentprovider']"
        self.elements.c = "#txtCardNumber"
        self.elements.exp_month = "#drpExpMonth"
        self.elements.exp_year = "#drpExpYear"
        self.elements.cvv_input = "#txtCVV"
        self.elements.billing_next_button = "#btn_pgs_card_add"
        self.elements.sca_save_button = "#btn_pgs_3dcard_add"
        self.elements.iframe_2fa = "#challengeFrame"
        self.elements.authentication_result_2fa = "#selectAuthResult"
        self.elements.acs_submit = "#acssubmit"
        self.elements.edit_billing_button = "[data-testid='edit-billing'], [class^='styles__ManagePaymentText-@monetization/shipping-billing-management']"
        self.elements.consumer_radio_button = '[data-testid="consumer-radio-button"]'
        self.elements.business_radio_button = '[data-testid="business-radio-button"]'
        self.elements.creditcard_radio_button = '[data-testid="credit-card-radio-button"]'
        self.elements.same_as_shipping_checkbox = '[data-testid="use-shipping-address"]'
        self.elements.address_info_card_billing = '[data-testid="address-preview-card"]'
        self.elements.street_name1_billing = "input[name='street1']"
        self.elements.street_name2_billing = "input[name='street2']"
        self.elements.city_billing = "input[name='city']"
        self.elements.state_billing = "div[id='state']"
        self.elements.zip_code_billing = "input[name='zip']"
        self.elements.card_number = "input[id='txtCardNumber']"
        self.elements.card_exp_month_input = "select[name='expMonth']"
        self.elements.card_exp_year_input = "select[name='expYear']"
        self.elements.card_cvv_input = "input[id='txtCVV']"
        self.elements.enter_cvv_error = 'text=" Please review and update your billing information"'
        self.elements.enter_mandatory_error = 'text="class=" (Your Complete Card Number, Expiration Month, Expiration Year, CVV Number)"'
        self.elements.pgs_card_continue = 'button[id="btn_pgs_card_add"]'
        self.elements.billing_card_details = "[data-testid='billing-card'] [class*='styles__Address']"
        self.elements.mm_card_image = "#imgMC"
        self.elements.visa_card_image = "#imgVI"
        self.elements.ae_card_image = "#imgAX"
        self.elements.discover_card_image = "#imgDI"
        self.elements.billing_black_tick = "[data-testid='billing-card'] [class='css-162lt51']"
        

        self.elements.close_billing_button = "[data-testid='billing-modal'] [class^='vn-modal__close']"
        self.elements.back_button = "[data-testid='previous-screen-button']"
        self.elements.billing_card_info = "[data-analyticsid='billing-card-tooltip']"
        self.elements.btn_pgs_card_cancel = "#btn_pgs_card_cancel"
        self.elements.btn_link_payment_method = '[data-testid="link-payment-hyperlink"]'
         
        #  Billing model
        self.elements.first_name_input_field ="[data-testid='first-name-input-field']"
        self.elements.last_name_input_field ="[data-testid='last-name-input-field']"
        self.elements.street1_input_field ="[class^='styles__StyledTextBox-@jarvis/react-billing'] #street1"
        self.elements.street2_input_field ="[class^='styles__StyledTextBox-@jarvis/react-billing'] #street2"
        self.elements.city_input_field ="[class^='styles__StyledTextBox-@jarvis/react-billing'] #city"
        self.elements.state_dropdown_field ="[class^='styles__StyledSelect-@jarvis/react-billing'] #state"
        self.elements.zip_code_input_field ="[class^='styles__StyledTextBox-@jarvis/react-billing'] #zip"
        self.elements.country_input_field ="[class^='styles__StyledTextBox-@jarvis/react-billing'] #country"
        # Billing 2CO elements
        self.elements.iframe_2co = "#cart-iframe"
        self.elements.continue_to_billing = "button.continue-to-billing"
        self.elements.continue_to_payment = "button.continue-to-payment"
        self.elements.card_name_2co = "input[name='name']"
        self.elements.first_name_2co = "input[name='firstName']"
        self.elements.last_name_2co = "input[name='lastName']"
        self.elements.card_number_2co = "input[name='card']"
        self.elements.exp_date_2co = "input[name='date']"
        self.elements.cvv_2co = "input[name='cvv']"
        self.elements.place_order_button = "button.place-order"
        # Billing PayPal elements
        self.elements.paypal_button = '[id^="zoid-paypal-button-"]'
        self.elements.paypal_email_input = "#login_email, #email"
        self.elements.paypal_next_button = '[data-atomic-wait-intent="Submit_Email"], #btnNext'
        self.elements.paypal_password_input = "#password"
        self.elements.paypal_login_button = '[data-atomic-wait-intent="Submit_Password"], #btnLogin'
        self.elements.paypal_agree_button = "#consentButton"
        self.elements.paypal_link = '[data-testid="pay-pal-link"]'
        self.elements.paypal_method_btn = '[data-funding-source="paypal"]'
        self.elements.paypal_hpsmart_return = '[data-testid="return-to-hp-app-button"]'
        self.elements.paypal_status_check = "button:has-text('Check Status')"
        self.elements.paypal_link_done_btn = "button:has-text('Done')"
        self.elements.paypal_overlay = '[id^="zoid-paypal-checkout-"]'
        # Billing Google Pay elements
        self.elements.google_pay_button = '[data-testid="gpay-button"]'
        self.elements.google_pay_iframe = "#pgs-gpay-iframe"
        self.elements.google_pay_email_input = "#identifierId"
        self.elements.google_pay_email_next = "#identifierNext"
        self.elements.google_pay_password_input = "input[name='Passwd']"
        self.elements.google_pay_password_next = "#passwordNext"
        self.elements.google_pay_pay_button = "button:has-text('Pay')"

        # Promotion modal
        self.elements.enter_promo_or_pin_code_button = "[data-testid='apply-promotion-button'],[data-testid='redeem-new-offer-button']"
        self.elements.close_modal_button = "[data-testid='special-offers-modal'] [class^='vn-modal__close'], [data-testid='prepaid-modal'] [class^='vn-modal__close'], [class='vn-modal__close css-kgtk0o']"
        self.elements.promotion_code_input = "[data-testid='code-entry'], [data-testid='promo-code-input-box']"
        self.elements.promotion_apply_button = "button[class*='ApplyButton'], [data-testid='apply-promo-code-button']"
        self.elements.prepaid_value = "[data-testid='prepaid-balance-currency'], [data-testid='replacement-total-prepaid-currency'], [id='benefit-amount']"
        self.elements.raf_months = "[data-testid='refer-a-friend-months']"
        self.elements.ek_months = "[data-testid='enrollment-key-months']"
        self.elements.promo_code_months = "[data-testid='promo-code-months']"
        self.elements.require_billing_message = "[class^='styles__RequireBilling-']"
        self.elements.promo_text = "[class^='styles__EntryPromp']"
        self.elements.sob_special_offer_text = 'text="Special Offers"'
        self.elements.whats_this = '[data-analyticsid="SpecialOffersTooltipLink"]'
        self.elements.whats_this_tooltip = '[role="tooltip"] p'
        self.elements.enter_code_text = '[data-testid="special-offers-box"] p:has-text("Enter promo or PIN code")'
        self.elements.apply_button = "[data-analyticsid='SpecialOffersApplyButton']"
        self.elements.special_offer_applied_text = 'text="Special Offer Applied."'
        self.elements.refer_a_friend_text = 'text="Refer a Friend"'
        self.elements.raf_months_text = "//*[text()='3 months'] | //*[text()='1 month']"
        self.elements.special_offer_box = "[data-testid='special-offers-box']"
        self.elements.what_this_link  = "[data-testid='special-offers-box'] a"
        self.elements.sob_close_modal = "[data-testid='special-offers-modal'] [class^='vn-modal__close']"
        self.elements.sob_modal = "[data-testid='special-offers-modal']"
        self.elements.break_down_credits = "[class^='styles__BreakdownTitle-']"
        self.elements.tooltip_link = "[data-analyticsid='SpecialOffersTooltipLink']"
        self.elements.tooltip_content = "[role='tooltip']"
        self.elements.free_trial_months = "[data-testid='free-trial-months']"
        self.elements.plan_details = "[data-testid='itemized-product-info']"
        self.elements.due_now = "[class^='styles__TotalNow-']"
        self.elements.due_after = "[data-testid='total-after-trial']"
        self.elements.tos_link = "[data-analyticsid='InstantInkTosLink']"
        self.elements.here_link = "#ii-arn-component-cancel-url-id"
        self.elements.disclaimer = "[data-testid='plan-description-arn-component']"
        self.elements.back_button_arn = "button[onclick='window.history.back()']"
        self.elements.automatic_renewal_notice = "[data-testid='arn-modal'] [data-testid='v3-content-arn-component']"
        self.elements.auto_firmware_update_info = "[data-testid='afu-description-arn-component']"
        self.elements.terms_agreement_checkbox = "[data-testid='terms-agreement']"
        self.elements.enroll_button = "[data-testid='redeem-button']"
        self.elements.support_description_arn_component = "[data-testid='support-description-arn-component']"
        self.elements.arn_close_modal = "[data-testid='arn-modal'] button[aria-label='Close modal']"
        self.elements.arn_modal = "[data-testid='arn-modal']"
        self.elements.claim_offer = "[data-testid='apply-ek-code-button']"
        self.elements.loading_billing_continue = "[data-testid='spinner']"
        # Focused paper Add-on modal elements
        self.elements.paper_addon_modal = '[data-testid="focused-paper-addon-section"]'
        self.elements.paper_addon_modal_title = '[data-testid="focused-paper-addon-section"] p:nth-of-type(1)'
        self.elements.paper_addon_modal_title_text = 'Get better prints when you add HP Paper to your plan! Try it for 1 month.'
        self.elements.offers_value_info = '[data-testid="focused-paper-addon-section"] p:nth-of-type(2)'
        self.elements.add_paper_button = '[data-testid="add-paper"]'
        self.elements.skip_paper_button = '[data-testid="skip-paper"]'
        self.elements.learn_more_paper_addon = '[data-testid="learn-more"]'

        # select plans
        self.elements.plan_types = "[class^='styles__BackToPlanTypesButton']"
        self.elements.select_plan_type_page_title = '[class^="styles__Title-@jarvis/react-instant-ink-plans"]'
        self.elements.as_print_plan_info_icon = "[data-testid='plans-consumer-plan-content-info-icon']"
        self.elements.pay_as_you_print_plan_title = "text=Pay As You Print plan"
        self.elements.yearly_plan_title = "text=Ink Yearly Plan"
        self.elements.promo_error_message = "[class^='styles__IconMessage-']"

        #Deeplink Page elements
        self.elements.deeplink_title = "[data-testid='browser-header-content'] h3"
        self.elements.deeplink_subtitle = "[data-testid='why-do-i-need-use-app-link']"
        self.elements.deeplink_modal_content = "//label[text()='Want to finish setup later?']"
        self.elements.deeplink_close_modal = "button.vn-modal__close[aria-label='Close modal']"
        self.elements.deeplink_why_use_app_close = "[data-testid='why-use-app-close-modal-button']"
        self.elements.deeplink_why_use_app_content = "//label[text()='Why do I need to use an app?']"
        self.elements.connect_this_printer = "//button[normalize-space()='Connect this Printer to Instant Ink']"

        # Billing Card Section locator
        self.elements.billing_info_icon = "[data-analyticsid='billing-card-tooltip']"
        self.elements.billing_card_promo_link = "[data-testid='apply-promotion-button'] > span"
        # self.elements.billing_card_details = '[data-testid="billing-card"] [class^="styles__Content"]'
        #self.elements.billing_info_icon_tooltip = "div[class*='root-Tooltip']"
        #self.elements.billing_info_icon_msg = "text=Your billing information is used to continue your subscription after the trial."
        self.elements.billing_header = "text=Billing"
        self.elements.bill_head = "xpath=//*[text()='Select an account type']"
        self.elements.billing_step_one = "text=Step 1 of 2"
        self.elements.address_preview_card = "div[data-testid='address-preview-card']"
        self.elements.account_type_section = "[class*='styles__StyledAccountTypeSection']"
        self.elements.credit_card_payment_box = "[data-testid='credit-card-payment-box']"
        self.elements.shipping_info = "[class*='styles__StyledShippingInfo'] > div:first-of-type"
        self.elements.see_details="xpath=//p[@data-testid='benefits-header']//..//a"
        self.elements.see_details_link = '[data-analyticsid="BenefitsTooltipLink"]'
        self.elements.billing_model_title = "[data-testid='billing-form-provider'] h2"
        self.elements.billing_step_one_message = '[class^="styles__StyledStepTitle-@jarvis/react-billing"]'
        # Billing step two locators
        self.elements.billing_step_two = "text=Step 2 of 2"
        self.elements.complete_your_payment = "text=Complete your payment."
        #self.elements.billing_step_two_box = "[data-testid='billing-form']"

        # Preenroll Select a plan page elements
        self.elements.plan_type_title = 'h5:has-text("Select a plan type")'
        self.elements.payP_card = '[data-testid="i_pay_as_you_print-type-card-content-container"]'
        self.elements.payP_select_btn = '[data-testid="i_pay_as_you_print-plan-type-card-select-button"]'
        self.elements.payP_ksp = '[data-testid="plan-type-card-savings"]:has-text("No monthly fee")'
        self.elements.payP_card_title = '[data-testid="plan-type-card-title"]:has-text("Pay As You Print plan")'
        self.elements.payP_plan_pricing = '[data-testid="plan-type-card-starting-price"]:has-text("$4.99 for each 20-page set")'
        self.elements.payP_radio1 = '[type="radio"][id="e9b05739-dc22-4964-af04-a55b41c33eba"]'
        self.elements.payP_radio2 = '[type="radio"][id="59c6a3f6-4d25-4836-91dc-bf010dbd4b49"]'
        self.elements.Complete_your_payment_ = "text=Complete your payment."
        # Pre-enroll Select a plan page elements
        self.elements.pay_as_you_print_card = '[data-testid="i_pay_as_you_print-type-card-content-container"]'
        self.elements.pay_as_you_print_select_btn = '[data-testid="i_pay_as_you_print-plan-type-card-select-button"]'
        self.elements.monthly_plan_card = '[data-testid="i_ink-type-card-content-container"]'
        self.elements.most_popular_plan_identifier = '[data-testid="card-label-i_ink"]:has-text("MOST POPULAR")'
        self.elements.monthly_ksp = '[data-testid="plan-type-card-savings"]:has-text("Sign up and save up to 50%")'
        self.elements.monthly_card_title = '[data-testid="plan-type-card-title"]:has-text("Monthly plan")'
        self.elements.monthly_plan_pricing = '[data-testid="plan-type-card-starting-price"]:has-text("$1.79/month for 10 pages/month")'
        self.elements.monthly_select_btn = '[data-testid="i_ink-plan-type-card-select-button"]'
        self.elements.monthly_plans_card = '[data-testid="plan-type-selector-content-container"]'
        self.elements.monthly_plans_current_page_plan_section = '[data-testid="card-content-container-combo-box"]'
        self.elements.monthly_plans_plan_section = '[data-testid="card-content-container-plan-info"]'   
        self.elements.yearly_plan_card = '[data-testid="i_yearly_ink-type-card-content-container"]'
        self.elements.best_savings_plan_identifier = '[data-testid="card-label-i_yearly_ink"]:has-text("BEST SAVINGS")'
        self.elements.yearly_ksp = '[data-testid="plan-type-card-savings"]:has-text("Sign up and save up to 60%")'
        self.elements.yearly_card_title = '[data-testid="plan-type-card-title"]:has-text("Yearly plan")'
        self.elements.yearly_plan_pricing = '[data-testid="plan-type-card-starting-price"]:has-text("$18.99 for 120 pages/year ")'
        self.elements.yearly_select_btn = '[data-testid="i_yearly_ink-plan-type-card-select-button"]'
        self.elements.plan_tac_link = "#yearly-terms-and-conditions"
        self.elements.plan_tac_modal = '[data-testid="plan-type-selector-terms-modal-content"]'
        self.elements.plan_tac_modal_title = 'text=Free Instant Ink Printing Terms'
        self.elements.plan_tos_link = "#jarvis-plan-type-selector-terms-of-service"
        self.elements.plan_tos_page = "[id='ntosContent']"
        self.elements.plan_tos_page_title = 'h1:has-text("Instant Ink Terms of Service for Consumer & Business Customers")'
        self.elements.compare_plans_btn = '[data-testid="plan-type-selector-comparison-button"]'
        self.elements.plan_type_back_btn = '[type="button"]:has-text("Plan types")'
        self.elements.plan_type_continue_btn = '[data-testid="consumer-plans-select-plans"]'
        self.elements.modal_close_btn = 'span:has-text("Close")'
        self.elements.compare_plans_modal = '[data-testid="plan-type-comparison-modal"]'
        self.elements.compare_plans_modal_container = '[id="comparison-scroll-container"]'
        self.elements.benefit_never_expire = '[class="tootip-label"]:has-text("Never expire")' # Note that claass name is tootip-label not tooltip-label
        self.elements.benefit_roll_over = '[class="tootip-label"]:has-text("Roll over to next month")'
        self.elements.benefit_throughout_year = '[class="tootip-label"]:has-text("Use pages throughout the year")'
        self.elements.benefit_before_runout = '[class="tootip-label"]:has-text("Ink delivered before you run out")'
        self.elements.benefit_level_monitoring = '[class="tootip-label"]:has-text("Smart ink level monitoring")'
        self.elements.benefit_recycling = '[class="tootip-label"]:has-text("Delivery & recycling")'
        self.elements.benefit_paper_delivery = '[class="tootip-label"]:has-text("Optional HP paper delivery")'

        # Pre-enroll Pay As You Print plans
        self.elements.pay_as_you_print_plan_subtitle = '[data-testid="plans-consumer-plan-content-container"]'
        self.elements.pay_as_you_print_plan_card_radio = '[data-testid="plan-radio-button-i_pay_as_you_print-0"]'
        self.elements.pay_as_you_print_plan_modal = "[data-testid='plans-desktop-modal-info']"
        self.elements.payp_modal_title = '[class^="styles__HeaderContainer"]'
        self.elements.pay_as_you_print_plan_info = "[data-testid='info-container']"
        self.elements.pay_as_you_print_plan_info_text = "[data-testid='info-container'] p"
        self.elements.pay_as_you_print_plan_20_pages_card = "[data-testid='plans-selector-desktop-plan-card-0']"
        self.elements.pay_as_you_print_plan_20_pages_page_title = "[data-testid='plans-selector-plan-card-0-pages-title']"
        self.elements.pay_as_you_print_plan_20_pages_price_title = "[data-testid='plans-selector-plan-card-0-price-title']"
        self.elements.pay_as_you_print_plan_75_pages_card = "[data-testid='plans-selector-desktop-plan-card-1']"
        self.elements.pay_as_you_print_plan_75_pages_page_title = "[data-testid='plans-selector-plan-card-1-pages-title']"
        self.elements.pay_as_you_print_plan_75_pages_price_title = "[data-testid='plans-selector-plan-card-1-price-title']"
        self.elements.pay_as_you_print_plan_footer = "[class^='styles__ModalInfoContainer-@jarvis/react-instant-ink-plans']"
        self.elements.pay_as_you_print_plan_footer_info_icon = "[data-testid='plans-consumer-plan-content-info-icon']"
        self.elements.pay_as_you_print_plan_modal = "[data-testid='plans-desktop-modal-info']"
        self.elements.payp_modal_title = '[class^="styles__HeaderContainer"]'

        # Pre-enroll Yearly plans
        self.elements.yearly_plan_page_title = "[data-testid='plans-consumer-plan-content-container']:has-text('Yearly plans')"
                
        # Yearly plan elements
        self.elements.yearly_plan_info = "[data-testid='info-container'], [class*='UpdatePlanAndShippingContainer']"
        self.elements.yearly_plan_info_text = '[data-testid="info-container"] p'
        self.elements.yealry_plan_card_container = "[class^='styles__PlansContainer']"
        self.elements.yearly_plan_modal = "[data-testid='plans-desktop-modal-info']"
        self.elements.yearly_plan_modal_title = '[class^="styles__HeaderContainer"]'
        # Preenroll elements
        self.elements.preenroll_continue_button = "[data-testid='preenroll-continue-button'], [data-testid='printer-enroll-continue-button'], [data-testid='oobe-enroll-continue-button']"        
        self.elements.yearly_plan_select_btn = '[data-testid="i_yearly_ink-plan-type-card-select-button"]'
        self.elements.connect_later_button = "[data-testid='connect-later-button']"
        self.elements.go_back_button = "[data-testid='go-back-button']"
        self.elements.monthly_plan_title = '//h1[text()="Monthly plans"]'
        self.elements.current_plan_text = '//*[text()="Current page plan selection:"]'
        self.elements.plan_selection_box = '//div[@class="label css-iv5ce9"]'
        self.elements.ink_plan_card = '//div[@class="styles__ItemsContainer-@jarvis/react-instant-ink-plans__sc-1vubsqb-1 jyTNSO"]'
        self.elements.ink_selection_button = '//button[@data-testid="select-plan-ink-only"]'
        self.elements.ink_paper_plan_card = '//div[@class="styles__ItemsContainer-@jarvis/react-instant-ink-plans__sc-1vubsqb-1 iOdFYp"]'
        self.elements.ink_paper_selection_button = '//button[@data-testid="select-plan-ink-and-paper"]'
        self.elements.review_plan_card_description = '[data-testid="plan-card"] [class^="styles__Content"]'
        self.elements.monthly_plan_oobe_title = 'text=Select your printing plan'
        self.elements.plan_modal_subtitle = 'span[data-testid="ii-ink"]'
        self.elements.continue_button_review='[data-testid="preenroll-continue-button"]'
        # Confirmation page elements
        self.elements.edit_plan_button = "[data-testid='edit-plan']"
        self.elements.edit_plan_modal = "[data-testid='plans-consumer-plan-content-container']"
        self.elements.edit_plan_container = "[data-testid='plan-modal'] [role='presentation'] [class^='vn-modal--content']"
        self.elements.edit_shipping_button = '[data-testid="edit-shipping"]'
        self.elements.continue_enrollment_button = "[data-testid='printer-enroll-continue-button'], [data-testid='oobe-enroll-continue-button'], [data-testid='ftm-enroll-continue-button'], [data-testid='oobe-replacement-confirmation-continue-button'], div[class*='ButtonSection'] button:nth-of-type(2)"
        self.elements.hp_checkout_card = "[data-testid='hp-express-checkout-card']"
        self.elements.hp_checkout_button = "[data-testid='choose-HP-checkout']"
        self.elements.add_paypal_button = '[data-testid="pay-pal-button"]'
        self.elements.summary_benefits_header = "[data-testid='benefits-header']"
        self.elements.total_due_after_trial = '[data-testid="total-after-trial"]'
        self.elements.terms_agreement_checkbox = "[data-testid='terms-agreement'], [data-testid='enroll-without-billing-terms-agreement']"
        self.elements.prepaid_terms_agreement_checkbox = "[data-testid='prepaid-terms-agreement']"
        self.elements.enroll_button = "[data-testid='redeem-button'],[data-testid='ftm-redesign-enroll-continue-button']"
        self.elements.skip_trial_button = "[data-testid='skip-trial-button']"
        self.elements.skip_trial_modal = "[data-testid='skip-trial-modal']"
        self.elements.skip_paper_offer = "[data-testid='skip-paper']"
        self.elements.message_add_billing_info = "[class^='styles__Description-@jarvis/react-smb-instant-ink']:has-text('Optional: Add your billing information to avoid service interruptions')"
        self.elements.billing_card = "[data-testid='billing-card'], [data-testid='billing-container']"
        self.elements.billing_card_black_tick = '//*[@data-testid="billing-card"]/div/*[@fill="currentColor"]'
        self.elements.billing_card_title = '[data-testid="billing-card"] [class^="styles__Title"]'
        self.elements.billing_card_description = '[data-testid="billing-card"] [class^="styles__Description"]'
        self.elements.checkout_box = '[data-testid= "hp-express-checkout-card"]'
        self.elements.paypal_checkout_button_iframe = "iframe[src*='paypal.com/smart/button']"
        self.elements.paypal_checkout_button = "img.paypal-button-logo-paypal"
        self.elements.paypal_phone_modal_textbox = "[data-testid='phone-modal-text-box']"
        self.elements.paypal_phone_modal_submit = "[data-testid='signup-missing-phone-modal'] span"
        self.elements.hp_express_checkout_card = '[data-testid="hp-express-checkout-card"]'
        self.elements.billing_card_info_button ="[data-testid='billing-card'] svg"
        self.elements.loading_spinner = '[data-testid="button-spinner"]'
        #paypal
        self.elements.select_login_another_way = '[data-atomic-wait-task="select_login_another_way"]'
        self.elements.paypal_use_password_instead_button = "div[role='dialog'] div>button:nth-child(1)"
        self.elements.paypal_use_password_instead_option = "xpath=//*[text()='Use password instead']"
        self.elements.paypal_addeed_email = '[data-testid="paypal-email"]'
        self.elements.paypal_added_icon = '[class^="styles__PaypalContainer-] svg'
        self.elements.paypal_save_continue_button = "[id='consentButtonpaypal_use_password_instead_button']"
        self.elements.paypal_login_password = "[name='login_password']"
        self.elements.add_paper="[data-testid='add-paper'],[data-testid='paper-addon-checkbox']"
        self.elements.remove_paper="[data-testid='remove-paper'],[data-testid='paper-addon-checkbox']"
        self.elements.oobe_enroll_back_button="[data-testid='oobe-enroll-back-button']"
        self.elements.Tos_link_ARN="xpath=//p[@data-testid='terms-agreement-label']//a[contains(text(),'Terms of Service')]"
        self.elements.arn_close_button="[data-testid='arn-close-button']"
        self.elements.error_msg="[data-testid='error-msg']"
        # Your plan card
        self.elements.planc_value = 'p[class^="styles__PricePerMonth-@jarvis/react-smb-instant-ink-signup_"]'
        self.elements.plan_pages = 'p[class^="styles__PagesPerMonth-@jarvis/react-smb-instant-ink-signup_"]'
        self.elements.plans_consumer_plan_content_container = '[data-testid="plans-consumer-plan-content-container"]'
        self.elements.checkout_enroll_summary = '[data-testid="automatic-renewal-text"] > p:nth-child(3),[data-testid="payment-description-arn-component"]'
        self.elements.individual_plan_info_icon = "[data-testid='plans-consumer-plan-content-info-icon']"
        self.elements.individual_plans_desktop_plan_info = "[data-testid='plans-desktop-plan-info']"
        self.elements.individual_plan_modal_title = "[data-testid='plans-desktop-plan-info'] [class^='styles__Container-'] h1"
        self.elements.individual_plan_modal_pagespermonth = "[data-testid='plans-desktop-plan-info'] [class^='styles__Container-'] h2"
        self.elements.individual_plan_modal_banner = "[data-testid='plans-desktop-plan-info'] [class^='styles__HighlightedInfoContainer-']"
        self.elements.individual_plan_modal_free_month = "[data-testid='plans-desktop-plan-info'] [class^='styles__TrialInfoContent-']"
        self.elements.individual_plan_modal_plan_details = "[data-testid='plans-desktop-plan-info'] [class^='styles__PlanDetailsContainer-']"
        self.elements.individual_plan_modal_back_button = "[data-testid='consumer-plans-details-back']"
        self.elements.individual_plan_modal_select_plan_button = "[data-testid='consumer-plans-details-select']"
        self.elements.individual_plan_modal_cancel_icon = "[data-testid='consumer-plans-details-select']"
        self.elements.plan_modal_footer = '[class^="styles__ModalInfoContainer-@jarvis/react-instant-ink-plans"] span'
        self.elements.plan_modal_x_button = '[data-testid="plan-modal"] [class^="vn-modal__close"]'
        self.elements.select_plan_modal = "[data-testid='plans-consumer-plan-content-container']"
        self.elements.select_50_plan = "[data-testid='plans-selector-desktop-plan-card-1'] span[class^='vn-radio-button__']"
        self.elements.select_300_plan = "[data-testid='plans-selector-desktop-plan-card-3'] span"
        self.elements.plan_card_pagespermonth = "[data-testid='plan-card'] [class^='styles__PagesPerMonth']"
        self.elements.how_it_works_modal = '[data-testid="paper-faq-modal-content"]'
        self.elements.how_it_works_modal_keypoint_link = '[data-testid="savings-ink-keypoint-link-footnote"]'
        self.elements.recycle_link = '[class^="sc-iFwKgL"] a'
        self.elements.how_it_works_modal_x_button = '[data-testid="plan-modal"] [class^="vn-modal__close"]'
        # Plan info modal elements
        self.elements.summary_section_header="[data-testid='summary-section']"
        self.elements.plan_info_question_text = "text='What happens when I print more or less than my plan amount?'"
        self.elements.mobile_ink_image = "[data-testid='mobile-ink-image']"
         # Yearly Plan elements
        self.elements.yearly_plan_container = "[class^='styles__PlansContainer']"
        self.elements.yearly_plan_120_card = "[data-testid='plans-selector-desktop-plan-card-0']"
        self.elements.yearly_plan_120_radio_button ="[data-testid='plan-radio-button-i_yearly_ink-120']"
        self.elements.yearly_plan_600_card = "[data-testid='plans-selector-desktop-plan-card-1']"
        self.elements.yearly_plan_600_radio_button ="[data-testid='plan-radio-button-i_yearly_ink-600']"
        self.elements.yearly_plan_info_icon = "[data-testid='plans-consumer-plan-content-info-icon']"
        self.elements.yearly_plan_info_message = "[class^='styles__ModalInfoContainer-@jarvis/react-instant-ink-plans']"
        self.elements.yearly_plan_info_model = "[data-testid='plans-desktop-modal-info']"
        self.elements.yearly_plan_info_model_x_button ="[class^='vn-modal--dialog vn-modal--content'] [class^='vn-modal__close']"
        self.elements.yearly_plan_info_model_close_button ="[data-testid='consumer-plans-details-back']"
        self.elements.yearly_plan_disclaimer = "[data-testid='consumer-plans-yearly-plan-trial-info']"
        self.elements.free_instant_ink_printing_terms = "[data-testid='free-terms-component']"
        self.elements.fiipt_close_button = "[class^='styles__CloseButton-@jarvis/react-instant-ink-plans']"
        # Enroll step page
        self.elements.oobe_enroll_step_page = "[data-testid='oobe-enroll-step']"
        # Flip Elements
        self.elements.skip_free_months = "[data-testid='refuse-button']"
        self.elements.auto_fill_address = "[data-testid='autofill-input']"
        self.elements.paypal_link = "[data-testid='pay-pal-link']"
        self.elements.flip_start_free_trial = "[data-testid='ftm-redesign-enroll-continue-button']"
        self.elements.flip_skip_button = "[data-testid='flip-skip-button']"
        self.elements.flip_terms_agreement_checkbox = "xpath=//input[@data-testid[contains(.,'terms-agreement')] and @class='css-1l5ptj2-interactive'] //..//span[@class='vn-checkbox__span css-pq8vvd-base-base-Checkbox']"
        self.elements.flip_next_button = "[data-testid='next-button']"
        self.elements.flip_close_button= "xpath=//button[@aria-label='Close modal']"
        self.elements.address_option = "xpath=//span[@id='address-option-0']"
        self.elements.shipping_step_title="[data-testid='ftm-shipping-step-title']"
        self.elements.enter_address_manually = "[data-testid='manually-link']"
        self.elements.add_paper_to_your_plan = "[data-testid='paper-addon-checkbox'] + .vn-checkbox__span"
        self.elements.paper_addon_learn_more = "[data-testid='paper-addon-learn-more'], [data-testid='learn-more']"
        self.elements.flip_paper_addon_container = "[data-testid='flip-paper-addon-container'], [data-testid='paper-addon-section']"
        self.elements.learn_more_faq_back_button = "[data-testid='paper-faq-modal-content'] [data-testid='learn-more-faq-back-button']"
        self.elements.add_tax_id_button="[data-testid='add-tax-id-button']"
        self.elements.view_offer="[data-testid='back-to-offer-button']"
        self.elements.remind_me="[data-testid='remind-later-button']"
        self.elements.skip_offer_link="[data-testid='skip-offer-link']"
        self.elements.enroll_step_skip_button="[data-testid='enroll-step-skip-button']"
        self.elements.before_you_go="//div[@class='vn-modal--body css-kfijvp-body-align-Modal']//div//h3"
        self.elements.flip_shipping_container="[data-testid='shipping-container']"
        self.elements.special_offer_text = "p[class='styles__RequireBilling-@jarvis/react-smb-instant-ink-signup__w7xsxk-12 jcenlh']"
        # Enroll summary header
        self.elements.header_logo='[alt="HP Instant Ink"]'
        self.elements.virtual_assistant='[data-testid="virtual-agent-link"]'
        self.elements.support_phone_number='[data-testid="support-phone-number-link"]'
        self.elements.account_button='[data-testid="account-button"]'
        self.elements.sign_out_link='[data-testid="sign-out-button"]'
        self.elements.country_sector = '[data-testid="country-selector-button"]'
        self.elements.modal_header='[class^="styles__CountrySelectorContainer-@jarvis/react-instant-ink-country-selector"]'
        self.elements.country_dropdown='[data-testid="country-selector-select-country"]'
        self.elements.language_dropdown='[data-testid="country-selector-select-language"]'
        self.elements.country_options='[class^="vn-option icon"]'
        self.elements.language_options='[class^="vn-option css-"]'
        self.elements.country_sector_modal_save = '[data-analyticsid="save_new_preferences"]'
        # self.elements.country_dropdown='[id="vn-select-:rc:"]'
        # self.elements.language_dropdown='[id="vn-select-:re:"]'
        # self.elements.country_options='[role="option"]'
        # self.elements.language_options='[id="vn-select-:re:"]'
        self.elements.direct_debit_button='[data-testid="direct-debit-button"]' 
        self.elements.enroll_step_page = '[data-testid="enroll-step"]'
        self.elements.your_plan_card = "[data-testid='plan-card']"
        self.elements.your_plan_card_title = "[data-testid='plan-card'] div[class^='styles__Title']"
        self.elements.your_plan_card_tooltip = "[data-testid='plan-card-tooltip']"
        self.elements.your_plan_card_frequency = "[data-testid='plan-card'] h6[class^='styles__Frequency']"
        self.elements.your_plan_card_styles_pagespermonth = "[data-testid='plan-card'] p[class^='styles__PagesPerMonth']"
        self.elements.your_plan_card_styles_pricepermonth = "[data-testid='plan-card'] p[class^='styles__PricePerMonth']"
        self.elements.your_plan_card_edit_plan_icon = "[data-testid='edit-plan']"
        self.elements.your_plan_card_planbox_footer = "[data-testid='planbox-footer']"
        self.elements.your_plan_card_planbox_footer_date = "[data-testid='planbox-footer'] strong"
        self.elements.checkout_card = "[data-testid='hp-express-checkout-card']"
        self.elements.enrollment_kit_card = '[class*="styles__PaperAddonSection"]'
        self.elements.create_account_stepper='[aria-label="Step 1"]'
        self.elements.enroll_stepper = '[aria-label="Step 2"]'
        self.elements.enroll_stepper_current = '[aria-label="Step 2 (Current Step)"]'
        self.elements.review_stepper = '[aria-label="Step 3 (Current Step)"]'
        self.elements.review_stepper_not_started = '[aria-label="Step 3"]'
        self.elements.connect_printer='[aria-label="Step 4"]'
        self.elements.blue_line1='xpath=//*[@class="css-1vt578o" or @class="css-et1ihg"][1]'
        self.elements.blue_line2 = 'xpath=//*[@class="css-1vt578o" or @class="css-et1ihg"][2]'
        self.elements.blue_line3 = 'xpath=//*[@class="css-1vt578o" or @class="css-et1ihg"][3]'
        #deep link page screen elements
        self.elements.review_stepper_dp = '[aria-label="Step 3"]'
        self.elements.connect_printer_dp='[aria-label="Step 4 (Current Step)"]'
        #Enrollment Kit Card
        self.elements.enrollment_kit_section = '[class^="styles__SubscriptionStarterSection-@jarvis/react-smb-instant-ink-signup__"]'

        #Pay As You Print plans
        self.elements.pay_as_you_print_plan_subtitle = "[data-testid='plans-selector-plan-cards-subtitle']"
        #self.elements.pay_as_you_print_plan_info = "[data-testid='info-container']"
        self.elements.pay_as_you_print_plan_info = "[data-testid='plans-consumer-plan-content-container']"
        self.elements.pay_as_you_print_plan_info_text = "[data-testid='info-container'] p"
        self.elements.pay_as_you_print_plan_20_pages_card = "[data-testid='plans-selector-desktop-plan-card-0']"
        self.elements.pay_as_you_print_plan_20_pages_page_title = "[data-testid='plans-selector-plan-card-0-pages-title']"
        self.elements.pay_as_you_print_plan_20_pages_price_title = "[data-testid='plans-selector-plan-card-0-price-title']"
        self.elements.pay_as_you_print_plan_75_pages_card = "[data-testid='plans-selector-desktop-plan-card-1']"
        self.elements.pay_as_you_print_plan_75_pages_page_title = "[data-testid='plans-selector-plan-card-1-pages-title']"
        self.elements.pay_as_you_print_plan_75_pages_price_title = "[data-testid='plans-selector-plan-card-1-price-title']"
        self.elements.pay_as_you_print_plan_footer = "[class^='styles__ModalInfoContainer-@jarvis/react-instant-ink-plans']"
        self.elements.pay_as_you_print_plan_footer_info_icon = "[data-testid='plans-consumer-plan-content-info-icon']"
        self.elements.pay_as_you_print_plan_modal = "[data-testid='plans-desktop-modal-info']"
        self.elements.pay_as_you_print_plan_button = "[data-testid='plan-radio-button-i_pay_as_you_print-0']"

        # ink and ink+paper plans 
        self.elements.ink_tab = '#i_ink'              # CSS selector for the "Ink plans" tab
        self.elements.ink_paper_tab = '#i_ink_paper'  # CSS selector for the "Ink + Paper plans" tab

        # Recommended plan elements
        self.elements.recommended_plan_card = "[data-testid='plans-consumer-plan-content-container'] [data-testid^='plans-selector-desktop-plan-card-']:has([data-testid$='-plan-tag-title']), [data-testid='plans-consumer-plan-content-container'] [data-testid^='plans-selector-mobile-plan-card-']:has([data-testid$='-plan-tag-title'])"
        self.elements.recommended_plan_tag = "[data-testid^='plans-selector-desktop-plan-card-']:has([data-testid$='-plan-tag-title']) [data-testid$='-plan-tag-title'], [data-testid^='plans-selector-mobile-plan-card-']:has([data-testid$='-plan-tag-title']) [data-testid$='-plan-tag-title']"
        self.elements.recommended_plan_radio = "[data-testid^='plans-selector-desktop-plan-card-']:has([data-testid$='-plan-tag-title']) [type='radio'], [data-testid^='plans-selector-mobile-plan-card-']:has([data-testid$='-plan-tag-title']) [type='radio']"





    def select_ink_plan(self, plan_pages: str):
        plan_selector = f"label:has([data-testid='plan-radio-button-i_ink-{plan_pages}'])"
        self.page.locator(plan_selector).click()

    def select_paper_plan(self, plan_pages: str):
        plan_selector = f"label:has([data-testid='plan-radio-button-i_ink_paper-{plan_pages}'])"
        self.page.locator(plan_selector).click()

    def select_yearly_plan(self, plan_pages: str):
        plan_selector = f"label:has([data-testid='plan-radio-button-i_yearly_ink-{plan_pages}'])"
        self.page.locator(plan_selector).click()
        return self.page.locator(plan_selector)

    def select_payp_plan(self, plan_pages: int):
        plan_selector = "[data-testid='plan-radio-button-i_pay_as_you_print-0']"
        if plan_pages == 20:
            radio_button = self.pay_as_you_print_plan_20_pages_card.locator(plan_selector)
        elif plan_pages == 75:
            radio_button = self.pay_as_you_print_plan_75_pages_card.locator(plan_selector)
        radio_button.wait_for(state="visible", timeout=10000)
        radio_button.click()

    def plan_info_card(self, card):
        return self.page.locator(f'[data-testid^="plans-selector-desktop-plan-card-{card}"]')

    def plan_pages_month(self, pages: str):
        self.page.locator(f"text={pages} pages/month").is_visible(timeout=60000)
    
    def get_yearly_plan_by_position(self, plan_number: int):
        return self.page.locator(f"[data-testid='plans-selector-desktop-plan-card-{plan_number}']")
    
    def select_yearly_plan_new_ui(self, plan_pages: str):
        """
        Selects a yearly ink plan from the new UI using the provided page tier.
    
        1. Reads the yearly plan card selector from page elements.
        2. Clicks the first matching yearly plan card to activate yearly plan mode.
        3. Builds a dynamic selector for the yearly ink radio option based on `plan_pages`.
        4. Clicks the first matching yearly plan radio option to complete selection.
    
        Args:
            plan_pages (str): Yearly plan page tier to select (for example: "1200").
        """
        card_selector = self.elements.yearly_plan_card
        self.page.locator(card_selector).first.click()
        plan_selector = f"label:has([data-testid='plan-radio-button-i_yearly_ink-{plan_pages}'])"
        self.page.locator(plan_selector).first.click()
 
