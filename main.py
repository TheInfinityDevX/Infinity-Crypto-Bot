import time
import requests
from plyer import notification
from rich.console import Console
from rich.table import Table
from rich.live import Live
from rich import box
from datetime import datetime

# --- 🎛 USER CONTROL CENTER (SETTINGS) ---
# Client yahan se decide karega ke usay kya chahiye
SHOW_TOP_COINS = 50          # Kitne coins track karne hain (Top 50)
REFRESH_RATE = 20            # Kitne seconds baad update ho

ENABLE_PUMP_NOTIFICATIONS = True       # Pump (Price Up) Alerts
ENABLE_DUMP_NOTIFICATIONS = True       # Dump (Price Down) Alerts
ENABLE_LIQUIDATION_WARNINGS = True     # High Volatility/Liquidation Alerts

# Alert Sensitivity (Jitna kam number, utne zyada notifications)
PUMP_THRESHOLD = 2.0         # 2% UP par alert
DUMP_THRESHOLD = -2.0        # 2% DOWN par alert
LIQUIDATION_RISK_THRESHOLD = 4.0 # 4% Sudden Move = High Liquidation Risk

# -------------------------------------------

console = Console()

def get_crypto_data():
    """Top 50 Coins ka data fetch karta hai CoinGecko se"""
    url = "https://api.coingecko.com/api/v3/coins/markets"
    params = {
        "vs_currency": "usd",
        "order": "market_cap_desc",
        "per_page": SHOW_TOP_COINS,
        "page": 1,
        "sparkline": "false",
        "price_change_percentage": "24h"
    }
    try:
        response = requests.get(url, params=params)
        return response.json()
    except:
        return None

def generate_table(data):
    """Pro-Level Dashboard Table banata hai"""
    table = Table(title=f"🚀 INFINITY MARKET WATCH - TOP {SHOW_TOP_COINS}", box=box.ROUNDED, style="cyan")

    table.add_column("Rank", justify="center", style="dim")
    table.add_column("Coin", style="bold white")
    table.add_column("Price (USD)", justify="right", style="green")
    table.add_column("24h Change", justify="right")
    table.add_column("Status", justify="center")

    for coin in data:
        name = coin['symbol'].upper()
        price = coin['current_price']
        change = coin['price_change_percentage_24h']
        
        # Styling Logic
        if change is None: change = 0
        
        color = "green" if change > 0 else "red"
        arrow = "▲" if change > 0 else "▼"
        status = "Bullish 🐂" if change > 0 else "Bearish 🐻"
        
        # Agar bohot bada crash hai (Liquidation Zone)
        if change <= -5:
            status = "[bold red]LIQUIDATION RISK 🩸[/]"
        elif change >= 5:
            status = "[bold green]MOONING 🚀[/]"

        table.add_row(
            str(coin['market_cap_rank']),
            name,
            f"${price:,.2f}",
            f"[{color}]{arrow} {change:.2f}%[/]",
            status
        )
    return table

def check_alerts(coin_data, last_prices):
    """Notification System Logic"""
    coin_name = coin_data['symbol'].upper()
    current_price = coin_data['current_price']
    
    if coin_name in last_prices:
        old_price = last_prices[coin_name]
        # Calculate instant percentage change since last check
        percent_diff = ((current_price - old_price) / old_price) * 100
        
        # 1. LIQUIDATION ALERT (High Priority)
        if ENABLE_LIQUIDATION_WARNINGS and abs(percent_diff) >= LIQUIDATION_RISK_THRESHOLD:
            msg_type = "LONG LIQUIDATIONS 🩸" if percent_diff < 0 else "SHORT SQUEEZE 🚀"
            notification.notify(
                title=f"⚠ MAJOR MARKET EVENT: {coin_name}",
                message=f"{msg_type}\nPrice moved {percent_diff:.2f}% instantly!\nCurrent: ${current_price}",
                app_name="Infinity Terminal",
                timeout=8
            )
            return # Agar bada alert bhej diya to chota alert skip karo

        # 2. PUMP ALERT
        if ENABLE_PUMP_NOTIFICATIONS and percent_diff >= PUMP_THRESHOLD:
            notification.notify(
                title=f"🚀 PUMP ALERT: {coin_name}",
                message=f"Price surging up! +{percent_diff:.2f}%\nCurrent: ${current_price}",
                app_name="Infinity Terminal",
                timeout=5
            )

        # 3. DUMP ALERT
        if ENABLE_DUMP_NOTIFICATIONS and percent_diff <= DUMP_THRESHOLD:
            notification.notify(
                title=f"📉 DUMP ALERT: {coin_name}",
                message=f"Price dropping fast! {percent_diff:.2f}%\nCurrent: ${current_price}",
                app_name="Infinity Terminal",
                timeout=5
            )

    last_prices[coin_name] = current_price

def main():
    last_prices = {}
    
    # Live Display Start
    with Live(console=console, refresh_per_second=1) as live:
        while True:
            data = get_crypto_data()
            
            if data:
                # Table Update
                table = generate_table(data)
                live.update(table)
                
                # Check for Alerts
                for coin in data:
                    check_alerts(coin, last_prices)
                
                # Footer Log
                console.print(f"[dim]Last Updated: {datetime.now().strftime('%H:%M:%S')} | Tracking {len(data)} Coins...[/]", end="\r")
            
            time.sleep(REFRESH_RATE)

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nBot Stopped by User.")