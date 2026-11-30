
from playwright.sync_api import Locator, Page

from pages.base_dummy_pay import BaseDummyPayPage


class ForgotPasswordPage(BaseDummyPayPage):
    PATH = "/forgot-password"

    # Create the page object from the Playwright page
    def __init__(self, page: Page) -> None:
        super().__init__(page)

    # The 'Reset your password' title
    @property
    def reset_password_title(self) -> Locator:
        return self.page.get_by_text("Reset your password")

    # The 'Send reset link' button
    @property
    def send_reset_link_btn(self) -> Locator:
        return self.page.get_by_role("button", name="Send reset link")

    # The 'Back to sign in' link
    @property
    def back_to_sign_in_link(self) -> Locator:
        return self.page.get_by_role("link", name="Back to sign in")

    # The error for an invalid email
    @property
    def email_error(self) -> Locator:
        return self.page.get_by_text("Enter a valid email address.")

    # The message shown after a reset link is requested
    @property
    def confirmation_alert(self) -> Locator:
        """Shown after a valid email is submitted ("If an account exists for ...")."""
        return self.page.get_by_role("alert").filter(has_text="If an account exists for")

    # email_input is inherited from BaseDummyPayPage (textbox "Email")

    # ---------- Actions ----------

    # Fill the Email field
    def fill_email(self, email: str) -> None:
        self.email_input.fill(email)

    # Click 'Send reset link'
    def click_send_reset_link(self) -> None:
        self.send_reset_link_btn.click()

    # Fill the email and click 'Send reset link'
    def request_reset_link(self, email: str) -> None:
        self.fill_email(email)
        self.click_send_reset_link()

    # Click 'Back to sign in'
    def click_back_to_sign_in(self) -> None:
        self.back_to_sign_in_link.click()
