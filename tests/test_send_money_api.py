import uuid
from api.transfers_api import create_quote, execute_transfer, get_funded_wallet
import pytest

from api.base_api import rpc
from api.wallets_api import get_balance
from utilities import config


# Check that both users get a valid and different token
@pytest.mark.positive
@pytest.mark.api
def test_tokens_received(token_sender, token_receiver):
    print("Sender token (first 20 chars):  ", token_sender[:20])
    print("Receiver token (first 20 chars):", token_receiver[:20])

    assert token_sender.startswith("eyJ")
    assert token_receiver.startswith("eyJ")
    assert token_sender != token_receiver



# Check that the sender has at least one wallet
@pytest.mark.positive
@pytest.mark.api
def test_read_sender_wallets(api_sender):
    response = api_sender.get("/rest/v1/wallets?select=currency,balance_minor")
    assert response.status == 200

    wallets = response.json()
    print("Sender wallets (balance in minor units):", wallets)

    assert len(wallets) > 0    # בודק שיש לפחות ארנק אחד


# Check that a registered recipient is found by email
@pytest.mark.positive
@pytest.mark.api
def test_lookup_recipient_found(api_sender):
    response = rpc(api_sender, "lookup_recipient", {"p_email": config.EMAIL_NAAMA})
    assert response.status == 200

    result = response.json()[0]
    print("Recipient lookup result:", result)

    assert result["status"] == "found"
    assert result["email"] == config.EMAIL_NAAMA.lower()

# def test_receiver_fixture(receiver):
#     print(receiver["user_id"], receiver["preferred_currency"])

# Check that a transfer updates both balances, the receiver's history and notifications, and the sender's Dashboard
@pytest.mark.positive
@pytest.mark.api
def test_send_money_success(api_sender, api_receiver, receiver,dashboard_page):
    # for UI test
    total_before = dashboard_page.get_total_balance()
    preferred = dashboard_page.get_preferred_currency()
    print("\nUI Total balance BEFORE transfer:", total_before, preferred)
    
    wallet=get_funded_wallet(api_sender,config.AMOUNT_TO_SEND)
    
    print("\nSender wallet chosen for the transfer:", wallet)
    sender_before = wallet["balance_minor"]

    receiver_currency = receiver["preferred_currency"]
    receiver_before = get_balance(api_receiver, receiver_currency)

    print("\nSender balance BEFORE transfer:  ", sender_before, wallet["currency"], "(minor units)")
    print("\nReceiver balance BEFORE transfer:", receiver_before, receiver_currency, "(minor units)")

    quote_response=create_quote(api_sender, receiver["user_id"], wallet["currency"], config.AMOUNT_TO_SEND)

    assert quote_response.status == 200, quote_response.text()
    quote_result = quote_response.json()
    print("\nQuote created (valid for 60 seconds):", quote_result)

    assert quote_result["sending_amount_minor"] == config.AMOUNT_TO_SEND
    assert quote_result["sending_currency"] == wallet["currency"]
    assert quote_result["receiving_currency"] == receiver_currency
    assert quote_result["recipient_user_id"] == receiver["user_id"]

    execute_response = execute_transfer(api_sender,quote_result["quote_id"])

    assert execute_response.status == 200, execute_response.text()
    transaction = execute_response.json()
    print("\nTransfer executed, transaction:", transaction)

    assert transaction["status"] == "completed"


    sender_after = get_balance(api_sender, wallet["currency"])
    receiver_after = get_balance(api_receiver, receiver_currency)
    print("\nSender balance AFTER transfer:  ", sender_after, wallet["currency"],
          f"(expected {sender_before} - {quote_result['sending_amount_minor']})")
    print("\nReceiver balance AFTER transfer:", receiver_after, receiver_currency,
          f"(expected {receiver_before} + {quote_result['receiving_amount_minor']})")

    assert sender_after == sender_before - quote_result["sending_amount_minor"]
    assert receiver_after == receiver_before + quote_result["receiving_amount_minor"]

    history = rpc(api_receiver, "list_my_transactions", {
        "p_direction": "received",
        "p_limit": 5,
    }).json()
    found = [t for t in history if t["id"] == transaction["id"]]
    print("\nTransfer found in receiver's history:", found)
    assert len(found) == 1, f"Transaction {transaction['id']} not in receiver's history"
    assert found[0]["receiving_amount_minor"] == quote_result["receiving_amount_minor"]


    notifications = api_receiver.get(
        f"/rest/v1/notifications?select=kind,amount_minor,currency"
        f"&transaction_id=eq.{transaction['id']}"
    ).json()
    print("\nReceiver notifications for this transfer:", notifications)

    assert len(notifications) == 1, f"Expected 1 notification, got: {notifications}"
    assert notifications[0]["kind"] == "payment_received"
    assert notifications[0]["amount_minor"] == quote_result["receiving_amount_minor"]
    assert notifications[0]["currency"] == receiver_currency


    #for UI test: the sender's dashboard Total balance went down by the amount sent
    sent = quote_result["sending_amount_minor"] / 100              # minor units -> 1.00
    if wallet["currency"] != preferred:
        sent = sent / dashboard_page.get_rate(wallet["currency"])  # e.g. ILS -> EUR

    dashboard_page.page.reload()
    total_after = dashboard_page.get_total_balance()
    print("\nUI Total balance AFTER transfer:", total_after, preferred,
          f"(expected {total_before} - {sent:.2f})")

    assert total_after == pytest.approx(total_before - sent, abs=0.02)



# Check that looking up your own email returns 'self' without a user id
@pytest.mark.negative
@pytest.mark.api
def test_lookup_recipient_self(api_sender):
    response = rpc(api_sender, "lookup_recipient", {"p_email": config.EMAIL_YAEL})
    assert response.status == 200

    result = response.json()[0]
    print("\nSelf lookup result:", result)

    assert result["status"] == "self"
    assert result["user_id"] is None

# Check that an unregistered email returns 'not_found' without a user id
@pytest.mark.negative
@pytest.mark.api
def test_lookup_recipient_not_registered(api_sender):
    response = rpc(api_sender, "lookup_recipient", {"p_email": config.NOT_REGISTERED_EMAIL})
    assert response.status == 200

    result = response.json()[0]
    print("\nNot-registered lookup result:", result)

    assert result["status"] == "not_found"
    assert result["user_id"] is None

# Check that an invalid email is refused with INVALID_EMAIL
@pytest.mark.negative
@pytest.mark.api
def test_lookup_recipient_invalid_email(api_sender):
    response = rpc(api_sender, "lookup_recipient", {"p_email": "not-an-email"})
    print("\nInvalid email lookup response:", response.status, response.text())

    assert response.status == 400
    assert response.json()["message"].startswith("INVALID_EMAIL")


# Check that a quote above the wallet balance is refused with INSUFFICIENT_FUNDS
@pytest.mark.negative
@pytest.mark.api
def test_quote_insufficient_funds(api_sender, receiver):
    # Step 1: choose a wallet (the first one the sender opened)
    wallets = api_sender.get(
        "/rest/v1/wallets?select=currency,balance_minor&order=created_at.asc"
    ).json()
    wallet = wallets[0]

    # Step 2: choose an amount based on this wallet - one more than its balance
    amount_too_big = wallet["balance_minor"] + 1

    # Step 3: try to create a quote from this wallet with the too-big amount
    quote_response = rpc(api_sender, "create_transfer_quote", {
        "p_recipient_id": receiver["user_id"],
        "p_sending_currency": wallet["currency"],
        "p_amount_minor": amount_too_big,
        "p_input_side": "send",
    })
    print(f"\nWallet {wallet['currency']} balance: {wallet['balance_minor']} trying to send: {amount_too_big}")
    print("Quote response:", quote_response.status, quote_response.text())

    # Step 4: the server must refuse because of insufficient funds
    assert quote_response.status == 400
    assert quote_response.json()["message"].startswith("INSUFFICIENT_FUNDS")


# Check that a second transfer with the same quote is refused with QUOTE_USED and moves no money
@pytest.mark.negative
@pytest.mark.api
def test_execute_same_quote_twice(api_sender, api_receiver, receiver):
    # Step 1: create a quote
    wallet = get_funded_wallet(api_sender, config.AMOUNT_TO_SEND)
    quote_response = create_quote(api_sender, receiver["user_id"], wallet["currency"], config.AMOUNT_TO_SEND)
    
    assert quote_response.status == 200, quote_response.text()
    quote_id = quote_response.json()["quote_id"]

    # Step 2: the first execute must succeed
    first_response = execute_transfer(api_sender, quote_id)
    assert first_response.status == 200, first_response.text()
    assert first_response.json()["status"] == "completed"

    # Step 3: save the balances after the first transfer
    sender_balance = get_balance(api_sender, wallet["currency"])
    receiver_balance = get_balance(api_receiver, receiver["preferred_currency"])

    # Step 4: execute again - same quote id, new idempotency key
    second_response = execute_transfer(api_sender, quote_id)
    print("\nSecond execute response:", second_response.status, second_response.text())

    # Step 5: no money moved in the second attempt
    assert get_balance(api_sender, wallet["currency"]) == sender_balance
    assert get_balance(api_receiver, receiver["preferred_currency"]) == receiver_balance

    # Step 6: the server must refuse the second execute
    assert second_response.status == 400, second_response.text()
    assert second_response.json()["message"].startswith("QUOTE_USED")
