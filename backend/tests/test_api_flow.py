from fastapi.testclient import TestClient
from app.main import app

def test_end_to_end_paper_trading_flow():
    with TestClient(app) as client:
        assert client.get('/health').status_code == 200
        syms = client.get('/api/market/symbols').json()
        assert 'NIFTY 50' in syms['nse_indexes']
        sync_res = client.post('/api/market/sync', json={'symbol': 'ETH-USD', 'market': 'CRYPTO', 'timeframe': '15m', 'period': '5d'})
        assert sync_res.status_code == 200
        portfolios = client.get('/api/portfolios').json()
        crypto_p = next(p for p in portfolios if p['market'] == 'CRYPTO')
        order_res = client.post('/api/portfolios/orders', json={'portfolio_id': crypto_p['id'], 'symbol': 'ETH-USD', 'side': 'BUY', 'quantity': 0.5})
        assert order_res.status_code == 200
        assert order_res.json()['status'] == 'FILLED'
        bt_res = client.post('/api/strategies/backtest', json={'strategy_type': 'rsi_reversion', 'symbol': 'ETH-USD', 'market': 'CRYPTO', 'timeframe': '15m', 'initial_capital': 10000.0})
        assert bt_res.status_code == 200
        assert 'total_return_pct' in bt_res.json()
