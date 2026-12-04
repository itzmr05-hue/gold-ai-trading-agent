import httpx
from .config import TWELVEDATA_API_KEY

async def get_candles(interval: str = "5min", outputsize: int = 150):
    if not TWELVEDATA_API_KEY:
        return {"available": False, "source": "Twelve Data", "message": "TWELVEDATA_API_KEY is not configured in backend/.env", "candles": []}
    params = {"symbol": "XAU/USD", "interval": interval, "outputsize": outputsize, "apikey": TWELVEDATA_API_KEY, "format": "JSON"}
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get("https://api.twelvedata.com/time_series", params=params)
        response.raise_for_status()
        data = response.json()
    if "values" not in data:
        return {"available": False, "source": "Twelve Data", "message": data.get("message", "No candle data returned"), "candles": []}
    values = [{"time": c["datetime"], "open": float(c["open"]), "high": float(c["high"]), "low": float(c["low"]), "close": float(c["close"]), "volume": float(c.get("volume") or 0)} for c in reversed(data["values"])]
    return {"available": True, "source": "Twelve Data", "message": "Provider candles received. Verify timestamp and quote with your broker.", "candles": values}
