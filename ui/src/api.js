async function req(url, opts = {}) {
  const res = await fetch(url, { headers: { 'Content-Type': 'application/json' }, ...opts });
  const data = await res.json();
  if (!res.ok) throw new Error(data.detail || 'Request failed');
  return data;
}

export const api = {
  health: () => req('/health'),
  symbols: () => req('/api/market/symbols'),
  syncMarket: (body) => req('/api/market/sync', { method: 'POST', body: JSON.stringify(body) }),
  candles: (symbol, timeframe = '15m', limit = 60) => req('/api/market/candles?symbol=' + encodeURIComponent(symbol) + '&timeframe=' + timeframe + '&limit=' + limit),
  portfolios: () => req('/api/portfolios'),
  markToMarket: (id) => req('/api/portfolios/' + id + '/mark-to-market', { method: 'POST' }),
  placeOrder: (body) => req('/api/portfolios/orders', { method: 'POST', body: JSON.stringify(body) }),
  trades: (id) => req('/api/portfolios/' + id + '/trades'),
  availableStrategies: () => req('/api/strategies/available'),
  strategies: () => req('/api/strategies'),
  createStrategy: (body) => req('/api/strategies', { method: 'POST', body: JSON.stringify(body) }),
  toggleStrategy: (id) => req('/api/strategies/' + id + '/toggle', { method: 'PATCH' }),
  runActive: () => req('/api/strategies/run-active', { method: 'POST' }),
  runBacktest: (body) => req('/api/strategies/backtest', { method: 'POST', body: JSON.stringify(body) }),
  backtests: () => req('/api/strategies/backtests'),
};
