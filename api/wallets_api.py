# Return the wallet balance of a currency in minor units (100 = 1.00)
def get_balance(api_context, currency: str) -> int:
    wallets = api_context.get(
        f"/rest/v1/wallets?select=balance_minor&currency=eq.{currency}"
    ).json()
    return wallets[0]["balance_minor"]
