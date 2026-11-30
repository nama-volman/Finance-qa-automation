
import pytest
from playwright.sync_api import expect

from utilities.config import CARD_DETAILS


# Check that the Payment Cards page is displayed
@pytest.mark.positive
@pytest.mark.smoke
def test_payment_cards_page_is_displayed(payment_cards_page):
    expect(payment_cards_page.cards_title).to_be_visible()
    expect(payment_cards_page.add_card_btn).to_be_visible()
    expect(payment_cards_page.simulated_alert).to_be_visible()


# Check that the add card dialog opens, and Cancel closes it
@pytest.mark.positive
@pytest.mark.navigation
def test_add_card_opens_and_cancel_closes_dialog(payment_cards_page):
    payment_cards_page.click_add_card()
    expect(payment_cards_page.add_card_dialog).to_be_visible()
    expect(payment_cards_page.cardholder_name_input).to_be_visible()
    expect(payment_cards_page.card_number_input).to_be_visible()
    expect(payment_cards_page.expiry_input).to_be_visible()
    expect(payment_cards_page.cvv_input).to_be_visible()

    payment_cards_page.cancel_dialog()
    expect(payment_cards_page.add_card_dialog).to_be_hidden()

# Check that adding a valid card shows a success message and adds it to the list
@pytest.mark.positive
@pytest.mark.cards
def test_add_new_card_with_valid_details(payment_cards_page):
    holder = CARD_DETAILS["cardholder_name"]
    number = CARD_DETAILS["valid_card_number"]
    expiry = CARD_DETAILS["valid_expiry"]
    cvv = CARD_DETAILS["cvv"]
    last4 = number[-4:]

    # Arrange: מחכים שהרשימה תיטען וסופרים את כל הכרטיסים
    expect(payment_cards_page.card_items.first.or_(payment_cards_page.empty_state_text)).to_be_visible()
    cards_before = payment_cards_page.card_items.count()

    # Act
    payment_cards_page.add_card(holder, number, expiry, cvv)

    try:
        # Assert: נוסף כרטיס אחד, והוא הכרטיס עם הפרטים שהזנו
        expect(payment_cards_page.card_added_toast).to_be_visible()
        expect(payment_cards_page.card_items).to_have_count(cards_before + 1)
        expect(payment_cards_page.find_card(last4, holder, expiry).first).to_be_visible()
    finally:
        # Cleanup: מוחקים את הכרטיס שהטסט הוסיף
        if payment_cards_page.card_items.count() > cards_before:
            payment_cards_page.delete_card(last4, holder, expiry)
            expect(payment_cards_page.card_items).to_have_count(cards_before)


# Check that an invalid card number shows an error
@pytest.mark.negative
@pytest.mark.cards
def test_add_new_card_with_invalid_card_number(payment_cards_page):
    payment_cards_page.add_card(CARD_DETAILS["cardholder_name"],CARD_DETAILS["invalid_card_number"],CARD_DETAILS["valid_expiry"],CARD_DETAILS["cvv"])
    expect(payment_cards_page.invalid_card_number_message).to_be_visible()



# Check that an expired card shows an error
@pytest.mark.negative
@pytest.mark.cards
def test_add_new_card_with_invalid_expiry_date(payment_cards_page):
    payment_cards_page.add_card(CARD_DETAILS["cardholder_name"],CARD_DETAILS["valid_card_number"],CARD_DETAILS["invalid_expiry"],CARD_DETAILS["cvv"])
    expect(payment_cards_page.invalid_expiry_date_message).to_be_visible()


# בדיקה: מחיקת כרטיס לפי 3 הפרטים - נשאר כרטיס תואם אחד פחות
# Check that deleting a card shows a message and removes it from the list
@pytest.mark.positive
@pytest.mark.cards
def test_delete_card(payment_cards_page):
    last4 = CARD_DETAILS["valid_card_number"][-4:]      # "1111"
    holder = CARD_DETAILS["cardholder_name"]            # "Israel Israeli"
    expiry = CARD_DETAILS["valid_expiry"]               # "12/30"
    card = payment_cards_page.find_card(last4, holder, expiry)

    # Arrange: מחכים שהרשימה תיטען (כרטיסים או "No cards yet"), סופרים, ומוסיפים כרטיס אחד
    expect(payment_cards_page.card_items.first.or_(payment_cards_page.empty_state_text)).to_be_visible()
    cards_before = card.count()

    payment_cards_page.add_card(holder, CARD_DETAILS["valid_card_number"], expiry, CARD_DETAILS["cvv"])

    try:
        expect(card).to_have_count(cards_before + 1)   # מחכה שהכרטיס יופיע

        # Act: מוחקים את הכרטיס לפי הפרטים
        payment_cards_page.delete_card(last4, holder, expiry)

        # Assert: מופיעה הודעת "Card removed." וחזרנו למספר שהיה לפני ההוספה
        expect(payment_cards_page.card_removed_toast).to_be_visible()   # קודם ה-toast, לפני שהוא נעלם
        expect(card).to_have_count(cards_before)
    finally:
        # Cleanup: אם המחיקה נכשלה והכרטיס עדיין קיים - מוחקים אותו, כדי לא להשאיר כרטיסים בחשבון
        if card.count() > cards_before:
            payment_cards_page.delete_card(last4, holder, expiry)


# בדיקה: אסור להוסיף פעמיים כרטיס זהה לחלוטין. האתר כן מאפשר - זה באג (מתועד ב-STD)
# Check that the same card cannot be added twice (known bug: it can)
@pytest.mark.negative
@pytest.mark.cards
@pytest.mark.xfail(strict=True, raises=AssertionError,
                   reason="BUG: the site allows adding the exact same card twice" \
                   "link: https://github.com/nama-volman/Finance-qa-automation/issues/14")
def test_cannot_add_duplicate_card(payment_cards_page):
    last4 = CARD_DETAILS["valid_card_number"][-4:]
    holder = CARD_DETAILS["cardholder_name"]
    expiry = CARD_DETAILS["valid_expiry"]
    card = payment_cards_page.find_card(last4, holder, expiry)

    # Arrange: מחכים שהרשימה תיטען, וסופרים כמה כרטיסים תואמים יש
    expect(payment_cards_page.card_items.first.or_(payment_cards_page.empty_state_text)).to_be_visible()
    cards_before = card.count()

    # תנאי מקדים: באתר אפשר עד 10 כרטיסים. צריך מקום ל-2, אחרת ההוספה תיחסם בגלל המגבלה ולא בגלל הכפילות
    if payment_cards_page.card_items.count() > 8:
        pytest.fail("Need room for 2 cards (site max is 10) - remove cards first")

    cards_added = 0   # כמה כרטיסים השרת באמת הוסיף - כדי לדעת כמה למחוק בסוף

    try:
        # Act: מוסיפים כרטיס, ואז מנסים להוסיף את אותו כרטיס בדיוק פעם נוספת
        payment_cards_page.add_card(holder, CARD_DETAILS["valid_card_number"], expiry, CARD_DETAILS["cvv"])
        expect(card).to_have_count(cards_before + 1)          # הכרטיס הראשון נוסף
        cards_added = 1

        with payment_cards_page.page.expect_response("**/add-payment-card") as server_answer:
            payment_cards_page.add_card(holder, CARD_DETAILS["valid_card_number"], expiry, CARD_DETAILS["cvv"])
        if server_answer.value.ok:
            cards_added = 2

        # Assert: השרת צריך לדחות את הכרטיס הכפול (בפועל הוא מאשר - זה הבאג)
        assert not server_answer.value.ok, "BUG: the duplicate card was accepted by the server"
        expect(card).to_have_count(cards_before + 1)          # ונשאר רק כרטיס אחד חדש ברשימה

    finally:
        # Cleanup: סוגרים את חלון ההוספה אם נשאר פתוח, ומוחקים את כל הכרטיסים שהטסט הוסיף
        # מחכים עד 3 שניות שהחלון ייסגר לבד (אנימציית סגירה). רק אם הוא עדיין פתוח - לוחצים Cancel.
        # בלי ההמתנה: is_visible() יכול להחזיר True באמצע האנימציה, והלחיצה על Cancel נכשלת.
        try:
            expect(payment_cards_page.add_card_dialog).to_be_hidden(timeout=3000)
        except AssertionError:
            payment_cards_page.cancel_dialog()
        expect(card).to_have_count(cards_before + cards_added)   # מחכים שהרשימה תציג את כל מה שנוסף
        for _ in range(cards_added):
            remaining = card.count()
            payment_cards_page.delete_card(last4, holder, expiry)
            expect(card).to_have_count(remaining - 1)



