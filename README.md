# Trading Bot CLI (Binance Futures)

A lightweight, production-style CLI trading bot built in Python for Binance Futures Testnet. It supports market, limit, and stop orders with validation, retry logic, logging, and optional UI dashboard.

---

# Features

- Place MARKET / LIMIT / STOP orders
- Dry-run mode (safe simulation)
- Input validation layer (safe execution)
- Exchange rule validation (lot size, tick size)
- Retry mechanism with exponential backoff
- Structured logging (JSON + console)
- Rich CLI UI (tables + prompts)
- Optional dashboard UI
- Explain mode for trade clarity

---

# Setup Instructions

## 1. Clone the repository

```bash
git clone <repo-url>
cd trading-bot
```

## 2. Create virtual environment

```bash
python -m venv venv
source venv/bin/activate   # macOS/Linux
venv\Scripts\activate      # Windows
```

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## 4. Create `.env` file

Create a `.env` file in the root directory:

```env
BINANCE_API_KEY=your_api_key
BINANCE_API_SECRET=your_api_secret
BASE_URL=https://testnet.binancefuture.com
```

---

## 5. Run the CLI

```bash
python cli.py --help
```

---

# How to Run Examples

## MARKET ORDER (BUY)

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.01 --ui
```

---

## MARKET ORDER (SELL)

```bash
python cli.py --symbol BTCUSDT --side SELL --order-type MARKET --quantity 0.01 --ui
```

---

## LIMIT ORDER (BUY)

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type LIMIT --quantity 0.01 --price 76000 --ui
```

---

## LIMIT ORDER (SELL)

```bash
python cli.py --symbol BTCUSDT --side SELL --order-type LIMIT --quantity 0.01 --price 78000 --ui
```

---

## DRY RUN (SAFE TEST)

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.01 --dry-run --ui
```

---

## EXPLAIN MODE

```bash
python cli.py --symbol BTCUSDT --side BUY --order-type MARKET --quantity 0.01 --explain --ui
```

---

## INVALID INPUT TEST

```bash
python cli.py --symbol BTCUSDT --side HOLD --order-type MARKET --quantity 0.01
```

---

# Expected CLI Flow

Every live order follows this flow:

1. Order Summary Table
2. Confirmation Prompt
3. API Execution
4. Latency Output
5. Result Table
6. Optional Dashboard UI

---

# Logging

Logs are automatically stored in:

```
/logs/trading_bot_YYYYMMDD.log
/logs/errors_YYYYMMDD.log
```

### Logs include:

- API latency
- Order execution results
- Validation errors
- Retry attempts
- Dry-run actions

---

# Assumptions

- Binance Futures Testnet is used (not live trading)
- API keys are valid and have futures permissions
- Internet connection is stable
- Minimum order notional value is $5
- Exchange rules (tick size, lot size) are enforced
- Users confirm trades before execution (unless dry-run)

---

# Testing Checklist (IMPORTANT)

## ✔ Basic CLI

```bash
python cli.py --help
```

## ✔ Market Orders

- BUY works
- SELL works

## ✔ Limit Orders

- Valid limit executes
- Invalid price rejected

## ✔ Safety Checks

- Invalid side blocked
- Invalid quantity blocked
- Missing price rejected

## ✔ Dry Run

- No API call
- Only preview shown

## ✔ Explain Mode

- Trade logic displayed before execution

## ✔ Logging

- All actions logged properly

---

# System Quality Summary

✔ Safe execution system
✔ Production-style CLI architecture
✔ Strong validation layer
✔ Exchange rule compliance
✔ Retry + error handling
✔ Clean UX with Rich UI
✔ Optional dashboard mode

---

# Final Note

This project is designed as a **production-grade trading CLI simulation system** with safety-first architecture and exchange-compliant validation logic.
