import re

from playwright.sync_api import Locator, Page

from pages.base_dummy_pay import BaseDummyPayPage
from utilities.money import parse_amount_to_number


class DashboardPage(BaseDummyPayPage):
    PATH = "/"

    # Create the page object from the Playwright page
    def __init__(self, page: Page) -> None:
        super().__init__(page)

    # The Dashboard title
    @property
    def dashboard_title(self) -> Locator:
        return self.page.get_by_role("heading", name="Dashboard")

    # The 'Welcome back' text
    @property
    def welcome_text(self) -> Locator:
        return self.main_area.get_by_text(re.compile(r"^Welcome back"))

    # The 'Send money' button
    @property
    def send_money_btn(self) -> Locator:
        return self.main_area.get_by_role("link", name="Send money")

    # The 'Total balance' text
    @property
    def total_balance(self) -> Locator:
        return self.main_area.get_by_text("Total balance").first

    # The 'Your balances' title
    @property
    def your_balances_title(self) -> Locator:
        return self.main_area.get_by_role("heading", name="Your balances")

    # The 'Recent transactions' title
    @property
    def recent_transactions_title(self) -> Locator:
        return self.main_area.get_by_text("Recent transactions")

    # The link to all transactions
    @property
    def view_all_transactions_link(self) -> Locator:
        return self.main_area.locator('a[href="/history"]')

    # The 'Exchange rates' title
    @property
    def exchange_rates_title(self) -> Locator:
        return self.main_area.get_by_text("Exchange rates")

    # The link to all notifications
    @property
    def view_all_notifications_link(self) -> Locator:
        return self.main_area.locator('a[href="/notifications"]')

    # ---------- Total balance card ----------

    # The total balance card
    @property
    def total_balance_card(self) -> Locator:
        return self.page.get_by_test_id("total-balance")

    # The amount in the total balance card
    @property
    def total_balance_amount(self) -> Locator:
        # "≈ €3,635.99"
        return self.total_balance_card.locator('[data-slot="card-title"]')

    # The summary in the total balance card
    @property
    def total_balance_summary(self) -> Locator:
        # "2 wallets · shown in EUR"
        return self.total_balance_card.locator('[data-slot="card-content"]')

    # ---------- Wallet cards ("Your balances") ----------

    # All the wallet cards
    @property
    def wallet_cards(self) -> Locator:
        # data-testid="wallet-ILS", "wallet-EUR", ...
        return self.page.locator('[data-testid^="wallet-"]')

    # The wallet card marked 'Preferred'
    @property
    def preferred_wallet_card(self) -> Locator:
        return self.wallet_cards.filter(has_text="Preferred")

    # ---------- Exchange rates card ----------

    # The rate shown on the Dashboard between two currencies
    def rate(self, base: str, target: str) -> Locator:
        # data-testid="rate-EUR-ILS" -> "3.589113"
        return self.page.get_by_test_id(f"rate-{base}-{target}")





    # ---------- Read data (return values, no checks) ----------

    # Wait until the summary and the wallet cards are loaded
    def wait_for_balances_loaded(self) -> None:
        """The page first renders empty cards and fills them a moment later.
        Wait until the summary text and the wallet cards are really there."""
        self.total_balance_summary.filter(has_text="shown in").wait_for()
        self.wallet_cards.first.wait_for()

    # Return the total balance as a number
    def get_total_balance(self) -> float:
        self.wait_for_balances_loaded()
        return parse_amount_to_number(self.total_balance_amount.inner_text())

    # Return the preferred currency code, e.g. "EUR"
    def get_preferred_currency(self) -> str:
        # "2 wallets · shown in EUR" -> "EUR"
        self.wait_for_balances_loaded()
        summary = self.total_balance_summary.inner_text()
        return re.search(r"shown in (\w+)", summary).group(1)

    # Return the number of wallets written in the summary
    def get_wallet_count_from_summary(self) -> int:
        # "2 wallets · shown in EUR" -> 2
        self.wait_for_balances_loaded()
        summary = self.total_balance_summary.inner_text()
        return int(re.search(r"(\d+) wallets?", summary).group(1))

    # Return the balance of each wallet by currency
    def get_wallet_balances(self) -> dict[str, float]:
        """{"ILS": 13000.0, "EUR": 13.93}"""
        self.wait_for_balances_loaded()
        balances = {}
        for card in self.wallet_cards.all():
            currency = card.get_attribute("data-testid").removeprefix("wallet-")
            amount_text = card.locator("p").last.inner_text()   # last <p> = the amount
            balances[currency] = parse_amount_to_number(amount_text)
        return balances

    # Return the currency of the wallet marked 'Preferred'
    def get_preferred_wallet_currency(self) -> str:
        """The currency of the wallet marked with the 'Preferred' badge."""
        return self.preferred_wallet_card.get_attribute("data-testid").removeprefix("wallet-")

    # Return the rate from the preferred currency to the given one
    def get_rate(self, target: str) -> float:
        """Rate from the preferred currency to `target` (1 EUR -> X ILS)."""
        base = self.get_preferred_currency()
        return float(self.rate(base, target).inner_text())






    # ---------- Actions ----------

    # Click 'Send money'
    def click_send_money(self) -> None:
        self.send_money_btn.click()

    # Click the link to all transactions
    def click_view_all_transactions(self) -> None:
        self.view_all_transactions_link.click()

    # Click the link to all notifications
    def click_view_all_notifications(self) -> None:
        self.view_all_notifications_link.click()
