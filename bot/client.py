import hashlib
import hmac
import time
from typing import Any, Dict, Optional
from urllib.parse import urlencode

import requests

from bot.logging_config import setup_logger

BASE_URL = "https://testnet.binancefuture.com"
logger = setup_logger("client")


class BinanceClient:
    """Thin wrapper around Binance Futures Testnet REST API."""

    def __init__(self, api_key: str, api_secret: str):
        self.api_key = api_key
        self.api_secret = api_secret
        self.session = requests.Session()
        self.session.headers.update(
            {
                "X-MBX-APIKEY": self.api_key,
                "Content-Type": "application/x-www-form-urlencoded",
            }
        )
        logger.info("BinanceClient initialised (testnet).")

    # ------------------------------------------------------------------ #
    #  Signing                                                             #
    # ------------------------------------------------------------------ #

    def _sign(self, params: Dict[str, Any]) -> Dict[str, Any]:
        query = urlencode(params)
        signature = hmac.new(
            self.api_secret.encode("utf-8"),
            query.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()
        params["signature"] = signature
        return params

    def _timestamp(self) -> int:
        return int(time.time() * 1000)

    # ------------------------------------------------------------------ #
    #  Raw HTTP helpers                                                    #
    # ------------------------------------------------------------------ #

    def _get(self, path: str, params: Optional[Dict] = None, signed: bool = False) -> Any:
        params = params or {}
        if signed:
            params["timestamp"] = self._timestamp()
            params = self._sign(params)
        url = BASE_URL + path
        logger.debug(f"GET {url} | params={params}")
        try:
            resp = self.session.get(url, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            logger.debug(f"GET response: {data}")
            return data
        except requests.exceptions.HTTPError as exc:
            self._handle_http_error(exc)
        except requests.exceptions.ConnectionError:
            logger.error("Network error: unable to reach Binance testnet.")
            raise ConnectionError("Cannot connect to Binance Futures Testnet. Check your network.")
        except requests.exceptions.Timeout:
            logger.error("Request timed out.")
            raise TimeoutError("Request to Binance API timed out.")

    def _post(self, path: str, params: Dict, signed: bool = True) -> Any:
        if signed:
            params["timestamp"] = self._timestamp()
            params = self._sign(params)
        url = BASE_URL + path
        logger.debug(f"POST {url} | params={params}")
        try:
            resp = self.session.post(url, data=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()
            logger.debug(f"POST response: {data}")
            return data
        except requests.exceptions.HTTPError as exc:
            self._handle_http_error(exc)
        except requests.exceptions.ConnectionError:
            logger.error("Network error: unable to reach Binance testnet.")
            raise ConnectionError("Cannot connect to Binance Futures Testnet. Check your network.")
        except requests.exceptions.Timeout:
            logger.error("Request timed out.")
            raise TimeoutError("Request to Binance API timed out.")

    # ------------------------------------------------------------------ #
    #  Error handling                                                      #
    # ------------------------------------------------------------------ #

    @staticmethod
    def _handle_http_error(exc: requests.exceptions.HTTPError):
        try:
            body = exc.response.json()
            code = body.get("code", "?")
            msg = body.get("msg", str(exc))
        except Exception:
            code, msg = "?", str(exc)
        logger.error(f"Binance API error {code}: {msg}")
        raise RuntimeError(f"Binance API error [{code}]: {msg}")

    # ------------------------------------------------------------------ #
    #  Public API methods                                                  #
    # ------------------------------------------------------------------ #

    def get_server_time(self) -> int:
        data = self._get("/fapi/v1/time")
        return data["serverTime"]

    def get_exchange_info(self) -> Dict:
        return self._get("/fapi/v1/exchangeInfo")

    def get_account(self) -> Dict:
        return self._get("/fapi/v2/account", signed=True)

    def place_order(self, **kwargs) -> Dict:
        """Place an order. STOP_MARKET uses the correct stop-order endpoint."""
        order_type = kwargs.get("type", "")
        if order_type == "STOP_MARKET":
            # Binance Futures Testnet requires stopPrice-based orders
            # to be submitted as STOP type with stopPrice param
            kwargs["type"] = "STOP_MARKET"
            return self._post("/fapi/v1/order", params=kwargs)
        return self._post("/fapi/v1/order", params=kwargs)

    def get_order(self, symbol: str, order_id: int) -> Dict:
        params = {"symbol": symbol, "orderId": order_id}
        return self._get("/fapi/v1/order", params=params, signed=True)
