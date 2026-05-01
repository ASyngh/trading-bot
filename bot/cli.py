#!/usr/bin/env python3
"""
Trading Bot CLI — Binance Futures Testnet
-----------------------------------------
Usage examples:

  # Market BUY
  python -m bot.cli --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit SELL
  python -m bot.cli --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 70000

Credentials via env vars:
  BINANCE_API_KEY, BINANCE_API_SECRET
"""

import argparse
import os
import sys

from bot.client import BinanceClient
from bot.logging_config import setup_logger
from bot.orders import format_order_response, place_limit_order, place_market_order
from bot.validators import validate_order_type, validate_price, validate_quantity, validate_side, validate_symbol

logger = setup_logger("cli")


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
    order.add_argument("--symbol", required=False, help="e.g. BTCUSDT")
    order.add_argument("--side", required=False, choices=["BUY", "SELL"])
    order.add_argument("--type", dest="order_type", required=False, choices=["MARKET", "LIMIT"])
    order.add_argument("--quantity", required=False)
    order.add_argument("--price", default=None, help="Required for LIMIT orders")
    order.add_argument("--tif", default="GTC", choices=["GTC", "IOC", "FOK"],
                       help="Time-in-force for LIMIT (default: GTC)")
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Launch guided prompts for order details.",
    )
    return parser


def _prompt_until_valid(prompt_text: str, validator):
    while True:
        value = input(prompt_text).strip()
        try:
            return validator(value)
        except ValueError as exc:
            print(f"[INVALID] {exc}. Please try again.\n")


def _choose_from_menu(label: str, options: list[str]) -> str:
    print(f"\n{label}")
    for index, option in enumerate(options, start=1):
        print(f"  {index}) {option}")
    while True:
        raw = input("Choose an option number: ").strip()
        if not raw.isdigit():
            print("[INVALID] Enter a number.\n")
            continue
        idx = int(raw)
        if 1 <= idx <= len(options):
            return options[idx - 1]
        print("[INVALID] Selection out of range.\n")


def _collect_interactive_inputs(args):
    print("\n" + "═" * 48)
    print("  INTERACTIVE ORDER ENTRY")
    print("═" * 48)
    symbol = _prompt_until_valid("Symbol (e.g. BTCUSDT): ", validate_symbol)
    side = _choose_from_menu("Side:", ["BUY", "SELL"])
    order_type = _choose_from_menu("Order type:", ["MARKET", "LIMIT"])
    quantity = _prompt_until_valid("Quantity: ", validate_quantity)
    price = None
    tif = "GTC"
    if order_type == "LIMIT":
        price = _prompt_until_valid("Price: ", lambda v: validate_price(v, order_type))
        tif = _choose_from_menu("Time in force:", ["GTC", "IOC", "FOK"])

    args.symbol = symbol
    args.side = side
    args.order_type = order_type
    args.quantity = str(quantity)
    args.price = str(price) if price is not None else None
    args.tif = tif


def main():
    parser = build_parser()
    args = parser.parse_args()

    api_key = args.api_key or os.getenv("BINANCE_API_KEY", "")
    api_secret = args.api_secret or os.getenv("BINANCE_API_SECRET", "")

    if not api_key or not api_secret:
        parser.error("Set BINANCE_API_KEY / BINANCE_API_SECRET or pass --api-key / --api-secret.")

    if args.interactive:
        _collect_interactive_inputs(args)

    missing = [name for name in ("symbol", "side", "order_type", "quantity") if getattr(args, name) in (None, "")]
    if missing:
        parser.error(
            f"Missing required arguments: {', '.join(missing)}. "
            "Provide flags or use --interactive."
        )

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

    logger.info(f"Order request | symbol={symbol} side={side} type={order_type} qty={quantity} price={price}")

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
