import os

from dotenv import load_dotenv

# Load the variables from the .env file
load_dotenv(override=True)

# ==================== General - all UI pages and tests ====================
# Default timeout (ms), used in: conftest.py
DEFAULT_TIMEOUT_MS = int(os.getenv("DEFAULT_TIMEOUT_MS", "20000"))
# Site address, used in: base_page.py, base_dummy_pay.py, login_page.py, test_login_page.py, test_sign_out.py
URL_FINANCE_SITE="https://dummypay.vercel.app/"


# ==================== API connection ====================
# Used in: api/auth_api.py
SUPABASE_URL= os.getenv("SUPABASE_URL")
SUPABASE_ANON_KEY=os.getenv("SUPABASE_ANON_KEY")

# ==================== Users - login and API ====================
# Yael: default login user and API sender
# Used in: conftest.py, base_dummy_pay.py, test_login_page.py
# Email only: test_navigation.py, test_profile_settings_page.py, test_send_money_api.py
EMAIL_YAEL = os.getenv("EMAIL_YAEL")
PASSWORD_YAEL = os.getenv("PASSWORD_YAEL")
# Naama: second login user and API receiver
# Used in: conftest.py, test_login_page.py
# Email only: test_send_money_api.py, test_send_money_page.py
EMAIL_NAAMA = os.getenv("EMAIL_NAAMA")
PASSWORD_NAAMA = os.getenv("PASSWORD_NAAMA")


# ==================== Wallets page - conversion calculator (negative tests) ====================
# Used in: test_wallets_page.py
# ערכים לא תקינים לבדיקות השליליות של מחשבון ההמרה (Wallets).
# אפשר לשנות אותם מבחוץ דרך קובץ .env או משתנה סביבה באותו שם.
INVALID_AMOUNT_NOT_A_NUMBER = os.getenv("INVALID_AMOUNT_NOT_A_NUMBER", "STRING")
INVALID_AMOUNT_TOO_MANY_DECIMALS = os.getenv("INVALID_AMOUNT_TOO_MANY_DECIMALS", "12.3455476")


# ==================== Payment Cards page - add, delete and duplicate card ====================
# Used in: test_payment_cards_page.py
CARD_DETAILS = {
    "cardholder_name": "Israel Israeli",
    "valid_card_number": "4111111111111111",
    "invalid_card_number": "3111111111111111",
    "valid_expiry": "12/30",
    "invalid_expiry": "12/24",
    "cvv": "123",
}


# ==================== Profile & Settings page - display name ====================
# Used in: test_profile_settings_page.py
# שם תצוגה תקין: 2 עד 50 תווים
PROFILE_DETAILS = {
    "valid_display_name": "QA Tester",
    "too_short_display_name": "A",           # תו אחד - קצר מדי
    "too_long_display_name": "A" * 51,       # 51 תווים - ארוך מדי
}


# ==================== Bank Accounts page - add, delete and duplicate account ====================
# Used in: test_bank_accounts_page.py
# מספר חשבון תקין: 4 עד 20 ספרות
BANK_ACCOUNT_DETAILS = {
    "holder_name": "Israel Israeli",
    "bank_name": "Test Bank",
    "country": "Israel",
    "currency": "ILS",
    "valid_account_number": "12345678",                    # 8 ספרות - תקין
    "too_short_account_number": "123",                     # 3 ספרות - קצר מדי
    "too_long_account_number": "123456789012345678901",    # 21 ספרות - ארוך מדי
}


# ==================== Send Money - API tests ====================
# Used in: test_send_money_api.py
# Amount to send in minor units (100 = 1.00)
AMOUNT_TO_SEND=100
# Email that is not registered on the site
NOT_REGISTERED_EMAIL = "noexists@example.com"



# ==================== Transaction History page - filters ====================
# Used in: test_transaction_history_page.py
HISTORY_FILTERS = {
    "future_date": "2028-01-01",
    "later_date": "2026-11-25",
    "day_with_two_transactions": "2026-11-19",
    "day_text": "Nov 19, 2026",
    "currency": "EUR",
    "currency_symbol": "€",
    "type": "Received",
}
