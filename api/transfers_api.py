import uuid

from api.base_api import rpc


# Return the oldest wallet with at least the given amount, fail if there is none
def get_funded_wallet(api_context, amount: int) -> dict:
    wallets = api_context.get(
        "/rest/v1/wallets?select=currency,balance_minor&order=created_at.asc"
    ).json()
    funded = [w for w in wallets if w["balance_minor"] >= amount]
    assert funded, f"Sender has no wallet with at least {amount}: {wallets}"
    return funded[0]


# Ask the server for a transfer quote (no money moves) and return the raw response
def create_quote(api_context, recipient_id: str, currency: str, amount: int):
    return rpc(api_context, "create_transfer_quote", {
        "p_recipient_id": recipient_id,
        "p_sending_currency": currency,
        "p_amount_minor": amount,
        "p_input_side": "send",
    })


# Execute the transfer of a quote with a new idempotency key and return the raw response
def execute_transfer(api_context, quote_id: str):
    # New idempotency key on every call
    return rpc(api_context, "execute_transfer", {
        "p_quote_id": quote_id,
        "p_idempotency_key": str(uuid.uuid4()),
    })