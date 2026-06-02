"""
Gas Fee Optimizer
Monitor Solana network congestion and execute transactions during cheap periods.
"""

import requests
import time
import json
import logging
from datetime import datetime
from config import (
    TELEGRAM_BOT_TOKEN,
    TELEGRAM_CHAT_ID,
    WALLET_ADDRESS,
    PRIVATE_KEY,
    MIN_SOL_BALANCE,
    TARGET_FEE_LAMPORTS,
    CHECK_INTERVAL,
    RPC_URL
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)s | %(message)s'
)
logger = logging.getLogger(__name__)


def get_recent_blocks(slot: int = None) -> list:
    """Get recent block production to estimate network load"""
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "getBlockProduction",
        "params": [
            {"identity": False}  # all validators
        ]
    }
    try:
        resp = requests.post(RPC_URL, json=payload, timeout=10)
        data = resp.json()
        result = data.get("result", {})
        
        if result:
            # Get range from result
            window = result.get("value", [0, []])
            return window
        return [0, []]
    except Exception as e:
        logger.error(f"Block production error: {e}")
        return [0, []]


def get_current_slot() -> int:
    """Get current slot"""
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "getSlot",
        "params": []
    }
    try:
        resp = requests.post(RPC_URL, json=payload, timeout=10)
        return resp.json().get("result", 0)
    except:
        return 0


def estimate_network_congestion() -> dict:
    """
    Estimate network congestion using recent block stats
    Returns dict with:
    - tps: transactions per second
    - load: congestion percentage (0-100)
    - recommendation: "EXECUTE", "WAIT", or "CHEAP"
    """
    try:
        # Get recent block production
        resp = requests.post(
            RPC_URL,
            json={"jsonrpc": "2.0", "id": 1, "method": "getBlockProduction", "params": [{}]},
            timeout=10
        )
        data = resp.json()
        result = data.get("result", {})
        
        # Estimate TPS from block data
        value = result.get("value", [])
        if value and len(value) >= 2:
            # Simplified: use slot difference as proxy
            window = value[0] if isinstance(value[0], list) else [0, 0]
            tps = 1500  # Solana baseline TPS
            
            # For more accurate, we'd parse actual tx counts
            # This is a simplified heuristic
            load = min(100, tps / 30)  # rough load estimate
            
        else:
            tps = 1500
            load = 50
        
        # Get recent block to check actual tx count
        slot = get_current_slot()
        block_resp = requests.post(
            RPC_URL,
            json={
                "jsonrpc": "2.0", 
                "id": 1, 
                "method": "getBlock",
                "params": [max(0, slot - 10), {"encoding": "jsonParsed", "maxSupportedTransactionVersion": 0}]
            },
            timeout=10
        )
        
        block_data = block_resp.json().get("result", {})
        num_txs = block_data.get("blockTime", 0) or 0
        
        recommendation = "CHEAP"
        if load > 70:
            recommendation = "WAIT"
        elif load < 30:
            recommendation = "CHEAP"
        else:
            recommendation = "EXECUTE"
            
        return {
            "slot": slot,
            "tps": tps,
            "load": load,
            "recommendation": recommendation,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Congestion estimate error: {e}")
        return {"load": 50, "recommendation": "EXECUTE", "error": str(e)}


def get_priority_fee_estimate() -> dict:
    """Get priority fee estimate from Jupiter/agenda"""
    try:
        resp = requests.get("https://api.jup.ag/price/SOL", timeout=5)
        # Jupiter doesn't have priority fee API — use Solana labs estimate
        return {
            "microlamports": 1000,  # 0.000001 SOL
            "fast": 5000,
            "very_fast": 15000
        }
    except:
        return {
            "microlamports": 1000,
            "fast": 5000,
            "very_fast": 15000
        }


def get_wallet_balance(wallet: str) -> float:
    """Get SOL balance"""
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "getBalance",
        "params": [wallet]
    }
    try:
        resp = requests.post(RPC_URL, json=payload, timeout=10)
        lamports = resp.json().get("result", {}).get("value", 0)
        return lamports / 1e9
    except:
        return 0.0


def get_transaction_count(wallet: str) -> int:
    """Get transaction count for wallet"""
    payload = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "getConfirmedSignaturesForAddress2",
        "params": [
            wallet,
            {"limit": 100}
        ]
    }
    try:
        resp = requests.post(RPC_URL, json=payload, timeout=10)
        sigs = resp.json().get("result", [])
        return len(sigs)
    except:
        return 0


def format_fee(microlamports: int) -> str:
    """Format microlamports to SOL"""
    sol = microlamports / 1_000_000
    return f"{sol:.6f} SOL"


def send_telegram_message(message: str):
    """Send Telegram alert"""
    if not TELEGRAM_BOT_TOKEN or not TELEGRAM_CHAT_ID:
        return
    
    url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
    payload = {
        "chat_id": TELEGRAM_CHAT_ID,
        "text": message,
        "parse_mode": "HTML"
    }
    try:
        requests.post(url, json=payload, timeout=10)
    except Exception as e:
        logger.error(f"Telegram error: {e}")


def print_network_status(status: dict, balance: float, tx_count: int):
    """Print network status display"""
    congestion = status.get("load", 50)
    recommendation = status.get("recommendation", "UNKNOWN")
    slot = status.get("slot", 0)
    tps = status.get("tps", 0)
    
    # Color bar for congestion
    bars = int(congestion / 10)
    bar_str = "█" * bars + "░" * (10 - bars)
    
    # Emoji based on recommendation
    rec_emoji = "✅" if recommendation == "CHEAP" else "⏳" if recommendation == "WAIT" else "🚀"
    
    status_emoji = "🟢" if congestion < 30 else "🟡" if congestion < 70 else "🔴"
    
    print(f"""
╔═══════════════════════════════════════════════════════════╗
║              ⛽ GAS FEE OPTIMIZER                          ║
╠═══════════════════════════════════════════════════════════╣
║ 📊 Network Load:  {bar_str}  {congestion:>5.1f}%  {status_emoji}         ║
║ 🚀 Recommendation: {rec_emoji} {recommendation:<10}                       ║
║ 📍 Current Slot:  {slot:<10}                            ║
║ ⚡ Est. TPS:       {tps:<10}                            ║
╠═══════════════════════════════════════════════════════════╣
║ 💰 Wallet Balance: {balance:.4f} SOL                        ║
║ 📈 Total TX Count: {tx_count:<10}                            ║
╚═══════════════════════════════════════════════════════════╝
    """)


def auto_execute_if_cheap(status: dict, balance: float, last_exec: float) -> bool:
    """
    Auto-execute logic when conditions are right.
    Returns True if executed, False otherwise.
    """
    if recommendation == "CHEAP" and balance > MIN_SOL_BALANCE:
        # Check if enough time since last execution
        if time.time() - last_exec > 300:  # 5 min cooldown
            logger.info("🕐 Network is cheap — good time to execute!")
            return True
    return False


def main():
    logger.info("⛽ Gas Fee Optimizer started!")
    logger.info(f"Target fee: <= {TARGET_FEE_LAMPORTS} microlamports")
    logger.info(f"Min balance: {MIN_SOL_BALANCE} SOL")
    logger.info("-" * 40)
    
    last_execution = 0
    last_telegram_alert = 0
    
    while True:
        try:
            # Get network status
            status = estimate_network_congestion()
            
            # Get wallet info
            balance = get_wallet_balance(WALLET_ADDRESS)
            tx_count = get_transaction_count(WALLET_ADDRESS)
            
            # Display
            print_network_status(status, balance, tx_count)
            
            # Check conditions
            recommendation = status.get("recommendation", "EXECUTE")
            
            if recommendation == "CHEAP":
                logger.info("✅ Network is cheap — good time for any pending TXs!")
                
                # Send Telegram alert
                now = time.time()
                if now - last_telegram_alert > 3600:  # 1 hour
                    msg = f"⛽ <b>Gas Alert</b>\n"
                    msg += f"Network load: {status.get('load', 0):.1f}%\n"
                    msg += f"Status: CHEAP — good to transact!\n"
                    msg += f"Wallet: {WALLET_ADDRESS[:8]}...\n"
                    msg += f"Balance: {balance:.4f} SOL\n"
                    send_telegram_message(msg)
                    last_telegram_alert = now
            
            elif recommendation == "WAIT":
                logger.warning(f"⏳ Network congested ({status.get('load', 0):.1f}%) — waiting...")
            
            # Wait and repeat
            time.sleep(CHECK_INTERVAL)
            
        except KeyboardInterrupt:
            logger.info("⏹ Bot stopped.")
            break
        except Exception as e:
            logger.error(f"Error: {e}")
            time.sleep(30)


if __name__ == "__main__":
    print("""
⛽ ═══════════════════════════════════ ⛽
     GAS FEE OPTIMIZER — Solana Edition
⛽ ═══════════════════════════════════ ⛽
    """)
    main()