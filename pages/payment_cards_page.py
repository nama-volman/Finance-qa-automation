
import re

from playwright.sync_api import Locator, Page, expect

from pages.base_dummy_pay import BaseDummyPayPage


class PaymentCardsPage(BaseDummyPayPage):

    # Create the page object from the Playwright page
    def __init__(self, page: Page) -> None:
        super().__init__(page)

    # The Payment Cards title
    @property
    def cards_title(self) -> Locator:
        return self.page_heading("Payment Cards")

    # The 'Add card' button on the page
    @property
    def add_card_btn(self) -> Locator:
        return self.main_area.get_by_role("button", name="Add card")

    # The alert box on the page
    @property
    def simulated_alert(self) -> Locator:
        return self.main_area.get_by_role("alert")

    # The text shown when the list is empty
    @property
    def empty_state_text(self) -> Locator:
        return self.main_area.get_by_text("No cards yet")

    # All the cards in the list
    @property  # כל הכרטיסים ברשימה
    def card_items(self) -> Locator:
        return self.page.get_by_test_id("card-item")

    # מוצאת כרטיס לפי 3 הפרטים שמוצגים עליו: 4 ספרות אחרונות, שם בעל הכרטיס ותוקף
    # Find cards by last 4 digits, holder and expiry
    def find_card(self, last4: str, holder: str, expiry: str) -> Locator:
        return (self.card_items
                .filter(has_text=last4)
                .filter(has_text=holder)
                .filter(has_text=f"Exp {expiry}"))

    # ---------- "Add a simulated card" dialog ----------

    # The dialog for adding a card
    @property
    def add_card_dialog(self) -> Locator:
        return self.page.get_by_role("dialog", name="Add a simulated card")

    # The cardholder name field
    @property
    def cardholder_name_input(self) -> Locator:
        return self.add_card_dialog.get_by_role("textbox", name="Cardholder name")

    # The card number field
    @property
    def card_number_input(self) -> Locator:
        return self.add_card_dialog.get_by_role("textbox", name="Card number")

    # The expiry date field
    @property
    def expiry_input(self) -> Locator:
        return self.add_card_dialog.get_by_role("textbox", name="Expiry (MM/YY)")

    # The CVV field
    @property
    def cvv_input(self) -> Locator:
        return self.add_card_dialog.get_by_role("textbox", name="CVV")

    # The Add button in the dialog
    @property
    def dialog_add_btn(self) -> Locator:
        return self.add_card_dialog.get_by_role("button", name="Add card")

    # The Cancel button in the dialog
    @property
    def dialog_cancel_btn(self) -> Locator:
        return self.add_card_dialog.get_by_role("button", name="Cancel")

    # The Close button in the dialog
    @property
    def dialog_close_btn(self) -> Locator:
        return self.add_card_dialog.get_by_role("button", name="Close")
    # The message shown after adding a card
    @property
    def card_added_toast(self)-> Locator:
         return self.page.get_by_role("region", name=re.compile("Notifications")).get_by_text("Simulated card added")

    # The message shown after removing a card
    @property
    def card_removed_toast(self) -> Locator:
        # הודעה זמנית (toast) שמופיעה אחרי מחיקת כרטיס ונעלמת אחרי כמה שניות
        return self.page.get_by_role("region", name=re.compile("Notifications")).get_by_text("Card removed.")

    # The error for an invalid card number
    @property
    def invalid_card_number_message(self)-> Locator:
        return self.add_card_dialog.get_by_text("Card number is not valid (checksum failed).")

    # The error for an expired card
    @property
    def  invalid_expiry_date_message(self)-> Locator:
        return self.add_card_dialog.get_by_text("This card has expired.")



    # ---------- Actions ----------

    # Click 'Add card' on the page
    def click_add_card(self) -> None:
        self.add_card_btn.click()

    # Click Cancel in the dialog
    def cancel_dialog(self) -> None:
        self.dialog_cancel_btn.click()

    # Fill the card form without submitting
    def fill_card_form(self, name: str, number: str, expiry: str, cvv: str) -> None:
        """Fills the form only - does not submit."""
        self.cardholder_name_input.fill(name)
        self.card_number_input.fill(number)
        self.expiry_input.fill(expiry)
        self.cvv_input.fill(cvv)

    # Click the Add button in the dialog
    def click_dialog_add(self) -> None:
        self.dialog_add_btn.click()

    # מוחקת כרטיס לפי 3 הפרטים: לחיצה על Remove בכרטיס ואז אישור בחלון
    # Remove the first matching card and confirm
    def delete_card(self, last4: str, holder: str, expiry: str) -> None:
        self.find_card(last4, holder, expiry).first.get_by_role("button", name="Remove").click()
        self.page.get_by_role("alertdialog").get_by_role("button", name="Remove").click()


    # Open the dialog, fill it and submit
    def add_card(self, name: str, number: str, expiry: str, cvv: str)-> None:
        self.click_add_card()
        expect(self.add_card_dialog).to_be_visible()
        self.fill_card_form(name,number,expiry,cvv)
        self.click_dialog_add()
