# Trading Bot — Binance Futures Testnet

A clean, modular Python CLI application for placing orders on the **Binance USDT-M Futures Testnet** via raw REST calls — no SDKs, no bloat.

Supports both a **flag-based CLI** and a guided **interactive mode**.

-----

## Project Structure

```
trading_bot/
├── bot/
│ ├── __init__.py
│ ├── client.py # Binance REST client (HMAC signing, HTTP)
│ ├── orders.py # Order placement logic & response formatting
│ ├── validators.py # Input validation (symbol, side, qty, price)
│ ├── logging_config.py # Structured file + console logging
│ └── cli.py # Entry point (argparse + interactive mode)
├── logs/
│ └── trading_bot_YYYYMMDD.log
├── README.md
└── requirements.txt
```

-----

## Setup

### 1. Clone and navigate

```bash
git clone <your-repo-url>
cd trading_bot
```

### 2. Create a virtual environment

```bash
python -m venv .venv

# Linux / macOS
source .venv/bin/activate

# Windows (PowerShell)
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get Binance Futures Testnet credentials

1. Go to <https://testnet.binancefuture.com>
1. Sign in with GitHub
1. Generate an API Key
1. Copy your **API Key** and **Secret Key**

### 5. Set environment variables

```bash
# Linux / macOS
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"

# Windows (PowerShell)
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_api_secret_here"
```

-----

## Usage

All commands are run from the project root.

-----

### Interactive Mode

Run with no arguments to enter guided mode:

```bash
python -m bot.cli
```

You’ll be prompted step by step:

```
🚀 Trading Bot — Interactive Mode

Enter symbol [BTCUSDT]:
Side (BUY/SELL) [BUY]:
Order type (MARKET/LIMIT) [MARKET]:
Quantity [0.001]:
```

**Features:**

- Input validation with retry loops
- Default values shown in brackets (press Enter to accept)
- Order summary displayed before execution
- Confirmation prompt before placing the order

-----

### Market Order

```bash
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

-----

### Limit Order

```bash
python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 98000
```

-----

### Override Credentials at Runtime

```bash
python -m bot.cli \
--api-key YOUR_KEY \
--api-secret YOUR_SECRET \
--symbol BTCUSDT \
--side BUY \
--type MARKET \
--quantity 0.001
```

-----

## Example Output

```
════════════════════════════════════════════════
ORDER REQUEST SUMMARY
════════════════════════════════════════════════
Symbol : BTCUSDT
Side : BUY
Type : MARKET
Quantity : 0.001
════════════════════════════════════════════════

────────────────────────────────────────────────
ORDER RESPONSE
────────────────────────────────────────────────
Order ID : 3851920741
Symbol : BTCUSDT
Side : BUY
Type : MARKET
Status : FILLED
Orig Qty : 0.001
Executed Qty : 0.001
Avg Price : 96234.50
────────────────────────────────────────────────

[SUCCESS] Order placed successfully!
```

-----

## Logging

Logs are written automatically to:

```
logs/trading_bot_YYYYMMDD.log
```

|Level|Destination|Content |
|-----|-----------|-----------------------------|
|DEBUG|File only |Full request/response details|
|INFO |Console |Order lifecycle events |
|ERROR|Both |Errors with full context |

-----

## Dependencies

|Package |Purpose |
|----------|--------------------------------|
|`requests`|HTTP client for Binance REST API|

No Binance SDK. No unnecessary abstractions. Just raw REST + HMAC-SHA256.

-----

## Notes & Assumptions

- Only **USDT-M Futures Testnet** is supported
- Supported order types: `MARKET`, `LIMIT`
- Quantity precision must comply with Binance symbol rules
- Credentials are read from environment variables by default; CLI flags override them

-----

## Key Features

- Modular architecture — each concern in its own module
- Custom REST client with HMAC-SHA256 request signing
- Robust input validation with clear error messages
- Interactive CLI with sensible defaults
- Structured logging (file + console, different levels)
- Zero external SDK dependency