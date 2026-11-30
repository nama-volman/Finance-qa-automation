from playwright.sync_api import Locator, Page

from pages.base_dummy_pay import BaseDummyPayPage
from utilities.config import URL_FINANCE_SITE


class LoginPage(BaseDummyPayPage):
    PATH = URL_FINANCE_SITE

    # Create the page object from the Playwright page
    def __init__(self, page: Page):
        super().__init__(page)


    # The DummyPay title
    @property
    def login_page_title(self) -> Locator:
        return self.page.get_by_text("DummyPay", exact=True)


    # The 'Forgot password?' link
    @property
    def forget_password_link(self) -> Locator:
        return self.page.get_by_role("link", name="Forgot password?")

    # The Dashboard title
    @property
    def dashboard_title(self) -> Locator:
        return self.page.get_by_role("heading", name="Dashboard")



    # The 'Create an account' link
    @property
    def create_account_link(self) -> Locator:
        return self.page.get_by_role("link", name="Create an account")


    # ---------- Validation / error messages ----------

    # The error for an invalid email
    @property
    def email_error(self) -> Locator:
        return self.page.get_by_text("Enter a valid email address.")

    # The error for a missing password
    @property
    def password_error(self) -> Locator:
        return self.page.get_by_text("Enter your password.")

    # The error for a wrong email or password
    @property
    def login_error_alert(self) -> Locator:
        """Shown after submitting a wrong email/password combination."""
        return self.page.get_by_role("alert").filter(has_text="Incorrect email or password.")


    # Highlight the login page title
    def verify_login_page_title(self):
        self.login_page_title.highlight()

    # Fill the given email and password and click 'Sign in'
    def login(self, email: str, password: str) -> None:
        """Fill the form with any credentials (valid or not) and click Sign in."""
        self.email_input.fill(email)
        self.password_input.fill(password)
        self.click_sign_in()

    # Click 'Forgot password?'
    def click_forgot_password(self) -> None:
        self.forget_password_link.click()

    # Click 'Create an account'
    def click_create_account(self) -> None:
        self.create_account_link.click()

