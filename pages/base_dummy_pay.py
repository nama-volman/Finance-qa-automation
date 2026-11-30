import re

from playwright.sync_api import Locator, Page, expect

from pages.base_page import BasePage
from utilities import config
from utilities.config import EMAIL_YAEL, PASSWORD_YAEL
from utilities.navbar_options import NAV_PAGES_0PTIONS

# class NavBar(Enum):
#     dashboard='/'
#     wallets = '/wallats'
#     sendMoney = '/send'

class BaseDummyPayPage(BasePage):
    PATH = config.URL_FINANCE_SITE

    # Create the page object from the Playwright page
    def __init__(self, page: Page) -> None:
        super().__init__(page)

    # The Email field
    @property
    def email_input(self) -> Locator:
        return self.page.get_by_role("textbox", name="Email")

    # The Password field
    @property
    def password_input(self) -> Locator:
        return self.page.get_by_role("textbox", name="Password")

    # The 'Sign in' button
    @property
    def sing_in_btn(self) -> Locator:
        return self.page.get_by_role("button", name="Sign in")

    # ---------- Sidebar / account menu (shared by all logged-in pages) ----------

    # The main area of the page
    @property
    def main_area(self) -> Locator:
        return self.page.get_by_role("main")

    # The button that opens the account menu
    @property
    def account_menu_btn(self) -> Locator:
        return self.page.get_by_role("button", name=re.compile(r"^Account menu"))

    # The 'Profile & Settings' option in the account menu
    @property
    def account_menu_profile_item(self) -> Locator:
        return self.page.get_by_role("menuitem", name="Profile & Settings")

    # The open account menu
    @property
    def account_menu(self) -> Locator:
        # התפריט שנפתח מהכפתור: מייל, Profile & Settings, Sign out
        return self.page.get_by_role("menu")

    # The 'Sign out' option in the account menu
    @property
    def sign_out_item(self) -> Locator:
        return self.page.get_by_role("menuitem", name="Sign out")

    # A sidebar link by its text
    def sidebar_link(self, menu_item: str) -> Locator:
        return self.page.get_by_role("navigation", name="Main").get_by_role("link", name=menu_item, exact=True)

    # The page's main heading by its text
    def page_heading(self, name: str) -> Locator:
        return self.page.get_by_role("heading", level=1, name=name)

    # פותחת את תפריט החשבון (בתחתית הסרגל הצדדי).
    # מחכים קודם שהדף יסיים לטעון: כשהנתונים נטענים הדף מתארך והכפתור זז למטה,
    # ואם התפריט כבר פתוח - הוא נדחף אל מחוץ למסך ואי אפשר ללחוץ עליו.
    # Wait for the page to load and open the account menu
    def open_account_menu(self) -> None:
        self.page.wait_for_load_state("networkidle")
        self.account_menu_btn.click()

    # Sign out from the account menu
    def sign_out(self) -> None:
        self.open_account_menu()
        self.sign_out_item.click()

    # Open Profile & Settings from the account menu
    def go_to_profile_from_account_menu(self) -> None:
        self.open_account_menu()
        self.account_menu_profile_item.click()

    # Open a dropdown and choose an option
    def select_option(self, combobox: Locator, option: str) -> None:
        """The site's dropdowns are custom (not <select>): open, then click the option."""
        combobox.click()
        self.page.get_by_role("option", name=option).click()

    # ---------- Login ----------

    # Click 'Sign in'
    def click_sign_in(self) -> None:
        self.sing_in_btn.highlight()
        self.sing_in_btn.click()


    # Click a sidebar link and check that the URL is correct
    def navigate_to(self, menu_item: str) -> None:
        # Only the sidebar link - the Dashboard also has a "Send money" button
        link = self.sidebar_link(menu_item)
        link.highlight()
        link.click()
        # Verify we landed on the right page
        path = NAV_PAGES_0PTIONS[menu_item]
        expect(self.page).to_have_url(re.compile(re.escape(path) + "$"))



    # Fill the default user's email and password and sign in
    def login_with_valid_credentials(self) -> None:
        self.email_input.fill(EMAIL_YAEL)
        self.password_input.fill(PASSWORD_YAEL)
        self.click_sign_in()
