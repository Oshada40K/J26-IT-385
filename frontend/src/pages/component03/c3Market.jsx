// Fit vs market demand. Fit (model) and demand (Market Pulse job-board listings) are shown side by
// side and never merged. Every number comes from /api/career/market-fit; nothing is estimated here.
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import Icon from '../../components/Icon.jsx'
import { Spinner } from '../../components/loading/index.js'
import { API_BASE_URL } from '../../api/client.js'
import { savedSession } from '../component01/skillApi.js'
import { describeCareerError, getMarketFit } from './careerApi.js'
import { DEMAND_TEXT, fitDemandChart, money, rupees, salaryAxis } from './c3Model.js'
import { Section, Tip, useSeen, useWidth } from './c3Ui.jsx'

const MARKET_KEY = 'careernova-c3-market'
let cache = null

function savedMarket() {
  try { return localStorage.getItem(MARKET_KEY) || 'sri_lanka' } catch { return 'sri_lanka' }
}

export function MarketFitSection({ candidateId }) {
  const [ref, seen] = useSeen(0.1)
  const [market, setMarket] = useState(savedMarket)
  const [state, setState] = useState({ loading: false, data: cache?.candidate_id === candidateId ? cache : null, error: null })

  function load() {
    setState(prev => ({ ...prev, loading: true, error: null }))
    getMarketFit(API_BASE_URL, savedSession())
      .then(data => { cache = data; setState({ loading: false, data, error: null }) })
      .catch(err => setState(prev => ({ loading: false, data: prev.data, error: describeCareerError(err, API_BASE_URL) })))
  }
  useEffect(() => { if (seen && !state.data && !state.loading) load() }, [seen]) // eslint-disable-line react-hooks/exhaustive-deps

  function choose(key) {
    setMarket(key)
    try { localStorage.setItem(MARKET_KEY, key) } catch { /* not remembered */ }
  }

  const d = state.data
  const info = d?.markets.find(m => m.market === market)
  return <Section id="c3-market" className="c3-card c3-full c3-market">
    <div ref={ref}>
      <div className="c3-card-head">
        <div>
          <h3>Fit vs market demand</h3>
          <p className="c3-card-sub">How well each career fits you, next to how many jobs are open for it right now. Two separate measures, never combined.</p>
        </div>
        {d && <div className="c3-market-tabs" role="tablist" aria-label="Job market">
          {d.markets.map(m => <button key={m.market} type="button" role="tab" aria-selected={market === m.market}
            className={market === m.market ? 'is-on' : ''} onClick={() => choose(m.market)}>{m.label}</button>)}
        </div>}
      </div>

      {state.loading && !d && <p className="c3-whynot-loading"><Spinner /> Reading live job-market data…</p>}
      {state.error && <div className="c3-error" role="alert"><span>Market data unavailable: {state.error}</span>
        <button type="button" className="c3-whynot-retry" onClick={load}>Try again</button></div>}
      {d && info && (info.status === 'ready'
        ? <MarketTable key={market} d={d} market={market} info={info} />
        : <p className="c3-note" role="status">{info.status === 'collecting'
            ? 'Job-market data is being collected for the first time. This takes a few minutes; try again shortly.'
            : 'Job-market data is not available yet for this market.'}</p>)}
    </div>
  </Section>
}

function MarketTable({ d, market, info }) {
  const [ref, seen] = useSeen(0.15)
  const rows = d.jobs.map(job => ({ ...job, m: job.demand[market] }))
  const axis = salaryAxis(rows.map(r => r.m?.salary))
  const maxListings = Math.max(...rows.map(r => r.m?.active_listings || 0), 1)
  const tracked = rows.filter(r => r.m).length
  return <div ref={ref} className={`c3-market-body ${seen ? 'is-in' : ''}`}>
    <FitDemandChart d={d} market={market} label={info.label} />
    <div className="c3-market-head" aria-hidden="true">
      <span>Career</span><span>Fit (model)</span><span>Open listings</span><span>Salary range (p25–p75, median)</span>
    </div>
    <ul className="c3-market-rows">
      {rows.map((row, index) => <li key={row.job} className="c3-market-row" style={{ '--i': index }}>
        <div className="c3-market-job">
          <span className="c3-whynot-rank">#{row.ranking}</span>
          <div><strong>{row.job}</strong>
            {row.market_career ? <span className="c3-market-family">Job boards: {row.market_career}</span>
              : <span className="c3-market-family is-none">Not tracked on job boards</span>}</div>
        </div>

        <div className="c3-market-fit">
          <span className="c3-market-meter fit" aria-hidden="true"><i style={{ '--w': row.fit_score / 100 }} /></span>
          <span className="c3-market-num">{row.fit_score.toFixed(2)}</span>
        </div>

        {row.m ? <div className="c3-market-demand">
          <span className="c3-market-meter demand" aria-hidden="true"><i style={{ '--w': row.m.active_listings / maxListings }} /></span>
          <Tip text={`Rank ${row.m.demand_rank ?? '—'} of ${row.m.tracked_careers} tracked careers · ${row.m.share_pct}% of tracked listings · ${row.m.new_postings_7d} new in the last 7 days${row.m.growth?.pct != null ? ` · ${row.m.growth.pct > 0 ? '+' : ''}${row.m.growth.pct}% week on week` : ''}`}>
            <span className="c3-market-num">{row.m.active_listings}</span>
          </Tip>
          <span className={`c3-demand ${row.m.demand_level}`}>{DEMAND_TEXT[row.m.demand_level]}</span>
        </div> : <div className="c3-market-demand is-none"><span>No market data</span></div>}

        <Salary s={row.m?.salary} axis={axis} min={d.min_salary_sample} tracked={Boolean(row.m)} fx={d.exchange_rate} />
      </li>)}
    </ul>
    {axis && <div className="c3-market-axis" aria-hidden="true"><span>{money(axis.min)}</span><span>{money(axis.max)}</span></div>}
    <p className="c3-note">
      {info.label}: {info.tracked_careers} tracked tech career families{info.snapshot_date ? `, snapshot ${info.snapshot_date}` : ''}.
      {tracked < rows.length ? ` ${rows.length - tracked} of your matches are outside the tracked tech families, so they have no market data.` : ''}
      {market === 'sri_lanka' ? ' Sri Lanka means remote roles open to candidates in Sri Lanka; no source lists on-site Sri Lankan vacancies.' : ''}
      {' '}{d.salary_basis}
      {d.exchange_rate
        ? <> Rupee amounts use today's rate, 1 USD = Rs {d.exchange_rate.usd_to_lkr.toFixed(2)} ({d.exchange_rate.source}{d.exchange_rate.as_of ? `, ${d.exchange_rate.as_of}` : ''}); they convert foreign remote-job pay and are not Sri Lankan local salaries.</>
        : ' Rupee amounts are hidden because the current exchange rate could not be loaded.'}
      {' '}{d.meaning} <Link to="/" className="c3-market-link">Open Market Pulse <Icon name="arrow" size={13} /></Link>
    </p>
  </div>
}

const LEVEL_COLORS = { high: '#10B981', medium: '#F59E0B', low: '#94A3B8', none: '#94A3B8' }

// Where each recommended career sits: how well it fits you (left to right) and how many jobs are
// open for it (bottom to top). Numbers in the bubbles match the ranks in the list below.
function FitDemandChart({ d, market, label }) {
  const [ref, seen] = useSeen(0.3)
  const [box, W] = useWidth()
  const chart = fitDemandChart(d.jobs, market)
  if (!chart || chart.points.length < 2) return null
  const H = 260, L = 56, R = 18, T = 16, B = 44, pw = W - L - R, ph = H - T - B
  const px = x => L + x * pw, py = y => T + (1 - y) * ph
  // Careers on the same spot (same job-board family and almost the same fit) are drawn side by side.
  const placed = []
  for (const point of [...chart.points].sort((a, b) => a.x - b.x)) {
    let cx = px(point.x)
    const cy = py(point.y)
    while (placed.some(other => Math.abs(other.cx - cx) < 30 && Math.abs(other.cy - cy) < 30)) cx += 30
    placed.push({ ...point, cx: Math.min(cx, W - R - 14), cy })
  }
  const yTicks = [0, Math.round(chart.maxListings / 4), chart.maxListings].filter((v, i, all) => all.indexOf(v) === i)
  const xTicks = [chart.axis.lo, (chart.axis.lo + chart.axis.hi) / 2, chart.axis.hi]
  return <figure ref={ref} className={`c3-fd ${seen ? 'is-in' : ''}`}>
    <figcaption><strong>Your top careers on one map</strong><span>Right = better fit for you · Up = more open jobs ({label}) · Best spot: top right</span></figcaption>
    <div ref={box} className="c3-chart-box"><svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} role="img" aria-label={placed.map(p => `#${p.ranking} ${p.job}: fit ${p.fit.toFixed(1)}, ${p.listings} open jobs`).join('; ')}>
      <rect x={px(0.5)} y={T} width={pw / 2} height={ph / 2} className="c3-fd-best" rx="8" />
      <text x={px(1) - 8} y={T + 16} textAnchor="end" className="c3-fd-zone">Good fit, many jobs</text>
      <line x1={px(0.5)} y1={T} x2={px(0.5)} y2={T + ph} className="c3-fd-mid" />
      <line x1={L} y1={py(0.5)} x2={L + pw} y2={py(0.5)} className="c3-fd-mid" />
      <line x1={L} y1={T + ph} x2={L + pw} y2={T + ph} className="c3-fd-axis" />
      <line x1={L} y1={T} x2={L} y2={T + ph} className="c3-fd-axis" />
      {yTicks.map(v => <text key={`y${v}`} x={L - 8} y={py(Math.sqrt(v) / Math.sqrt(chart.maxListings)) + 4} textAnchor="end" className="c3-fd-tick">{v}</text>)}
      {xTicks.map((v, i) => <text key={`x${i}`} x={px(chart.axis.position(v) / 100)} y={T + ph + 16} textAnchor="middle" className="c3-fd-tick">{v.toFixed(1)}</text>)}
      <text x={L + pw / 2} y={H - 4} textAnchor="middle" className="c3-fd-title">Fit score (zoomed to your top careers) →</text>
      <text x={14} y={T + ph / 2} textAnchor="middle" transform={`rotate(-90 14 ${T + ph / 2})`} className="c3-fd-title">Open jobs →</text>
      {placed.map((p, i) => <g key={p.ranking} className="c3-fd-point" style={{ '--i': i }}>
        <title>{`#${p.ranking} ${p.job}: fit ${p.fit.toFixed(2)}, ${p.listings} open jobs`}</title>
        <circle cx={p.cx} cy={p.cy} r="14" fill={LEVEL_COLORS[p.level] || LEVEL_COLORS.none} />
        <text x={p.cx} y={p.cy + 4} textAnchor="middle" className="c3-fd-num">{p.ranking}</text>
      </g>)}
    </svg></div>
    <p className="c3-fd-key" aria-hidden="true"><span><i style={{ background: LEVEL_COLORS.high }} />High demand</span>
      <span><i style={{ background: LEVEL_COLORS.medium }} />Medium demand</span><span><i style={{ background: LEVEL_COLORS.low }} />Low demand</span></p>
  </figure>
}

function Salary({ s, axis, min, tracked, fx }) {
  if (!tracked) return <div className="c3-market-salary is-none"><span>—</span></div>
  if (!s) return <div className="c3-market-salary is-none"><span>No salaries disclosed</span></div>
  if (s.median == null || !axis) return <div className="c3-market-salary is-none"><span>Not enough salaries ({s.sample_size} of {min} needed)</span></div>
  const left = axis.position(s.p25), right = axis.position(s.p75), mid = axis.position(s.median)
  const r = fx?.usd_to_lkr
  const lkr = usd => rupees(usd, r)
  const tip = `25th percentile ${money(s.p25)} · median ${money(s.median)} · 75th percentile ${money(s.p75)} · ${s.sample_size} disclosed salaries`
    + (r ? ` · In rupees: ${lkr(s.p25)} – ${lkr(s.p75)} a year (1 USD = Rs ${r.toFixed(2)})` : '')
  return <div className="c3-market-salary">
    <Tip text={tip} className="c3-salary-track">
      <i className="c3-salary-range" style={{ left: `${left}%`, width: `${right - left}%` }} />
      <b className="c3-salary-median" style={{ left: `${mid}%` }} />
    </Tip>
    <span className="c3-salary-values">
      <span className="c3-market-num">{money(s.median)}<span className="c3-market-n"> n={s.sample_size}</span></span>
      {r && <span className="c3-salary-lkr">{lkr(s.median)}/yr · {lkr(s.median / 12)}/mo</span>}
    </span>
  </div>
}
