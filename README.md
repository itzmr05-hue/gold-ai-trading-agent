# GOLD AI — XAUUSD Trading Agent

A full-stack starter for an XAUUSD-only AI analysis website. Includes a Next.js dashboard with 10 modules, TradingView chart embed, FastAPI backend, OpenAI candle/image analysis, annotated screenshot output, risk calculator, SQLite trade journal and performance summary.

## Requirements
- Node.js 20+
- Python 3.11+
- OpenAI API key
- Optional Twelve Data API key for the sample XAU/USD candle feed

## Backend setup (Windows)
```bat
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```
Edit `backend\.env` and add `OPENAI_API_KEY`. Add `TWELVEDATA_API_KEY` for the live candle feed. Then run:
```bat
uvicorn app.main:app --reload --port 8000
```
API docs: http://127.0.0.1:8000/docs

## Frontend setup (new terminal)
```bat
cd frontend
npm install
copy .env.local.example .env.local
npm run dev
```
Open http://localhost:3000.

## Modules
1. Dashboard and TradingView chart
2. Live Market AI
3. Upload Chart AI + annotated screenshot
4. AI Trading Assistant
5. Signals
6. Risk / lot-size calculator
7. Trade journal
8. Performance analytics
9. ICT/SMC learning library
10. Settings / connection status

## Important architecture notes
- TradingView is embedded as a chart widget. It does not expose its chart candles to this app through a public widget API. The AI candle feed is separate and uses Twelve Data `XAU/USD`; provider symbol availability, latency and history depend on your subscription. Verify prices against your broker.
- If no market-data key is configured, live market analysis returns an explicit unavailable message; it does not invent live prices.
- Image AI can only analyze visible screenshot evidence. A single image cannot confirm hidden candles or multiple timeframes. Annotation positions are model-estimated and may be imperfect.
- This starter has no broker order execution. AI scores are heuristic, not probabilities of profit. Test with demo data and backtesting.
- SQLite is for local development. Before public launch, add authentication, per-user data isolation, rate limits, upload validation, HTTPS, secrets management and PostgreSQL.

## Deployment
Deploy `frontend` to Netlify or Vercel and `backend` to a Python host (Render, Railway, Fly.io or VPS). Set `NEXT_PUBLIC_API_BASE` to your deployed backend URL. Set API keys only in backend environment variables, never in `NEXT_PUBLIC_*`.
