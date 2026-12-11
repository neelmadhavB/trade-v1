export default function PriceEquityChart({ candles = [], backtestDetail = null }) {
  const pts = backtestDetail && backtestDetail.equity_curve && backtestDetail.equity_curve.length ? backtestDetail.equity_curve : candles.slice(-60).map((c) => ({ ts: c.timestamp, close: c.close, equity: null }));
  if (pts.length < 2) return <div className='h-40 rounded-xl bg-slate-950/60 border border-slate-800/80 flex items-center justify-center text-xs text-slate-500'>Sync OHLCV candles to render live price &amp; backtest equity curve</div>;
  const w = 640, h = 190, pad = 16;
  const closes = pts.map((p) => p.close);
  const minC = Math.min(...closes), maxC = Math.max(...closes), spanC = maxC - minC || 1;
  const toX = (i) => pad + (i / (pts.length - 1)) * (w - pad * 2);
  const toYc = (v) => h - pad - ((v - minC) / spanC) * (h - pad * 2);
  const priceLine = pts.map((p, i) => toX(i).toFixed(1) + ',' + toYc(p.close).toFixed(1)).join(' ');
  const hasEq = pts.some((p) => p.equity !== null);
  let eqLine = '';
  if (hasEq) {
    const eqs = pts.map((p) => p.equity);
    const minE = Math.min(...eqs), maxE = Math.max(...eqs), spanE = maxE - minE || 1;
    const toYe = (v) => h - pad - ((v - minE) / spanE) * (h - pad * 2);
    eqLine = pts.map((p, i) => toX(i).toFixed(1) + ',' + toYe(p.equity).toFixed(1)).join(' ');
  }
  const tsMap = new Map(pts.map((p, i) => [p.ts, i]));
  const markers = (backtestDetail && backtestDetail.markers ? backtestDetail.markers : []).filter((m) => tsMap.has(m.ts));
  return (
    <div className='bg-slate-950/75 border border-slate-800 rounded-xl p-3 space-y-2'>
      <div className='flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-400'>
        <div className='flex items-center gap-3'><span className='inline-flex items-center gap-1'><i className='w-2.5 h-0.5 bg-sky-400 inline-block' /> Price ({minC.toFixed(1)} – {maxC.toFixed(1)})</span>{hasEq && <span className='inline-flex items-center gap-1 text-emerald-400'><i className='w-2.5 h-0.5 bg-emerald-400 inline-block' /> Equity Curve</span>}</div>
        {backtestDetail && <span className='font-mono text-amber-300'>Sharpe: {backtestDetail.sharpe_ratio} · Win: {backtestDetail.win_rate_pct}% · PF: {backtestDetail.profit_factor}</span>}
      </div>
      <svg viewBox={'0 0 ' + w + ' ' + h} className='w-full h-40 sm:h-48 overflow-visible'>
        <polyline fill='none' stroke='#38bdf8' strokeWidth='2' points={priceLine} />
        {hasEq && <polyline fill='none' stroke='#34d399' strokeWidth='2' strokeDasharray='4 2' points={eqLine} />}
        {markers.map((m, idx) => { const i = tsMap.get(m.ts); const cx = toX(i); const cy = toYc(m.price); return <circle key={idx} cx={cx} cy={cy} r='4' fill={m.side === 'BUY' ? '#10b981' : '#f43f5e'} stroke='#0f172a' strokeWidth='1.5' />; })}
      </svg>
    </div>
  );
}
