// Fit vs market demand. Fit (model) and demand (Market Pulse job-board listings) are shown side by
// side and never merged. Every number comes from /api/career/market-fit; nothing is estimated here.
import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import Icon from '../../components/Icon.jsx'
import { Spinner } from '../../components/loading/index.js'
import { API_BASE_URL } from '../../api/client.js'
import { savedSession } from '../component01/skillApi.js'
import { describeCareerError, getMarketFit } from './careerApi.js'
import { DEMAND_TEXT, money, rupees, salaryAxis } from './c3Model.js'
import { Section, Tip, useSeen } from './c3Ui.jsx'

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
