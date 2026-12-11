import { useEffect, useState } from 'react';
import { Activity, BookOpen, Compass, Play, RefreshCw, Rocket, ShieldCheck, Sparkles, TrendingUp, Wallet, X, Zap } from 'lucide-react';
import { api } from './api';

export default function App() {
  const [portfolios, setPortfolios] = useState([]);
  const [selectedPid, setSelectedPid] = useState(null);
  const [symbols, setSymbols] = useState({ nse_indexes: [], crypto_pairs: [], timeframes: [] });
  const [symbol, setSymbol] = useState('NIFTY 50');
  const [market, setMarket] = useState('NSE');
  const [timeframe, setTimeframe] = useState('15m');
  const [candles, setCandles] = useState([]);
  const [trades, setTrades] = useState([]);
  const [strategies, setStrategies] = useState([]);
  const [backtests, setBacktests] = useState([]);
  const [strategyType, setStrategyType] = useState('ema_crossover');
  const [orderSide, setOrderSide] = useState('BUY');
  const [orderQty, setOrderQty] = useState(1);
  const [statusMsg, setStatusMsg] = useState('');
  const [busy, setBusy] = useState(false);
  const [guideOpen, setGuideOpen] = useState(false);
  const activePortfolio = portfolios.find((p) => p.id === selectedPid) || portfolios[0];
  async function loadAll(pidOverride = null) {
    const [pList, symData, sList, bList] = await Promise.all([api.portfolios(), api.symbols(), api.strategies(), api.backtests()]);
    setPortfolios(pList); setSymbols(symData); setStrategies(sList); setBacktests(bList);
    const targetPid = pidOverride || selectedPid || (pList[0] && pList[0].id);
    if (targetPid) { setSelectedPid(targetPid); setTrades(await api.trades(targetPid)); }
  }
  async function loadCandles(sym = symbol, tf = timeframe) { setCandles(await api.candles(sym, tf, 40)); }
  useEffect(() => { loadAll().then(() => loadCandles('NIFTY 50', '15m')).catch((e) => setStatusMsg(e.message)); }, []);
  function handlePortfolioSwitch(pid) {
    setSelectedPid(pid);
    const p = portfolios.find((x) => x.id === pid);
    if (p) { const nextSym = p.market === 'NSE' ? 'NIFTY 50' : 'BTC-USD'; setMarket(p.market); setSymbol(nextSym); loadCandles(nextSym, timeframe); api.trades(pid).then(setTrades); }
  }
  async function runAction(fn, label) {
    setBusy(true); setStatusMsg('');
    try { await fn(); await loadAll(activePortfolio && activePortfolio.id); await loadCandles(symbol, timeframe); setStatusMsg(label); }
    catch (e) { setStatusMsg('Error: ' + e.message); } finally { setBusy(false); }
  }
  const symbolChoices = market === 'NSE' ? symbols.nse_indexes : symbols.crypto_pairs;
  const latestClose = candles.length ? candles[candles.length - 1].close : null;
  const recentCandles = candles.slice(-10).reverse();
  return (
    <div className='min-h-screen px-3 py-4 sm:p-6 max-w-7xl mx-auto space-y-4 sm:space-y-6'>
      <header className='flex flex-col md:flex-row md:items-center md:justify-between gap-3 border-b border-slate-800 pb-4'>
        <div className='flex items-center justify-between gap-2.5'>
          <div className='flex items-center gap-2.5'><TrendingUp className='w-6 h-6 sm:w-7 sm:h-7 text-emerald-400 shrink-0' /><div><h1 className='text-lg sm:text-xl font-bold text-white leading-tight'>Neel Auto Paper Trader</h1><p className='text-xs text-slate-400'>NSE Indexes &amp; Crypto Algorithmic Paper Workbench</p></div></div>
          <button onClick={() => setGuideOpen(true)} className='md:hidden min-h-[38px] inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-amber-500/15 text-amber-300 border border-amber-500/40 text-xs font-semibold'><BookOpen className='w-3.5 h-3.5' /> README</button>
        </div>
        <div className='flex items-center gap-2 overflow-x-auto pb-1 md:pb-0'>
          {portfolios.map((p) => (<button key={p.id} onClick={() => handlePortfolioSwitch(p.id)} className={'min-h-[40px] px-3 py-1.5 rounded-lg text-xs sm:text-sm font-medium whitespace-nowrap transition ' + (activePortfolio && activePortfolio.id === p.id ? 'bg-emerald-500 text-slate-950' : 'bg-slate-800 text-slate-300 hover:bg-slate-700')}>{p.name} ({p.currency})</button>))}
          <button disabled={busy} onClick={() => runAction(() => api.runActive(), 'Active strategies evaluated')} className='min-h-[40px] flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-xs sm:text-sm font-medium text-white whitespace-nowrap disabled:opacity-50'><Zap className='w-4 h-4 shrink-0' /> Run Bots</button>
          <button onClick={() => setGuideOpen(true)} className='hidden md:inline-flex min-h-[40px] items-center gap-1.5 px-3 py-1.5 rounded-lg bg-amber-500/15 hover:bg-amber-500/25 text-amber-300 border border-amber-500/40 text-sm font-semibold whitespace-nowrap'><BookOpen className='w-4 h-4' /> README</button>
        </div>
      </header>
      {guideOpen && (
        <div className='fixed inset-0 z-50 bg-slate-950/80 backdrop-blur-sm flex items-end sm:items-center justify-center p-0 sm:p-4'>
          <div className='bg-slate-900 border border-slate-700 rounded-t-2xl sm:rounded-2xl w-full max-w-2xl max-h-[88vh] overflow-y-auto p-5 sm:p-6 space-y-5 shadow-2xl'>
            <div className='flex items-start justify-between gap-3 border-b border-slate-800 pb-3'>
              <div className='flex items-center gap-2.5'><Sparkles className='w-5 h-5 text-amber-400 shrink-0' /><div><h2 className='text-base sm:text-lg font-bold text-white'>Neel&apos;s Flight Manual (Zero-Rupee Risk Edition)</h2><p className='text-xs text-slate-400'>Simulated cash, real math, zero heartburn. Here is how to fly this cockpit.</p></div></div>
              <button onClick={() => setGuideOpen(false)} aria-label='Close README' className='min-h-[36px] min-w-[36px] flex items-center justify-center rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-300'><X className='w-4 h-4' /></button>
            </div>
            <div className='grid grid-cols-1 sm:grid-cols-2 gap-3 text-xs'>
              <div className='bg-slate-950/70 border border-slate-800 rounded-xl p-3.5 space-y-1'><div className='flex items-center gap-1.5 font-semibold text-sky-400'><Compass className='w-4 h-4' /> 1. Pick Your Arena</div><p className='text-slate-300'>Toggle between <strong>NSE Paper Fund (INR)</strong> for 15 Indian indexes and <strong>Crypto Paper Fund (USD)</strong> for 10 coins up top.</p></div>
              <div className='bg-slate-950/70 border border-slate-800 rounded-xl p-3.5 space-y-1'><div className='flex items-center gap-1.5 font-semibold text-emerald-400'><Activity className='w-4 h-4' /> 2. Feed the Beast</div><p className='text-slate-300'>Pick a symbol + timeframe and tap <strong>Sync OHLCV</strong> to pull live candles or synthetic market waves.</p></div>
              <div className='bg-slate-950/70 border border-slate-800 rounded-xl p-3.5 space-y-1'><div className='flex items-center gap-1.5 font-semibold text-amber-400'><Rocket className='w-4 h-4' /> 3. Time-Travel First</div><p className='text-slate-300'>Hit <strong>Backtest</strong> on all 8 strategies (EMA, RSI, Bollinger, MACD, Supertrend, VWAP, Donchian, StochRSI) with slippage + brokerage included.</p></div>
              <div className='bg-slate-950/70 border border-slate-800 rounded-xl p-3.5 space-y-1'><div className='flex items-center gap-1.5 font-semibold text-indigo-400'><ShieldCheck className='w-4 h-4' /> 4. Manual or Autopilot</div><p className='text-slate-300'>Fire instant <strong>BUY/SELL</strong> paper orders, or tap <strong>Save Bot</strong> + toggle <strong>ACTIVE</strong> and click <strong>Run Bots</strong>.</p></div>
            </div>
            <div className='bg-slate-800/60 border border-slate-700/80 rounded-xl p-3.5 space-y-2'><div className='text-xs font-semibold text-white'>1-Tap Test Flight:</div><div className='flex flex-wrap gap-2'>
              <button disabled={busy} onClick={() => { setGuideOpen(false); runAction(() => api.syncMarket({ symbol, market, timeframe, period: '5d' }), 'Synced ' + symbol); }} className='min-h-[38px] px-3 py-1.5 rounded-lg bg-sky-600 hover:bg-sky-500 text-xs font-semibold text-white'>Sync {symbol} Now</button>
              <button disabled={busy} onClick={() => { setGuideOpen(false); runAction(() => api.runBacktest({ strategy_type: strategyType, symbol, market, timeframe, initial_capital: activePortfolio ? activePortfolio.initial_capital : 100000 }), 'Backtest done on ' + symbol); }} className='min-h-[38px] px-3 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-500 text-xs font-semibold text-white'>Run Quick Backtest</button>
              <a href='http://127.0.0.1:8000/docs' target='_blank' rel='noreferrer' className='min-h-[38px] inline-flex items-center px-3 py-1.5 rounded-lg bg-slate-700 hover:bg-slate-600 text-xs font-semibold text-slate-200'>Swagger API Docs</a>
            </div></div>
          </div>
        </div>
      )}
      {statusMsg && <div className='px-3.5 py-2.5 rounded-lg bg-slate-800/90 border border-slate-700 text-xs sm:text-sm text-emerald-300 break-words'>{statusMsg}</div>}
      {activePortfolio && (
        <section className='grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4'>
          <div className='bg-slate-900 border border-slate-800 rounded-xl p-3.5 sm:p-4'><div className='flex items-center justify-between text-slate-400 text-[11px] sm:text-xs'><span>Initial Capital</span><Wallet className='w-3.5 h-3.5 sm:w-4 sm:h-4' /></div><div className='text-base sm:text-xl font-semibold mt-1 truncate'>{activePortfolio.currency} {activePortfolio.initial_capital.toLocaleString()}</div></div>
          <div className='bg-slate-900 border border-slate-800 rounded-xl p-3.5 sm:p-4'><div className='text-slate-400 text-[11px] sm:text-xs'>Available Cash</div><div className='text-base sm:text-xl font-semibold mt-1 text-white truncate'>{activePortfolio.currency} {activePortfolio.cash_balance.toLocaleString()}</div></div>
          <div className='bg-slate-900 border border-slate-800 rounded-xl p-3.5 sm:p-4'><div className='text-slate-400 text-[11px] sm:text-xs'>Realized PnL</div><div className={'text-base sm:text-xl font-semibold mt-1 truncate ' + (activePortfolio.realized_pnl >= 0 ? 'text-emerald-400' : 'text-rose-400')}>{activePortfolio.currency} {activePortfolio.realized_pnl.toFixed(2)}</div></div>
          <div className='bg-slate-900 border border-slate-800 rounded-xl p-3.5 sm:p-4 flex flex-col justify-between'><div className='text-slate-400 text-[11px] sm:text-xs'>Open Positions ({activePortfolio.positions.length})</div><button disabled={busy} onClick={() => runAction(() => api.markToMarket(activePortfolio.id), 'Positions marked to market')} className='mt-2 min-h-[36px] inline-flex items-center justify-center gap-1.5 px-2.5 py-1 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs text-slate-200'><RefreshCw className='w-3.5 h-3.5' /> Refresh MTM</button></div>
        </section>
      )}
      <section className='grid grid-cols-1 lg:grid-cols-3 gap-4 sm:gap-6'>
        <div className='lg:col-span-2 bg-slate-900 border border-slate-800 rounded-xl p-4 sm:p-5 space-y-4'>
          <div className='flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3'><div className='flex items-center gap-2'><Activity className='w-5 h-5 text-sky-400 shrink-0' /><h2 className='font-semibold text-sm sm:text-base text-white'>Market Feed &amp; Recent Candles</h2></div><div className='grid grid-cols-2 sm:flex sm:flex-wrap items-center gap-2'><select value={symbol} onChange={(e) => { setSymbol(e.target.value); loadCandles(e.target.value, timeframe); }} className='col-span-2 sm:col-span-1 min-h-[40px] bg-slate-800 border border-slate-700 rounded-lg px-2.5 py-1.5 text-sm'>{symbolChoices.map((s) => <option key={s} value={s}>{s}</option>)}</select><select value={timeframe} onChange={(e) => { setTimeframe(e.target.value); loadCandles(symbol, e.target.value); }} className='min-h-[40px] bg-slate-800 border border-slate-700 rounded-lg px-2.5 py-1.5 text-sm'>{(symbols.timeframes || ['15m']).map((tf) => <option key={tf} value={tf}>{tf}</option>)}</select><button disabled={busy} onClick={() => runAction(() => api.syncMarket({ symbol, market, timeframe, period: '5d' }), 'Synced ' + symbol + ' (' + timeframe + ')')} className='min-h-[40px] px-3 py-1.5 rounded-lg bg-sky-600 hover:bg-sky-500 text-sm font-medium text-white disabled:opacity-50'>Sync OHLCV</button></div></div>
          <div className='text-xs sm:text-sm text-slate-300'>Latest Close: <span className='font-mono font-semibold text-emerald-400'>{latestClose !== null ? latestClose : 'No candles yet (tap Sync OHLCV)'}</span></div>
          <div className='sm:hidden space-y-2 max-h-72 overflow-y-auto'>{recentCandles.map((c) => (<div key={c.timestamp} className='bg-slate-950/70 border border-slate-800/80 rounded-lg p-2.5 text-xs font-mono space-y-1'><div className='flex justify-between text-slate-400'><span>{c.timestamp.slice(0, 16).replace('T', ' ')}</span><span className='text-white font-semibold'>C: {c.close}</span></div><div className='flex justify-between text-[11px] text-slate-400'><span>O: {c.open}</span><span>H: {c.high}</span><span>L: {c.low}</span><span>V: {Math.round(c.volume)}</span></div></div>))}</div>
          <div className='hidden sm:block overflow-x-auto max-h-64'><table className='w-full text-xs text-left'><thead className='text-slate-400 border-b border-slate-800'><tr><th className='py-2'>Timestamp</th><th>Open</th><th>High</th><th>Low</th><th>Close</th><th>Vol</th></tr></thead><tbody className='divide-y divide-slate-800/60 font-mono'>{recentCandles.map((c) => (<tr key={c.timestamp}><td className='py-1.5 text-slate-400'>{c.timestamp.slice(0, 19).replace('T', ' ')}</td><td>{c.open}</td><td>{c.high}</td><td>{c.low}</td><td className='text-white'>{c.close}</td><td>{Math.round(c.volume)}</td></tr>))}</tbody></table></div>
        </div>
        <div className='bg-slate-900 border border-slate-800 rounded-xl p-4 sm:p-5 space-y-4'>
          <h2 className='font-semibold text-sm sm:text-base text-white'>Manual Paper Order &amp; Backtest</h2>
          <div className='space-y-3 border-b border-slate-800 pb-4'><div className='grid grid-cols-2 gap-2'><select value={orderSide} onChange={(e) => setOrderSide(e.target.value)} className='min-h-[42px] bg-slate-800 border border-slate-700 rounded-lg px-2.5 py-1.5 text-sm'><option value='BUY'>BUY</option><option value='SELL'>SELL</option></select><input type='number' step='0.1' min='0.01' value={orderQty} onChange={(e) => setOrderQty(Number(e.target.value))} className='min-h-[42px] bg-slate-800 border border-slate-700 rounded-lg px-2.5 py-1.5 text-sm' /></div><button disabled={busy || !activePortfolio} onClick={() => runAction(() => api.placeOrder({ portfolio_id: activePortfolio.id, symbol, side: orderSide, quantity: orderQty }), orderSide + ' ' + orderQty + ' ' + symbol + ' filled')} className='min-h-[42px] w-full py-2 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-sm font-semibold text-white disabled:opacity-50'>Execute Paper {orderSide}</button></div>
          <div className='space-y-3'><label className='block text-xs text-slate-400'>Algorithmic Strategy</label><select value={strategyType} onChange={(e) => setStrategyType(e.target.value)} className='min-h-[42px] w-full bg-slate-800 border border-slate-700 rounded-lg px-2.5 py-1.5 text-sm'><option value='ema_crossover'>EMA Crossover (9/21)</option><option value='rsi_reversion'>RSI Mean Reversion (14)</option><option value='bollinger_breakout'>Bollinger Breakout (20, 2.0)</option><option value='macd_crossover'>MACD Crossover (12/26/9)</option><option value='supertrend'>Supertrend ATR (10, 3.0)</option><option value='vwap_reversion'>VWAP Reversion (20, 1.5)</option><option value='donchian_breakout'>Donchian Breakout (20/10)</option><option value='stochastic_rsi'>Stochastic RSI (14, 3, 3)</option><option value='mtf_pivot_price_action'>MTF Daily/Weekly Res + Price Action</option><option value='htf_sr_break_retest'>Hourly/Daily S&amp;R Break &amp; Retest</option><option value='triple_tf_confluence'>Triple-TF Trend + Engulfing PA</option></select><div className='grid grid-cols-2 gap-2'><button disabled={busy} onClick={() => runAction(() => api.runBacktest({ strategy_type: strategyType, symbol, market, timeframe, initial_capital: activePortfolio ? activePortfolio.initial_capital : 100000 }), 'Backtest complete for ' + strategyType)} className='min-h-[42px] flex items-center justify-center gap-1 py-2 rounded-lg bg-amber-600 hover:bg-amber-500 text-xs sm:text-sm font-semibold text-white'><Play className='w-3.5 h-3.5' /> Backtest</button><button disabled={busy || !activePortfolio} onClick={() => runAction(() => api.createStrategy({ name: strategyType + '_' + symbol + '_' + Date.now().toString().slice(-4), strategy_type: strategyType, symbol, market, timeframe, portfolio_id: activePortfolio.id }), 'Strategy deployed')} className='min-h-[42px] py-2 rounded-lg bg-slate-700 hover:bg-slate-600 text-xs sm:text-sm font-semibold text-white'>Save Bot</button></div></div>
        </div>
      </section>
      <section className='grid grid-cols-1 lg:grid-cols-2 gap-4 sm:gap-6'>
        <div className='bg-slate-900 border border-slate-800 rounded-xl p-4 sm:p-5 space-y-3'><h2 className='font-semibold text-sm sm:text-base text-white'>Open Positions &amp; Recent Fills</h2>{activePortfolio && activePortfolio.positions && activePortfolio.positions.length ? (<div className='space-y-2'>{activePortfolio.positions.map((pos) => (<div key={pos.id} className='flex flex-col sm:flex-row sm:justify-between sm:items-center gap-1 bg-slate-800/70 px-3 py-2.5 rounded-lg text-xs'><span className='font-semibold text-white'>{pos.symbol} ({pos.quantity})</span><span className='text-slate-300'>Avg: {pos.avg_entry_price} Ã‚Â· Last: {pos.last_price}</span><span className={'font-semibold ' + (pos.unrealized_pnl >= 0 ? 'text-emerald-400' : 'text-rose-400')}>{pos.unrealized_pnl.toFixed(2)}</span></div>))}</div>) : <p className='text-xs text-slate-500'>No open positions in this portfolio.</p>}<div className='pt-2 border-t border-slate-800 space-y-2 max-h-48 overflow-y-auto'>{trades.slice(0, 8).map((t) => (<div key={t.id} className='flex flex-wrap justify-between gap-1 text-xs text-slate-300 font-mono'><span>{t.side} {t.quantity} {t.symbol} @ {t.execution_price}</span><span className={t.realized_pnl >= 0 ? 'text-emerald-400' : 'text-rose-400'}>PnL: {t.realized_pnl.toFixed(2)}</span></div>))}</div></div>
        <div className='bg-slate-900 border border-slate-800 rounded-xl p-4 sm:p-5 space-y-3'><h2 className='font-semibold text-sm sm:text-base text-white'>Strategies &amp; Backtest Runs</h2><div className='space-y-2'>{strategies.map((s) => (<div key={s.id} className='flex items-center justify-between gap-2 bg-slate-800/70 px-3 py-2 rounded-lg text-xs'><span className='truncate'><strong className='text-white'>{s.name}</strong> ({s.symbol} Ã‚Â· {s.timeframe})</span><button onClick={() => runAction(() => api.toggleStrategy(s.id), 'Toggled ' + s.name)} className={'min-h-[34px] shrink-0 px-2.5 py-1 rounded font-medium ' + (s.is_active ? 'bg-emerald-500/20 text-emerald-300 border border-emerald-500/40' : 'bg-slate-700 text-slate-300')}>{s.is_active ? 'ACTIVE' : 'PAUSED'}</button></div>))}</div><div className='pt-2 border-t border-slate-800 space-y-2 max-h-48 overflow-y-auto'>{backtests.slice(0, 6).map((b) => (<div key={b.id} className='flex flex-col sm:flex-row sm:justify-between gap-1 text-xs bg-slate-950/60 px-3 py-2 rounded'><span className='font-medium text-slate-200'>{b.strategy_type} Ã‚Â· {b.symbol}</span><span className={b.total_return_pct >= 0 ? 'text-emerald-400' : 'text-rose-400'}>Ret: {b.total_return_pct}% Ã‚Â· DD: {b.max_drawdown_pct}% Ã‚Â· Trades: {b.total_trades}</span></div>))}</div></div>
      </section>
    </div>
  );
}
