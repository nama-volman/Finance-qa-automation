
import pytest
from playwright.sync_api import Page, expect

from api.auth_api import create_api_context, get_token
from api.base_api import rpc
from pages.bank_accounts_page import BankAccountsPage
from pages.base_dummy_pay import BaseDummyPayPage
from pages.dashboard_page import DashboardPage
from pages.forgot_password_page import ForgotPasswordPage
from pages.login_page import LoginPage
from pages.notifications_page import NotificationsPage
from pages.payment_cards_page import PaymentCardsPage
from pages.profile_settings_page import ProfileSettingsPage
from pages.send_money_page import SendMoneyPage
from pages.transaction_history_page import TransactionHistoryPage
from pages.wallets_page import WalletsPage
from utilities import config
from utilities import navbar_options as navbar

expect.set_options(timeout=config.DEFAULT_TIMEOUT_MS)

# גודל חלון הדפדפן בכל הטסטים: 1280x1080 במקום ברירת המחדל 1280x720.
# בחלון נמוך הדף מתארך כשהנתונים נטענים, ותפריט החשבון (בתחתית הסרגל) נדחף אל מחוץ למסך.
# Set the browser window size to 1280x1080
@pytest.fixture(scope="session")
def browser_context_args(browser_context_args):
    return {**browser_context_args, "viewport": {"width": 1280, "height": 1080}}


# @pytest.fixture(autouse=True)
# def default_timeout(page: Page) -> None:
#     page.set_default_timeout(config.DEFAULT_TIMEOUT_MS)

# Set the default timeout for all actions in the browser context
@pytest.fixture
def context(context):
    context.set_default_timeout(config.DEFAULT_TIMEOUT_MS)
    return context

# Open the Login page
@pytest.fixture
def login_page(page: Page) -> LoginPage:
    login = LoginPage(page)
    login.open()
    return login


# Open the Forgot Password page
@pytest.fixture
def forgot_password_page(page: Page) -> ForgotPasswordPage:
    forgot = ForgotPasswordPage(page)
    forgot.open()
    return forgot


# Log in and wait for the Dashboard
@pytest.fixture
def logged_in(page):
    dummyPayPage = BaseDummyPayPage(page)
    dummyPayPage.open()
    dummyPayPage.login_with_valid_credentials()
    # Wait until the post-login redirect finishes, so the next click isn't lost
    expect(dummyPayPage.page_heading("Dashboard")).to_be_visible()
    yield dummyPayPage
    # dummyPayPage.logout()



# Log in and return the Dashboard page
@pytest.fixture
def dashboard_page(logged_in):
    return DashboardPage(logged_in.page)   # already here after login


# Log in and open the Wallets page
@pytest.fixture
def wallets_page(logged_in):
    logged_in.navigate_to(navbar.WALLETS)  # click + verify URL
    return WalletsPage(logged_in.page)


# Log in and open the Send Money page
@pytest.fixture
def send_money_page(logged_in):
    logged_in.navigate_to(navbar.SEND_MONEY)
    return SendMoneyPage(logged_in.page)


# Log in and open the Transaction History page
@pytest.fixture
def transaction_history_page(logged_in):
    logged_in.navigate_to(navbar.TRANSACTION_HISTORY)
    return TransactionHistoryPage(logged_in.page)


# Log in and open the Payment Cards page
@pytest.fixture
def payment_cards_page(logged_in):
    logged_in.navigate_to(navbar.PAYMENT_CARDS)
    return PaymentCardsPage(logged_in.page)


# Log in and open the Bank Accounts page
@pytest.fixture
def bank_accounts_page(logged_in):
    logged_in.navigate_to(navbar.BANK_ACCOUNTS)
    return BankAccountsPage(logged_in.page)


# Log in and open the Notifications page
@pytest.fixture
def notifications_page(logged_in):
    logged_in.navigate_to(navbar.NOTIFICATIONS)
    return NotificationsPage(logged_in.page)


# Log in and open the Profile & Settings page
@pytest.fixture
def profile_settings_page(logged_in):
    logged_in.navigate_to(navbar.PROFILE_SETTINGS)
    return ProfileSettingsPage(logged_in.page)


#--------------- API FIXTURES ---------------------
# Return the sender's login token
@pytest.fixture(scope="session")
def token_sender(playwright):
    return get_token(playwright, config.EMAIL_YAEL, config.PASSWORD_YAEL)


# Return the receiver's login token
@pytest.fixture(scope="session")
def token_receiver(playwright):
    return get_token(playwright, config.EMAIL_NAAMA, config.PASSWORD_NAAMA)


# API connection logged in as the sender, closed at the end of the run
@pytest.fixture(scope="session")
def api_sender(playwright, token_sender):
    context = create_api_context(playwright, token_sender)
    yield context
    context.dispose()


# API connection logged in as the receiver, closed at the end of the run
@pytest.fixture(scope="session")
def api_receiver(playwright, token_receiver):
    context = create_api_context(playwright, token_receiver)
    yield context
    context.dispose()


# Look up the receiver by email and return their details
@pytest.fixture(scope="session")
def receiver(api_sender):
    response = rpc(api_sender, "lookup_recipient", {"p_email": config.EMAIL_NAAMA})
    result = response.json()[0]
    assert result["status"] == "found", f"Naama not found: {result}"
    return result
