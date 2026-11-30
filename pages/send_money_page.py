import re

from playwright.sync_api import Locator, Page

from pages.base_dummy_pay import BaseDummyPayPage


class SendMoneyPage(BaseDummyPayPage):

    # Create the page object from the Playwright page
    def __init__(self, page: Page) -> None:
        super().__init__(page)

    # The Send Money title
    @property
    def send_money_title(self) -> Locator:
        return self.page_heading("Send Money")

    # The list of progress steps
    @property
    def progress_steps(self) -> Locator:
        return self.main_area.get_by_role("list", name="Progress")

    # ---------- Step 1: Recipient ----------

    # The recipient's email field
    @property
    def recipient_email_input(self) -> Locator:
        return self.main_area.get_by_role("textbox", name="Recipient's email")

    # The 'Find recipient' button
    @property
    def find_recipient_btn(self) -> Locator:
        return self.main_area.get_by_role("button", name="Find recipient")

    # The error message on the page
    @property
    def error_alert(self) -> Locator:
        return self.main_area.get_by_role("alert")

    # The Continue button
    @property
    def continue_btn(self) -> Locator:
        return self.main_area.get_by_role("button", name="Continue")

    # ---------- Step 2: Amount ----------

    # The 'Send from' dropdown
    @property
    def send_from_select(self) -> Locator:
        return self.main_area.get_by_role("combobox", name="Send from")

    # The 'I send' option
    @property
    def i_send_radio(self) -> Locator:
        return self.main_area.get_by_role("radio", name="I send")

    # The 'Recipient gets' option
    @property
    def recipient_gets_radio(self) -> Locator:
        return self.main_area.get_by_role("radio", name="Recipient gets")

    # The Amount field
    @property
    def amount_input(self) -> Locator:
        # Label includes the currency, e.g. "Amount to send (ILS)"
        return self.main_area.get_by_role("textbox", name=re.compile(r"^Amount to send"))

    # The Back button
    @property
    def back_btn(self) -> Locator:
        return self.main_area.get_by_role("button", name="Back")

    # The 'Review transfer' button
    @property
    def review_transfer_btn(self) -> Locator:
        return self.main_area.get_by_role("button", name="Review transfer")

    # ---------- Actions ----------

    # Fill the recipient's email
    def fill_recipient_email(self, email: str) -> None:
        self.recipient_email_input.fill(email)

    # Click 'Find recipient'
    def click_find_recipient(self) -> None:
        self.find_recipient_btn.click()

    # Fill the recipient's email and search
    def find_recipient(self, email: str) -> None:
        self.fill_recipient_email(email)
        self.click_find_recipient()

    # Click Continue
    def click_continue(self) -> None:
        self.continue_btn.click()

    # Click Back
    def click_back(self) -> None:
        self.back_btn.click()

    # Choose the wallet to send from
    def select_send_from(self, wallet: str) -> None:
        self.select_option(self.send_from_select, wallet)

    # Fill the Amount field
    def fill_amount(self, amount: str) -> None:
        self.amount_input.fill(amount)

    # Click 'Review transfer'
    def click_review_transfer(self) -> None:
        self.review_transfer_btn.click()
