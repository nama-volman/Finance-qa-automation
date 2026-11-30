# Finance QA Automation

[![Playwright Tests](https://github.com/nama-volman/Finance-qa-automation/actions/workflows/tests.yml/badge.svg)](https://github.com/nama-volman/Finance-qa-automation/actions/workflows/tests.yml)
![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?logo=python&logoColor=white)
![Playwright](https://img.shields.io/badge/Playwright-1.64.1-2EAD33)
![Pytest](https://img.shields.io/badge/Pytest-9.2.0-0A9EDC?logo=pytest&logoColor=white)

End-to-end UI and API test automation for [DummyPay](https://dummypay.vercel.app/), a simulated
multi-currency payments application. Built with **Python, Playwright and Pytest**, using the
**Page Object Model (POM)**, as the final project of a QA course.

## Table of Contents

- [Overview](#overview)
- [System Under Test](#system-under-test)
- [Tech Stack](#tech-stack)
- [Architecture](#architecture)
- [Project Structure](#project-structure)
- [Test Approach](#test-approach)
- [Test Coverage](#test-coverage)
- [Getting Started](#getting-started)
- [Running the Tests](#running-the-tests)
- [Reports and Failure Artifacts](#reports-and-failure-artifacts)
- [Continuous Integration](#continuous-integration)
- [Known Bugs](#known-bugs)
- [Test Documentation](#test-documentation)
- [Conventions](#conventions)
- [Limitations and Out of Scope](#limitations-and-out-of-scope)
- [Authors](#authors)

## Overview

The goal of the project is to plan, automate and document the testing of a financial web
application, with a focus on what matters most in such a system: **correct balances, correct
currency conversion, and reliable money transfers**.

- **92 automated test runs**: 66 positive and 26 negative, in 13 test modules
- **UI and API testing**, including a transfer that is verified on both layers
- **Page Object Model**, with a separate API layer and reusable fixtures
- **Data-integrity checks** that recalculate totals and conversions independently of the site
- **Known bugs tracked in code** with strict `xfail`
- **CI** with GitHub Actions, and a one-page HTML report
- **Full test documentation**: a test plan (STP) and test cases with bug reports (STD)

## System Under Test

| | |
|---|---|
| **Application** | DummyPay, a simulated payments application (no real money) |
| **URL** | <https://dummypay.vercel.app/> |
| **Backend** | Supabase: Auth, REST API and RPC functions |
| **Currencies** | ILS, USD, EUR, GBP |
| **Environment** | The live site (there is no separate staging environment) |

Main features: login and password recovery, dashboard, multi-currency wallets and a conversion
calculator, money transfers between users, transaction history, payment cards, bank accounts,
notifications, and profile settings.

## Tech Stack

| Tool | Version | Purpose |
|---|---|---|
| Python | 3.12 (CI), 3.15 (local) | Programming language |
| Pytest | 9.2.0 | Test runner, fixtures, markers and parametrization |
| Playwright | 1.64.1 | Browser automation and API requests |
| pytest-playwright | 0.10.0 | Playwright fixtures for Pytest |
| pytest-html | 4.2.0 | Optional HTML report plugin |
| python-dotenv | 1.1.1 | Loads credentials from `.env` |
| GitHub Actions | - | Continuous integration |

## Architecture

```mermaid
flowchart TD
    T["tests/<br/>test scenarios and assertions"] --> F["conftest.py<br/>fixtures"]
    F --> P["pages/<br/>page objects"]
    F --> A["api/<br/>API layer"]
    T --> A
    T --> U["utilities/<br/>config, test data, calculations"]
    P --> W["DummyPay website"]
    A --> S["Supabase backend"]
    W --> S
```

| Layer | Responsibility |
|---|---|
| `tests/` | Test scenarios and expected results |
| `conftest.py` | Setup: login, page navigation, tokens, API connections |
| `pages/` | Locators, actions and data reading for each page |
| `api/` | Authentication, RPC calls, quotes, transfers and balances |
| `utilities/` | Configuration, test data, navigation paths and money calculations |

All pages inherit from `BaseDummyPayPage` (login, sidebar, account menu), which inherits from
`BasePage`.

## Project Structure

```text
Finance-qa-automation/
├── .github/workflows/
│   └── tests.yml                  # CI workflow
├── api/
│   ├── auth_api.py                # Login tokens and API connections
│   ├── base_api.py                # Generic RPC call
│   ├── transfers_api.py           # Funded wallet, quote and transfer
│   └── wallets_api.py             # Wallet balance
├── docs/
│   ├── DummyPay_STP.xlsx          # Software Test Plan
│   └── DummyPay_STD.xlsx          # Test cases, results and bug reports
├── pages/
│   ├── base_page.py               # Base class of all pages
│   ├── base_dummy_pay.py          # Shared login, sidebar and account menu
│   └── *_page.py                  # One page object per page
├── reports/
│   ├── generate_report.py         # Builds the HTML report
│   ├── results.xml                # JUnit results of the last run
│   └── test-report.html           # Generated HTML report
├── tests/
│   └── test_*.py                  # 13 test modules
├── utilities/
│   ├── config.py                  # Environment variables and test data
│   ├── money.py                   # Amount parsing and conversion
│   └── navbar_options.py          # Sidebar links and paths
├── conftest.py                    # Shared fixtures
├── pytest.ini                     # Pytest options and markers
└── requirements.txt               # Dependencies
```

## Test Approach

### Test types

| Type | What is checked |
|---|---|
| **Smoke** | The page loads and its main elements are displayed |
| **Navigation** | Links, buttons and dialogs lead to the right place |
| **Functional, positive** | Valid input and successful flows |
| **Functional, negative** | Invalid input, blocked actions and business rules |
| **Data integrity** | Totals and conversions match an independent calculation |
| **API** | Authentication, recipient lookup, quotes and transfers |
| **UI and API integration** | A transfer made through the API is reflected in the UI |

### Design principles

- **Explicit waiting.** Tests wait for elements and server responses (`expect`,
  `expect_response`). A fixed wait is used only to verify that a request is *not* sent.
- **Stable locators.** Roles, labels, text and `data-testid` are preferred.
- **Cleanup.** Tests that add a card or a bank account remove it in a `finally` block.
- **State-aware tests.** When the account state decides what can be tested (for example, the
  maximum of 4 wallets), each state has a defined expected result or an explicit skip.
- **No duplicated logic.** Shared steps live in page objects, API functions and fixtures.
- **No secrets in code.** Credentials come from `.env` locally and from GitHub Secrets in CI.

### Transfer flow (API)

`test_send_money_success` verifies a complete transfer:

1. **Authenticate** the sender and the receiver.
2. **Look up** the receiver by email.
3. **Create a quote**, which locks the rate for 60 seconds.
4. **Execute** the transfer with an idempotency key.
5. **Verify** both balances, the receiver's history, the receiver's notification, and the total
   balance on the sender's dashboard.

The negative API tests verify that the server refuses:

| Scenario | Expected result |
|---|---|
| Looking up your own email | Status `self`, without a user id |
| Looking up an unregistered email | Status `not_found`, without a user id |
| Looking up an invalid email | `400`, `INVALID_EMAIL` |
| Quote above the wallet balance | `400`, `INSUFFICIENT_FUNDS` |
| Executing the same quote twice | `400`, `QUOTE_USED`, and both balances stay unchanged |

> The second execution uses a **new idempotency key**, so the server treats it as a new request.
> This verifies that the block is based on the quote itself.

## Test Coverage

Numbers are Pytest runs, including parametrized cases.

| Module | Test file | Runs | Main coverage |
|---|---|:---:|---|
| Login | `test_login_page.py` | 11 | Valid and invalid login, errors, links, redirect |
| Forgot Password | `test_forgot_password_page.py` | 5 | Confirmation message, email validation |
| Sign Out | `test_sign_out.py` | 4 | Sign out, protected pages, signing in again |
| Navigation | `test_navigation.py` | 10 | 8 sidebar links, account menu |
| Dashboard | `test_dashboard_page.py` | 8 | Total balance, wallet count, preferred currency |
| Wallets | `test_wallets_page.py` | 13 | Adding a wallet, conversion in both directions, invalid amounts |
| Send Money (UI) | `test_send_money_page.py` | 2 | Moving between the transfer steps |
| Send Money (API) | `test_send_money_api.py` | 9 | Full transfer, lookup, quote rules, reused quote |
| Transaction History | `test_transaction_history_page.py` | 7 | Date, currency and type filters, Clear, details |
| Payment Cards | `test_payment_cards_page.py` | 7 | Add, delete, validation, duplicates |
| Bank Accounts | `test_bank_accounts_page.py` | 7 | Add, delete, validation, duplicates |
| Notifications | `test_notifications_page.py` | 4 | All / Unread, marking one or all as read |
| Profile & Settings | `test_profile_settings_page.py` | 5 | Display name, preferred currency |
| **Total** | **13 files** | **92** | **66 positive, 26 negative** |

Sign up is tested manually and documented in the STD.

## Getting Started

### Prerequisites

- Python 3.12 or later
- Git
- Two registered DummyPay users: a sender and a receiver
- The sender needs at least one wallet with a balance of 2.00 for a full run, and the account
  needs transactions in its history (including EUR and Received)
- The URL and anon key of the Supabase project

### Installation

1. Clone the repository:

   ```bash
   git clone https://github.com/nama-volman/Finance-qa-automation.git
   cd Finance-qa-automation
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   ```

   ```powershell
   # Windows (PowerShell)
   .venv\Scripts\Activate.ps1
   ```

   ```bash
   # macOS / Linux
   source .venv/bin/activate
   ```

3. Install the dependencies and the browser:

   ```bash
   pip install -r requirements.txt
   python -m playwright install chromium
   ```

### Environment variables

Create a `.env` file in the project root:

```dotenv
EMAIL_YAEL=<sender email>
PASSWORD_YAEL=<sender password>
EMAIL_NAAMA=<receiver email>
PASSWORD_NAAMA=<receiver password>
SUPABASE_URL=<Supabase project URL>
SUPABASE_ANON_KEY=<Supabase anon key>
```

| Variable | Required | Description |
|---|:---:|---|
| `EMAIL_YAEL`, `PASSWORD_YAEL` | Yes | Default login user and transfer sender |
| `EMAIL_NAAMA`, `PASSWORD_NAAMA` | Yes | Second login user and transfer receiver |
| `SUPABASE_URL` | Yes | Backend URL for the API tests |
| `SUPABASE_ANON_KEY` | Yes | Public API key of the Supabase project |
| `DEFAULT_TIMEOUT_MS` | No | Default timeout, `20000` if not set |
| `INVALID_AMOUNT_NOT_A_NUMBER` | No | Non-numeric amount for the negative wallet test |
| `INVALID_AMOUNT_TOO_MANY_DECIMALS` | No | Amount with too many decimals for the negative wallet test |

> **Never commit `.env`.** It contains credentials and is listed in `.gitignore`.

## Running the Tests

> **Important:** the tests run on the live site and change the state of the test accounts. See
> [Limitations](#limitations-and-out-of-scope). Run them one at a time, not in parallel, because
> all the tests share the same users.

```bash
# All tests
pytest

# With a visible browser
pytest --headed

# One file
pytest tests/test_wallets_page.py

# One test
pytest tests/test_send_money_api.py -k test_execute_same_quote_twice

# By marker
pytest -m smoke
pytest -m "negative and api"
pytest -m "not api"

# List the tests without running them
pytest --collect-only -q

# Run the known bugs as regular tests, to see the actual failures
pytest --runxfail
```

### Markers

Every test has two markers: `positive` or `negative`, and one area marker.

| Marker | Runs | Area |
|---|:---:|---|
| `smoke` | 11 | Pages load and main elements are displayed |
| `navigation` | 22 | Links, buttons and dialogs |
| `login` | 15 | Login, forgot password and sign out |
| `dashboard` | 3 | Dashboard data |
| `wallets` | 11 | Conversion calculator and wallet rules |
| `historyFilters` | 5 | Transaction history filters |
| `cards` | 5 | Payment cards |
| `bankAccounts` | 5 | Bank accounts |
| `profile` | 4 | Display name and preferred currency |
| `notifications` | 2 | Read and unread notifications |
| `api` | 9 | Send Money backend |

`--strict-markers` is enabled, so an unregistered marker fails the run.

## Reports and Failure Artifacts

Every run writes JUnit results to `reports/results.xml`. To build the HTML report:

```bash
pytest
python reports/generate_report.py
```

The report is saved to `reports/test-report.html`. Each run **overwrites** `results.xml`, so run the
full suite before generating a report.

When a test fails, Playwright saves a screenshot, a video and a trace in `test-results/`. To open a
trace:

```bash
python -m playwright show-trace test-results/<test-folder>/trace.zip
```

> Traces and videos can contain login details. Do not commit or share them publicly.

### Reading the results

| Result | Meaning |
|---|---|
| `passed` | The system works as expected |
| `failed` | Unexpected behavior, or a fixed bug whose `xfail` marker should be removed (`XPASS(strict)`) |
| `xfailed` | A known bug still exists |
| `skipped` | The test does not apply to the current account state |

## Continuous Integration

The workflow in `.github/workflows/tests.yml` runs on every push and pull request to `main`, and can
be started manually. It:

1. Installs Python 3.12, the dependencies and Chromium on `ubuntu-latest`.
2. Runs the full test suite, with credentials from GitHub Secrets.
3. On failure, uploads `test-results/` as an artifact, kept for 7 days.

Workflow runs are queued (`concurrency`) so that two runs do not change the shared test accounts at
the same time.

## Known Bugs

| ID | Module | Bug | Severity | Automated (`xfail`) |
|---|---|---|---|---|
| BUG-01 | Payment Cards | The exact same card can be added twice | Medium | `test_cannot_add_duplicate_card` |
| BUG-02 | Bank Accounts | The exact same account can be added twice | Medium | `test_cannot_add_duplicate_bank_account` |
| BUG-03 | Transaction History | Clear does not reset the Currency filter | Low | `test_clear_resets_all_filters` |
| BUG-04 | Wallets | A wallet cannot be deleted | Low | Manual test |
| BUG-05  | Transaction History | A future date can be searched, and an unnecessary request is sent to the server | Low | `test_future_from_date_shows_no_results` |

Automated bugs are marked `xfail(strict=True)`: the run stays green while the bug exists, and fails
when the bug is fixed, as a reminder to remove the marker.

## Test Documentation

| Document | Content |
|---|---|
| [STP](docs/DummyPay_STP.xlsx) | Scope, strategy, entry and exit criteria, metrics, environment, schedule and risks |
| [STD](docs/DummyPay_STD.xlsx) | Test cases, steps, expected and actual results, bug reports and evidence |

The documents describe the full run of 26/11/2026: 91 runs, of which 85 passed, 3 xfailed, 3 were
skipped and 0 failed. Tests and bugs added after that date are not included in those results.

## Conventions

To add a new test:

1. Add locators and actions to the page object in `pages/`, or API calls to `api/`.
2. Add a fixture to `conftest.py` if a new page or setup is needed.
3. Put test data in `utilities/config.py`, under the matching section.
4. Write the test in the matching file in `tests/`, with two markers.
5. Add a short comment above the function that explains what it does or checks.
6. Clean up any data that the test creates.
7. Document the test case in the STD.

Work is done in feature branches and merged to `main` through pull requests.

## Limitations and Out of Scope

**Effects on the test accounts**

- A full run makes **two transfers of 1.00** from the sender to the receiver.
- The display name and the preferred currency are changed, and notifications are marked as read.
- A wallet may be added, and it cannot be deleted (BUG-04).

**Other limitations**

- The site is live, so changes in its text or structure may break locators.
- Some history tests use fixed dates in `HISTORY_FILTERS`, which must be updated over time
  (`future_date` is valid until 31/12/2026).
- The suite is run on Chromium only, with a 1280x1080 window.

**Out of scope:** load and performance, security and penetration testing, other browsers and mobile,
accessibility, visual design, and real email delivery.

## Authors

**Yael Sabag** and **Naama Volman**: test planning, automation, manual testing and documentation.
