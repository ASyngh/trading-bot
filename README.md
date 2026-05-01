# Trading Bot — Binance Futures Testnet

A clean, well-structured Python CLI application for placing orders on the **Binance Futures Testnet (USDT-M)** via direct REST calls.

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py
│   ├── client.py          # Binance REST API client (signing, HTTP)
│   ├── orders.py          # Order placement logic & response formatting
│   ├── validators.py      # Input validation (symbol, side, qty, price)
│   ├── logging_config.py  # Structured file + console logging
│   └── cli.py             # CLI entry point (argparse)
├── logs/
│   └── trading_bot_YYYYMMDD.log
├── README.md
└── requirements.txt
```

---

## Setup

### 1. Clone / unzip the project

```bash
cd trading_bot
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv .venv
source .venv/bin/activate        # Linux/macOS
.venv\Scripts\activate           # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Get Binance Futures Testnet credentials

1. Visit [https://testnet.binancefuture.com](https://testnet.binancefuture.com)
2. Sign in with GitHub
3. Click **"Generate HMAC_SHA256 Key"** under API Key Management
4. Copy your **API Key** and **Secret Key**

### 5. Set credentials as environment variables

```bash
# Linux / macOS
export BINANCE_API_KEY="your_api_key_here"
export BINANCE_API_SECRET="your_api_secret_here"

# Windows (PowerShell)
$env:BINANCE_API_KEY="your_api_key_here"
$env:BINANCE_API_SECRET="your_api_secret_here"
```

Alternatively, pass them directly via `--api-key` and `--api-secret` flags (see below).

---

## How to Run

All commands are run from the **project root** (`trading_bot/`).

### Market Order

```bash
# BUY 0.001 BTC at market price
python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

# SELL 0.01 ETH at market price
python -m bot.cli --symbol ETHUSDT --side SELL --type MARKET --quantity 0.01
```

### Limit Order

```bash
# SELL 0.001 BTC with limit price of $98,000
python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 98000

# BUY 0.01 ETH with limit price of $3,200 (IOC time-in-force)
python -m bot.cli --symbol ETHUSDT --side BUY --type LIMIT --quantity 0.01 --price 3200 --tif IOC
```

### Stop-Market Order (Bonus)

```bash
# BUY 0.001 BTC when price reaches $65,000
python -m bot.cli --symbol BTCUSDT --side BUY --type STOP_MARKET --quantity 0.001 --stop-price 65000
```

### Override credentials inline

```bash
python -m bot.cli \
  --api-key YOUR_KEY \
  --api-secret YOUR_SECRET \
  --symbol BTCUSDT \
  --side BUY \
  --type MARKET \
  --quantity 0.001
```

---

## Example Output

```
════════════════════════════════════════════════
  ORDER REQUEST SUMMARY
════════════════════════════════════════════════
  Symbol     : BTCUSDT
  Side       : BUY
  Type       : MARKET
  Quantity   : 0.001
════════════════════════════════════════════════

────────────────────────────────────────────────
  ORDER RESPONSE
────────────────────────────────────────────────
  Order ID     : 3851920741
  Symbol       : BTCUSDT
  Side         : BUY
  Type         : MARKET
  Status       : FILLED
  Orig Qty     : 0.001
  Executed Qty : 0.001
  Avg Price    : 96234.50
  Price        : 0
  Time         : 1746086532000
────────────────────────────────────────────────

[SUCCESS] Order placed successfully!
```

---

## Logging

Logs are written to `logs/trading_bot_YYYYMMDD.log` automatically.

- **DEBUG** level recorded to file (full request/response payloads, validation steps)
- **INFO** level shown in console (order lifecycle events)
- Errors always logged with context before raising

---

## Assumptions

- Only **USDT-M Futures Testnet** is targeted (`https://testnet.binancefuture.com`).
- **STOP_MARKET** is used as the bonus third order type (triggers a market order when price hits the stop level — widely supported and simple to validate).
- `timeInForce` defaults to **GTC** for LIMIT orders; override with `--tif IOC|FOK`.
- Quantity precision is not auto-adjusted — use values appropriate for the symbol (e.g., 0.001 BTC, 0.01 ETH). The API will return an error if the precision is wrong.
- No Groq / LLM API is required — the bot communicates **directly** with Binance via signed HMAC-SHA256 REST calls using only the `requests` library.

---

## Dependencies

| Package    | Purpose                         |
|------------|---------------------------------|
| `requests` | HTTP client for Binance REST API |

No third-party Binance SDK is used — all signing and HTTP logic is implemented from scratch for transparency and control.
