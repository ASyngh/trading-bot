#!/usr/bin/env python3
"""
Trading Bot CLI — Binance Futures Testnet
-----------------------------------------

Usage examples:

  # Market BUY
  python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit SELL
  python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000

Run without arguments to enter interactive mode.
"""

import argparse
import os
import sys

from bot.client import BinanceClient
from bot.logging_config import setup_logger
from bot.orders import format_order_response, place_limit_order, place_market_order
from bot.validators import (
    validate_order_type,
    validate_price,
    validate_quantity,
    validate_side,
    validate_symbol,
)

logger = setup_logger("cli")


# ────────────────────────────────────────────────────────────────
# Argument parser
# ────────────────────────────────────────────────────────────────
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="trading_bot",
        description="Binance Futures Testnet — simplified trading bot",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )

    creds = parser.add_argument_group("API credentials (override env vars)")
    creds.add_argument("--api-key", metavar="KEY")
    creds.add_argument("--api-secret", metavar="SECRET")

    order = parser.add_argument_group("Order parameters")
    order.add_argument("--symbol", required=True, help="e.g. BTCUSDT")
    order.add_argument("--side", required=True, choices=["BUY", "SELL"])
    order.add_argument("--type", dest="order_type", required=True, choices=["MARKET", "LIMIT"])
    order.add_argument("--quantity", required=True)
    order.add_argument("--price", default=None, help="Required for LIMIT orders")
    order.add_argument(
        "--tif",
        default="GTC",
        choices=["GTC", "IOC", "FOK"],
        help="Time-in-force for LIMIT (default: GTC)",
    )

    return parser


# ────────────────────────────────────────────────────────────────
# Interactive Mode
# ────────────────────────────────────────────────────────────────
def interactive_mode():
    print("\n Trading Bot — Interactive Mode\n")

    # Symbol
    while True:
        symbol = input("Enter symbol [BTCUSDT]: ").strip() or "BTCUSDT"
        try:
            symbol = validate_symbol(symbol)
            break
        except ValueError as e:
            print(f" {e}")

    # Side
    while True:
        side = input("Side (BUY/SELL) [BUY]: ").strip().upper() or "BUY"
        try:
            side = validate_side(side)
            break
        except ValueError as e:
            print(f" {e}")

    # Order Type
    while True:
        order_type = input("Order type (MARKET/LIMIT) [MARKET]: ").strip().upper() or "MARKET"
        try:
            order_type = validate_order_type(order_type)
            break
        except ValueError as e:
            print(f" {e}")

    # Quantity
    while True:
        quantity = input("Quantity [0.001]: ").strip() or "0.001"
        try:
            quantity = validate_quantity(quantity)
            break
        except ValueError as e:
            print(f" {e}")

    price = None

    if order_type == "LIMIT":
        while True:
            price = input("Limit price: ").strip()
            try:
                price = validate_price(price, order_type)
                break
            except ValueError as e:
                print(f" {e}")

    # Summary
    print("\n" + "═" * 48)
    print("  ORDER SUMMARY")
    print("═" * 48)
    print(f"  Symbol   : {symbol}")
    print(f"  Side     : {side}")
    print(f"  Type     : {order_type}")
    print(f"  Quantity : {quantity}")
    if price:
        print(f"  Price    : {price}")
    print("═" * 48)

    confirm = input("\nConfirm order? (y/n): ").lower()
    if confirm != "y":
        print(" Order cancelled.\n")
        return

    api_key = os.getenv("BINANCE_API_KEY", "")
    api_secret = os.getenv("BINANCE_API_SECRET", "")

    if not api_key or not api_secret:
        print(" API keys not set.")
        return

    try:
        client = BinanceClient(api_key, api_secret)

        if order_type == "MARKET":
            response = place_market_order(client, symbol, side, quantity)
        else:
            response = place_limit_order(client, symbol, side, quantity, price)

        print(format_order_response(response))
        print("\n Order placed successfully!\n")

    except Exception as exc:
        print(f"\n[FAILED] {exc}\n")


# ────────────────────────────────────────────────────────────────
# Main
# ────────────────────────────────────────────────────────────────
def main():
    #  If no args → interactive mode
    if len(sys.argv) == 1:
        interactive_mode()
        return

    parser = build_parser()
    args = parser.parse_args()

    api_key = args.api_key or os.getenv("BINANCE_API_KEY", "")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET", "")

    if not api_key or not api_secret:
        parser.error("Set BINANCE_API_KEY / BINANCE_API_SECRET or pass --api-key / --api-secret.")

    try:
        symbol = validate_symbol(args.symbol)
        side = validate_side(args.side)
        order_type = validate_order_type(args.order_type)
        quantity = validate_quantity(args.quantity)
        price = validate_price(args.price, order_type)

    except ValueError as exc:
        logger.error(f"Validation error: {exc}")
        print(f"\n[ERROR] {exc}\n")
        sys.exit(1)

    print("\n" + "═" * 48)
    print("  ORDER REQUEST SUMMARY")
    print("═" * 48)
    print(f"  Symbol   : {symbol}")
    print(f"  Side     : {side}")
    print(f"  Type     : {order_type}")
    print(f"  Quantity : {quantity}")
    if price is not None:
        print(f"  Price    : {price}")
    print("═" * 48 + "\n")

    logger.info(
        f"Order request | symbol={symbol} side={side} type={order_type} qty={quantity} price={price}"
    )

    try:
        client = BinanceClient(api_key, api_secret)

        if order_type == "MARKET":
            response = place_market_order(client, symbol, side, quantity)
        else:
            response = place_limit_order(client, symbol, side, quantity, price, args.tif)

    except (RuntimeError, ConnectionError, TimeoutError) as exc:
        logger.error(f"Order failed: {exc}")
        print(f"\n[FAILED] {exc}\n")
        sys.exit(1)

    print(format_order_response(response))
    print("\n[SUCCESS] Order placed successfully!\n")
    logger.info("Order placed successfully.")


if __name__ == "__main__":
    main()