# ⛽ Gas Fee Optimizer — Solana Edition

Monitor Solana network congestion and get notified when fees are cheap. Perfect for scheduling transactions during low-traffic periods to save on fees.

![Gas](https://img.shields.io/badge/Gas-Optimizer-green) ![Python](https://img.shields.io/badge/Python-3.9+-blue) ![Solana](https://img.shields.io/badge/Solana-DeFi-purple)

## Features

- 📊 **Real-time congestion** — Block production monitoring
- ⏰ **Cheap alert** — Notify when network fees are low
- 💰 **Balance tracking** — Monitor wallet SOL balance
- 📈 **TX history** — Count total transactions sent
- 🕐 **Smart timing** — Execute important TXs during cheap periods
- 📱 **Telegram alerts** — Instant notifications

## Quick Start

### 1. Install

```bash
pip install -r requirements.txt
```

### 2. Configure `config.py`

```python
# Telegram
TELEGRAM_BOT_TOKEN = "6123456789:AAFxxxxxxxxxxxx"
TELEGRAM_CHAT_ID = "123456789"

# Your wallet
WALLET_ADDRESS = "YourWalletAddressHere"

# Thresholds
MIN_SOL_BALANCE = 0.5  # Don't execute if balance < 0.5 SOL
TARGET_FEE_LAMPORTS = 5000  # Only execute if fees < 5000 microlamports
```

### 3. Run

```bash
python main.py
```

## Understanding the Display

```
╔═══════════════════════════════════════════════════════════╗
║              ⛽ GAS FEE OPTIMIZER                          ║
╠═══════════════════════════════════════════════════════════╣
║ 📊 Network Load:  ██████░░░░  62.5%  🟡                    ║
║ 🚀 Recommendation: ⏳ WAIT                                 ║
║ 📍 Current Slot:  185421560                                ║
║ ⚡ Est. TPS:       1500                                    ║
╠═══════════════════════════════════════════════════════════╣
║ 💰 Wallet Balance: 5.2340 SOL                               ║
║ 📈 Total TX Count: 142                                     ║
╚═══════════════════════════════════════════════════════════╝
```

## Recommendations

| Status | Meaning | Action |
|--------|---------|--------|
| 🟢 **CHEAP** | Network load < 30% | ✅ Good to transact |
| 🟡 **EXECUTE** | Network load 30-70% | 🚀 Normal conditions |
| 🔴 **WAIT** | Network load > 70% | ⏳ Wait for cheaper |

## When to Execute

- **CHEAP status**: Best time for batch transactions
- **WAIT status**: Avoid non-urgent transactions
- Monitor when fees spike and plan accordingly

## Gas Units Explained

| Microlamports | SOL | Status |
|--------------|-----|--------|
| 1,000 | 0.000001 | Very cheap |
| 5,000 | 0.000005 | Normal |
| 10,000 | 0.00001 | Moderate |
| 50,000+ | 0.00005 | Congested |

## Advanced: Auto-Execute

Modify `auto_execute_if_cheap()` function to automatically send transactions during cheap periods.

## Security Note

Never commit `PRIVATE_KEY` to Git. Use environment variables:
```python
import os
PRIVATE_KEY = os.getenv("WALLET_PRIVATE_KEY")
```

## License

MIT — Use freely.