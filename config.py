"""
Configuration for Gas Fee Optimizer
"""

# ─── Telegram ────────────────────────────────────
TELEGRAM_BOT_TOKEN = "YOUR_TELEGRAM_BOT_TOKEN"
TELEGRAM_CHAT_ID = "YOUR_CHAT_ID"

# ─── Wallet ─────────────────────────────────────
# Your wallet address
WALLET_ADDRESS = "YOUR_WALLET_ADDRESS"

# Your private key (for sending transactions) — keep this SECURE!
# Add to environment variable or use a safer key management solution
PRIVATE_KEY = "YOUR_PRIVATE_KEY_IN_BASE58"

# ─── Thresholds ─────────────────────────────────
# Minimum SOL balance before executing transactions
MIN_SOL_BALANCE = 0.5  # SOL

# Target fee in microlamports
# Solana default: ~1000-5000 microlamports
# Congested: 50000+
# Target fee means "only execute if fee <= this"
TARGET_FEE_LAMPORTS = 5000

# ─── Settings ───────────────────────────────────
CHECK_INTERVAL = 30  # seconds between checks

# ─── Solana RPC ─────────────────────────────────
# Use premium RPC for production (Helius, Alchemy, QuickNode)
RPC_URL = "https://api.mainnet-beta.solana.com"

# ─── Alert Settings ─────────────────────────────
# Send Telegram alert when network is cheap (every N seconds)
CHEAP_ALERT_INTERVAL = 3600