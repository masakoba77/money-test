from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Optional, Dict, Any
from src.simulator import Simulator

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class SimulationRequest(BaseModel):
    symbol: str = "AAPL"
    initial_cash: int = 100000
    commission_rate: float = 0.001
    use_demo: bool = True
    strategy: str = "ma"
    strategy_params: Dict[str, Any] = {}

class SimulationResponse(BaseModel):
    symbol: str
    initial_cash: int
    final_equity: float
    total_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    total_trades: int
    strategy: str
    strategy_params: dict
    equity_records: list
    trade_records: list

@app.get("/api/health")
def health_check():
    return {"status": "ok", "message": "Stock Simulator API is running"}

@app.get("/api/default-config")
def default_config():
    return {
        "symbol": "AAPL",
        "initial_cash": 100000,
        "commission_rate": 0.001,
        "strategies": {
            "ma": {
                "name": "Moving Average Crossover",
                "params": {"short_window": 20, "long_window": 50}
            },
            "rsi": {
                "name": "RSI Strategy",
                "params": {"period": 14, "overbought": 70, "oversold": 30}
            },
            "macd": {
                "name": "MACD Strategy",
                "params": {"fast": 12, "slow": 26, "signal": 9}
            },
            "bollinger": {
                "name": "Bollinger Bands Strategy",
                "params": {"period": 20, "std_dev": 2}
            }
        }
    }

@app.post("/api/simulate")
def simulate(request: SimulationRequest):
    try:
        simulator = Simulator(
            symbol=request.symbol,
            initial_cash=request.initial_cash,
            commission_rate=request.commission_rate,
            strategy=request.strategy,
            **request.strategy_params
        )

        success = simulator.run(use_demo=request.use_demo)
        if not success:
            raise HTTPException(status_code=500, detail="Simulation failed")

        results = simulator.get_results()
        return SimulationResponse(**results)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

import os
frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
if os.path.exists(frontend_path):
    app.mount("/", StaticFiles(directory=frontend_path, html=True), name="frontend")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
