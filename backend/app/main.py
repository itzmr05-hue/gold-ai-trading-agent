from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
import base64
from .config import CORS_ORIGINS
from .market_data import get_candles
from .ai import analyze_candles, analyze_image
from .annotate import annotate
from .database import init_db, all_trades, insert_trade

app = FastAPI(title="GOLD AI XAUUSD API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=CORS_ORIGINS, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])

@app.on_event("startup")
def startup(): init_db()

@app.get("/api/health")
def health(): return {"ok": True, "market": "XAUUSD"}

@app.get("/api/market")
async def market(timeframe: str = "5min"):
    if timeframe not in {"1min","5min","15min","1h","4h"}: raise HTTPException(400, "Unsupported timeframe")
    return await get_candles(timeframe)

@app.post("/api/analyze")
async def live_analysis(body: dict):
    timeframe = body.get("timeframe", "5min")
    if timeframe not in {"1min","5min","15min","1h","4h"}: raise HTTPException(400, "Unsupported timeframe")
    feed = await get_candles(timeframe)
    candles = body.get("candles") or feed.get("candles", [])
    if not candles:
        return JSONResponse(status_code=503, content={"error": "No candle feed. Configure TWELVEDATA_API_KEY or provide candles.", "market_status": feed})
    try:
        result = analyze_candles(candles, timeframe, body.get("question", "Analyze XAUUSD"))
        result["data_source"] = "user supplied candles" if body.get("candles") else feed["source"]
        result["latest_candle_time"] = candles[-1].get("time")
        return result
    except Exception as exc: raise HTTPException(502, str(exc))

@app.post("/api/analyze-image")
async def image_analysis(file: UploadFile = File(...), timeframe: str = Form("5min"), question: str = Form("Analyze this XAUUSD chart")):
    if file.content_type not in {"image/png","image/jpeg","image/webp"}: raise HTTPException(400, "Upload PNG, JPG or WEBP")
    raw = await file.read()
    if len(raw) > 12 * 1024 * 1024: raise HTTPException(413, "Image must be smaller than 12 MB")
    try:
        data_url = f"data:{file.content_type};base64,{base64.b64encode(raw).decode()}"
        result = analyze_image(data_url, timeframe, question)
        result["annotated_image_base64"] = annotate(raw, result.get("annotation_instructions", []))
        return result
    except Exception as exc: raise HTTPException(502, str(exc))

class RiskRequest(BaseModel):
    balance: float = Field(gt=0)
    risk_percent: float = Field(gt=0, le=100)
    entry: float = Field(gt=0)
    stop_loss: float = Field(gt=0)
    contract_size: float = Field(default=100, gt=0)

@app.post("/api/risk")
def calculate_risk(r: RiskRequest):
    distance = abs(r.entry-r.stop_loss)
    if distance == 0: raise HTTPException(400, "Entry and stop loss cannot be equal")
    amount = r.balance*r.risk_percent/100
    loss_per_lot = distance*r.contract_size
    return {"risk_amount": round(amount,2), "stop_distance": round(distance,5), "suggested_lots": round(amount/loss_per_lot,3), "warning": "Verify broker contract size, tick value, account currency, spread and commissions."}

@app.get("/api/trades")
def trades(): return all_trades()

@app.post("/api/trades")
def save_trade(t: dict):
    if t.get("side") not in {"BUY","SELL"} or "entry" not in t or "stop_loss" not in t: raise HTTPException(400, "side, entry and stop_loss are required")
    return {"id": insert_trade(t), "saved": True}

@app.get("/api/performance")
def performance():
    rows = all_trades()
    closed = [x for x in rows if x["result"] in {"WIN","LOSS","BREAKEVEN"}]
    wins = sum(x["result"] == "WIN" for x in closed)
    return {"total_trades":len(rows), "closed_trades":len(closed), "wins":wins, "losses":sum(x["result"]=="LOSS" for x in closed), "win_rate":round(wins/len(closed)*100,2) if closed else 0, "net_pnl":round(sum(x["pnl"] or 0 for x in closed),2)}
