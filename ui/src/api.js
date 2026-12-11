const BASE = import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000';

async function req(path, opts = {}) {
  const res = await fetch(BASE + path, { headers: { 'Content-Type': 'application/json' }, ...opts });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || 'Request failed');
  }
  return res.json();
}

export const api = {
  symbols: () => req('/api/market/symbols'),
  syncMarket: (body) => req('/api/market/sync', { method: 'POST', body: JSON.stringify(body) }),
  candles: (symbol, timeframe = '15m', limit = 80) => req('/api/market/candles?symbol=' + encodeURIComponent(symbol) + '&timeframe=' + timeframe + '&limit=' + limit),
  portfolios: () => req('/api/portfolios'),
  placeOrder: (body) => req('/api/portfolios/orders', { method: 'POST', body: JSON.stringify(body) }),
  trades: (pid) => req('/api/portfolios/' + pid + '/trades'),
  markToMarket: (pid) => req('/api/portfolios/' + pid + '/mark-to-market', { method: 'POST' }),
  catalog: () => req('/api/strategies/catalog'),
  strategies: () => req('/api/strategies'),
  createStrategy: (body) => req('/api/strategies', { method: 'POST', body: JSON.stringify(body) }),
  toggleStrategy: (id) => req('/api/strategies/' + id + '/toggle', { method: 'PATCH' }),
  runActive: () => req('/api/strategies/run-active', { method: 'POST' }),
  runBacktest: (body) => req('/api/strategies/backtest/detailed', { method: 'POST', body: JSON.stringify(body) }),
  tournament: (body) => req('/api/strategies/tournament', { method: 'POST', body: JSON.stringify(body) }),
  scanner: (market, timeframe, strategy_type) => req('/api/strategies/scanner?market=' + market + '&timeframe=' + timeframe + '&strategy_type=' + strategy_type),
  backtests: () => req('/api/strategies/backtests'),
};
