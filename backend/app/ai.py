import json
from openai import OpenAI
from .config import OPENAI_API_KEY, OPENAI_MODEL

SYSTEM = (
    "You are GOLD AI, an educational XAUUSD analyst using ICT, SMC and price action. "
    "Analyze only supplied candles or visible screenshot evidence. Never invent prices, levels, "
    "confirmations, or unseen timeframe data. If evidence is insufficient, contradictory, stale, "
    "or the setup is unconfirmed, choose WAIT / NO TRADE. Confidence is a heuristic quality score, "
    "not a probability of winning. Never promise profits. Return valid JSON."
)

def _client():
    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY is missing in backend/.env")
    return OpenAI(api_key=OPENAI_API_KEY)

def analyze_candles(candles, timeframe, question):
    payload = {
        "symbol": "XAUUSD", "timeframe": timeframe, "question": question, "candles": candles[-150:],
        "required_json_keys": ["decision BUY/SELL/WAIT", "bias", "confidence_score 0-100", "market_structure", "bos_choch_mss", "liquidity_bsl_ssl", "liquidity_sweeps", "order_blocks", "fvgs_ifvgs", "premium_discount", "support_resistance", "fibonacci", "entry", "stop_loss", "tp1", "tp2", "tp3", "risk_reward", "confirmation_required", "invalidation", "reasoning", "data_limitations"]
    }
    result = _client().chat.completions.create(
        model=OPENAI_MODEL, response_format={"type": "json_object"}, temperature=0.2,
        messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": json.dumps(payload)}]
    )
    return json.loads(result.choices[0].message.content)

def analyze_image(data_url, timeframe, question):
    prompt = f"""Analyze this uploaded XAUUSD chart screenshot. User-selected timeframe: {timeframe}. Question: {question}
Return JSON keys: decision (BUY/SELL/WAIT), bias, confidence_score, visible_price_range, market_structure, bos_choch_mss, liquidity_bsl_ssl, liquidity_sweeps, order_blocks, fvgs_ifvgs, premium_discount, support_resistance, fibonacci, entry, stop_loss, tp1, tp2, tp3, confirmation_required, invalidation, reasoning, data_limitations, annotation_instructions.
annotation_instructions must be a list of objects with type, label, x1,y1,x2,y2 normalized 0..1. Types: liquidity, ob, fvg, premium, buy, sell, structure. Only annotate clearly visible evidence. Do not invent exact prices or infer other timeframes. If uncertain, choose WAIT."""
    result = _client().chat.completions.create(
        model=OPENAI_MODEL, response_format={"type": "json_object"}, temperature=0.2,
        messages=[{"role": "system", "content": SYSTEM}, {"role": "user", "content": [
            {"type": "text", "text": prompt},
            {"type": "image_url", "image_url": {"url": data_url, "detail": "high"}}
        ]}]
    )
    return json.loads(result.choices[0].message.content)
