import re

from playwright.sync_api import Locator, Page

from pages.base_dummy_pay import BaseDummyPayPage


class TransactionHistoryPage(BaseDummyPayPage):

    # Create the page object from the Playwright page
    def __init__(self, page: Page) -> None:
        super().__init__(page)

    # The Transaction History title
    @property
    def history_title(self) -> Locator:
        return self.page_heading("Transaction History")

    # ---------- Filters ----------

    # The 'From date' field
    @property
    def from_date_input(self) -> Locator:
        return self.main_area.get_by_role("textbox", name="From date")

    # The 'To date' field
    @property
    def to_date_input(self) -> Locator:
        return self.main_area.get_by_role("textbox", name="To date")

    # The Type dropdown
    @property
    def type_select(self) -> Locator:
        return self.main_area.get_by_role("combobox", name="Type")

    # The Currency dropdown
    @property
    def currency_select(self) -> Locator:
        return self.main_area.get_by_role("combobox", name="Currency")

    # The Clear button
    @property
    def clear_btn(self) -> Locator:
        return self.main_area.get_by_role("button", name="Clear")

    # ---------- Transactions list ----------

    # All the rows in the transactions list
    @property
    def transactions(self) -> Locator:
        return self.main_area.get_by_role("listitem")

    # The first transaction in the list
    @property
    def first_transaction(self) -> Locator:
        return self.transactions.first.get_by_role("button")

    # The text with the number of transactions
    @property
    def transactions_count_text(self) -> Locator:
        return self.main_area.get_by_text(re.compile(r"^\d+ transactions?$"))

    # The Previous button
    @property
    def previous_btn(self) -> Locator:
        return self.main_area.get_by_role("button", name="Previous")

    # The Next button
    @property
    def next_btn(self) -> Locator:
        return self.main_area.get_by_role("button", name="Next")

    # The 'Page X of Y' text
    @property
    def page_indicator(self) -> Locator:
        return self.main_area.get_by_text(re.compile(r"^Page \d+ of \d+$"))

    # The text shown when no transactions match
    @property
    def no_results_text(self) -> Locator:
        return self.main_area.get_by_text("No matching transactions")

    # The transactions that do not contain the given text
    def rows_without_text(self, text: str) -> Locator:
        return self.transactions.filter(has_not_text=text)

    # ---------- Transaction details dialog ----------

    # The transaction details dialog
    @property
    def transaction_dialog(self) -> Locator:
        return self.page.get_by_role("dialog")

    # The Close button in the dialog
    @property
    def dialog_close_btn(self) -> Locator:
        return self.transaction_dialog.get_by_role("button", name="Close")

    # ---------- Actions ----------

    # Choose a transaction type in the filter
    def select_type(self, transaction_type: str) -> None:
        """'All types' / 'Sent' / 'Received'"""
        self.select_option(self.type_select, transaction_type)

    # Choose a currency in the filter
    def select_currency(self, currency: str) -> None:
        """'ILS' / 'USD' / 'EUR' / 'GBP'"""
        self.select_option(self.currency_select, currency)

    # Click Clear
    def click_clear(self) -> None:
        self.clear_btn.click()

    # Wait for the list and open the first transaction
    def open_first_transaction(self) -> None:
        # Wait until the list has finished loading (the "N transactions" counter appears)
        self.transactions_count_text.wait_for()
        self.first_transaction.click()

    # Close the transaction details dialog
    def close_dialog(self) -> None:
        self.dialog_close_btn.click()

    # Click Next
    def click_next(self) -> None:
        self.next_btn.click()

    # Click Previous
    def click_previous(self) -> None:
        self.previous_btn.click()

    # Wait until the transactions list is loaded
    def wait_for_list_loaded(self) -> None:
        self.transactions_count_text.wait_for()

    # Fill the from and to dates
    def set_date_range(self, from_date: str, to_date: str = "") -> None:
        self.from_date_input.fill(from_date)
        self.to_date_input.fill(to_date)
