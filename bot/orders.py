from typing import Any, Dict, Optional

from bot.client import BinanceClient
from bot.logging_config import setup_logger

logger = setup_logger("orders")


def place_market_order(client: BinanceClient, symbol: str, side: str, quantity: float) -> Dict[str, Any]:
    params = {"symbol": symbol, "side": side, "type": "MARKET", "quantity": quantity}
    logger.info(f"Placing MARKET order | symbol={symbol} side={side} qty={quantity}")
    response = client.place_order(**params)
    logger.info(f"MARKET order placed | orderId={response.get('orderId')} status={response.get('status')}")
    return response


def place_limit_order(
    client: BinanceClient, symbol: str, side: str, quantity: float, price: float, time_in_force: str = "GTC"
) -> Dict[str, Any]:
    params = {
        "symbol": symbol,
        "side": side,
        "type": "LIMIT",
        "quantity": quantity,
        "price": price,
        "timeInForce": time_in_force,
    }
    logger.info(f"Placing LIMIT order | symbol={symbol} side={side} qty={quantity} price={price} tif={time_in_force}")
    response = client.place_order(**params)
    logger.info(f"LIMIT order placed | orderId={response.get('orderId')} status={response.get('status')}")
    return response


def format_order_response(response: Dict[str, Any]) -> str:
    lines = [
        "",
        "─" * 48,
        "  ORDER RESPONSE",
        "─" * 48,
        f"  Order ID     : {response.get('orderId', 'N/A')}",
        f"  Symbol       : {response.get('symbol', 'N/A')}",
        f"  Side         : {response.get('side', 'N/A')}",
        f"  Type         : {response.get('type', 'N/A')}",
        f"  Status       : {response.get('status', 'N/A')}",
        f"  Orig Qty     : {response.get('origQty', 'N/A')}",
        f"  Executed Qty : {response.get('executedQty', 'N/A')}",
        f"  Avg Price    : {response.get('avgPrice', 'N/A')}",
        f"  Price        : {response.get('price', 'N/A')}",
        f"  Time         : {response.get('updateTime', 'N/A')}",
        "─" * 48,
    ]
    return "\n".join(lines)
