// Dream-career goal mode and the explanation-quality card. Every number comes from
// /api/career/goal and /api/career/explanation-quality (re-runs of the saved model).
import { useEffect, useRef, useState } from 'react'
import Icon from '../../components/Icon.jsx'
import { Spinner } from '../../components/loading/index.js'
import { API_BASE_URL } from '../../api/client.js'
import { savedSession } from '../component01/skillApi.js'
import { describeCareerError, getCareerGoal, getExplanationQuality } from './careerApi.js'
import { goalSeries, goalSummary, linePath } from './c3Model.js'
import { Count, Section, Tip, useSeen, useWidth } from './c3Ui.jsx'
import { OccupationSearch, useOccupations } from './c3WhyNot.jsx'

const goalCache = new Map()
const DREAM_KEY = 'careernova-c3-dream'

function rememberedDream(candidateId) {
  try { const saved = JSON.parse(localStorage.getItem(DREAM_KEY) || 'null'); return saved?.candidateId === candidateId ? saved.option : null } catch { return null }
}
function rememberDream(candidateId, option) {
  try { localStorage.setItem(DREAM_KEY, JSON.stringify({ candidateId, option })) } catch { /* storage unavailable: not remembered */ }
}

// ---------- Dream career ----------
export function GoalSection({ bestTitle, topJobs, candidateId }) {
  const [occupations, listError] = useOccupations()
  const [selected, setSelected] = useState(() => rememberedDream(candidateId))
  const [state, setState] = useState({ loading: false, data: null, error: null })
  const request = useRef(0)
  const byTitle = new Map((occupations || []).map(o => [o.title, o.code]))
  const ideas = topJobs.filter(job => job.ranking > 1).map(job => ({ code: byTitle.get(job.job), title: job.job })).filter(o => o.code)

  async function plan(option) {
    if (!option) return
    setSelected(option)
    rememberDream(candidateId, option)
    const key = `${candidateId}:${option.code}`
    if (goalCache.has(key)) { setState({ loading: false, data: goalCache.get(key), error: null }); return }
    const id = ++request.current
    setState(prev => ({ loading: true, data: prev.data, error: null }))
    try {
      const data = await getCareerGoal(API_BASE_URL, savedSession(), option.code)
      goalCache.set(key, data)
      if (id === request.current) setState({ loading: false, data, error: null })
    } catch (err) {
      if (id === request.current) setState({ loading: false, data: null, error: describeCareerError(err, API_BASE_URL) })
    }
  }
  useEffect(() => { if (selected) plan(selected) }, []) // eslint-disable-line react-hooks/exhaustive-deps

  const data = state.data && selected && state.data.target_code === selected.code ? state.data : null
  return <Section id="c3-goal" className="c3-card c3-full c3-goal">
    <div className="c3-card-head">
      <div>
        <h3>Your dream career</h3>
        <p className="c3-card-sub">Choose the career you want. See how far it is from #1 for you, and the skill steps that would get it there.</p>
      </div>
      <span className="c3-whynot-badge"><Icon name="roadmap" size={14} /> Goal mode</span>
    </div>
    <div className="c3-whynot-picker">
      <OccupationSearch occupations={occupations} exclude={[]} onPick={plan} label="Search your dream career" />
      {ideas.length > 0 && <div className="c3-whynot-picks" role="group" aria-label="Or start from one of your top matches">
        {ideas.map(idea => <button key={idea.code} type="button" className={`c3-whynot-pick c3-goal-pick ${selected?.code === idea.code ? 'is-on' : ''}`}
          aria-pressed={selected?.code === idea.code} onClick={() => plan(idea)}>{idea.title}</button>)}
      </div>}
    </div>
    {listError && <p className="c3-note" role="alert">Career list unavailable: {listError}</p>}

    <div className="c3-goal-result" aria-live="polite" aria-busy={state.loading}>
      {!selected && <div className="c3-goal-empty"><span className="c3-goal-flag"><Icon name="roadmap" size={22} /></span>
        <p>Search any of the careers above, for example a job you have always wanted. {bestTitle} stays your best match until a plan changes that.</p></div>}
      {state.loading && <p className="c3-whynot-loading"><Spinner /> Planning a route to {selected?.title}…</p>}
      {state.error && !state.loading && <div className="c3-error" role="alert"><span>{state.error}</span>
        <button type="button" className="c3-whynot-retry" onClick={() => plan(selected)}>Try again</button></div>}
      {data && <GoalPlan key={data.target_code} g={data} total={occupations?.length} dim={state.loading} />}
    </div>
  </Section>
}

function GoalPlan({ g, total, dim }) {
  const [ref, seen] = useSeen(0.2)
  const verb = step => step.action === 'learn' ? `Learn ${step.technology}` : `Raise ${step.technology} to level ${step.to_level}`
  const climb = g.start.rank > 1 ? (g.start.rank - g.final.rank) / (g.start.rank - 1) : 1
  return <div ref={ref} className={`c3-goal-plan ${seen ? 'is-in' : ''} ${dim ? 'is-dim' : ''}`}>
    <div className="c3-goal-top">
      <div className="c3-goal-now">
        <span className="c3-versus-tag">Today</span>
        <strong>{g.target_job}</strong>
        <span className="c3-goal-rank">#<Count value={g.start.rank} active={seen} /><small>{total ? ` of ${total}` : ''}</small></span>
        <span className="c3-goal-meta">{g.start.score.toFixed(2)} pts{g.start.gap_to_top > 0 ? ` · ${g.start.gap_to_top.toFixed(2)} behind ${g.start.leader}` : ''}</span>
      </div>
      <div className="c3-goal-meter" aria-hidden="true"><i style={{ '--w': climb }} /><span>{g.reaches_rank_1 ? 'Reaches #1' : `Climbs to #${g.final.rank}`}</span></div>
      <div className={`c3-goal-then ${g.reaches_rank_1 ? 'is-top' : ''}`}>
        <span className="c3-versus-tag">After {g.steps.length} {g.steps.length === 1 ? 'step' : 'steps'}</span>
        <span className="c3-goal-rank">#<Count value={g.final.rank} active={seen} /></span>
        <span className="c3-goal-meta">{g.final.score.toFixed(2)} pts</span>
      </div>
    </div>
    <p className="c3-goal-summary">{g.note || goalSummary(g)}</p>
    {g.steps.length > 0 && <GoalChart g={g} seen={seen} />}
    {g.steps.length > 0 && <ol className="c3-goal-steps">
      {g.steps.map((step, index) => <li key={`${step.technology}-${index}`} style={{ '--i': index }} className={step.reaches_rank_1 ? 'is-top' : ''}>
        <span className="c3-goal-dot">{step.reaches_rank_1 ? <Icon name="check" size={14} /> : index + 1}</span>
        <div className="c3-goal-step">
          <strong>{verb(step)}</strong>
          {step.in_demand && <span className="c3-goal-hot">In demand</span>}
          <span className="c3-goal-step-meta">
            <Tip text={`Score for ${g.target_job} after this step (+${step.score_gain.toFixed(2)})`}>{step.new_score.toFixed(2)} pts</Tip>
            <span className={`c3-goal-move ${step.rank_change > 0 ? 'up' : ''}`}>#{step.new_rank}{step.rank_change > 0 ? ` ▲${step.rank_change}` : ''}</span>
            {!step.reaches_rank_1 && step.gap_to_top > 0 && <span>{step.gap_to_top.toFixed(2)} behind #1</span>}
          </span>
        </div>
      </li>)}
    </ol>}
    <p className="c3-note">{g.meaning}</p>
  </div>
}

// Closing the gap: the dream career's score (solid) and the score of the career ranked #1
// (dashed) today and after each step. The dream career reaches #1 where the lines meet.
function GoalChart({ g, seen }) {
  const points = goalSeries(g)
  const [box, W] = useWidth()
  const H = 230, L = 44, R = 26, T = 24, B = 40, pw = W - L - R, ph = H - T - B
  const values = points.flatMap(p => [p.score, p.leader])
  const lo = Math.max(0, Math.floor(Math.min(...values) - 2)), hi = Math.ceil(Math.max(...values) + 2)
  const x = i => L + (i / (points.length - 1)) * pw
  const y = v => T + (1 - (v - lo) / Math.max(hi - lo, 1)) * ph
  const line = key => points.map((p, i) => `${i ? 'L' : 'M'}${x(i).toFixed(1)},${y(p[key]).toFixed(1)}`).join(' ')
  return <figure className={`c3-gc ${seen ? 'is-in' : ''}`}>
    <figcaption><strong>Closing the gap</strong><span>Your dream career's score after each step, against the career ranked #1</span></figcaption>
    <div ref={box} className="c3-chart-box"><svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} role="img" aria-label={points.map((p, i) => `${i ? `Step ${i}` : 'Today'}: ${p.score.toFixed(1)} points, rank ${p.rank}`).join('; ')}>
      {[lo, (lo + hi) / 2, hi].map(v => <g key={v}><line x1={L} x2={L + pw} y1={y(v)} y2={y(v)} className="c3-gc-grid" />
        <text x={L - 8} y={y(v) + 4} textAnchor="end" className="c3-fd-tick">{Math.round(v)}</text></g>)}
      <path d={line('leader')} className="c3-gc-line leader" pathLength="1" />
      <path d={line('score')} className="c3-gc-line goal" pathLength="1" />
      {points.map((p, i) => <g key={i} className="c3-gc-dot" style={{ '--i': i }}>
        <circle cx={x(i)} cy={y(p.score)} r={p.rank === 1 ? 7 : 5} className={p.rank === 1 ? 'top' : ''} />
        <text x={x(i)} y={p.score < p.leader ? y(p.score) + 20 : y(p.score) - 12} textAnchor="middle" className="c3-gc-rank">#{p.rank}</text>
        <text x={x(i)} y={T + ph + 22} textAnchor={i === 0 ? 'start' : i === points.length - 1 ? 'end' : 'middle'} className="c3-fd-tick">{i ? `Step ${i}` : 'Today'}</text>
      </g>)}
    </svg></div>
    <p className="c3-fd-key" aria-hidden="true"><span><i className="c3-gc-key goal" />{g.target_job}</span><span><i className="c3-gc-key leader" />Career ranked #1</span><span>#number = rank among all careers</span></p>
  </figure>
}

// ---------- Explanation quality ----------
let qualityCache = null
export function QualitySection({ candidateId }) {
  const [ref, seen] = useSeen(0.15)
  const [state, setState] = useState({ loading: false, data: qualityCache?.candidate_id === candidateId ? qualityCache : null, error: null })
  useEffect(() => {
    if (!seen || state.data || state.loading) return
    setState(prev => ({ ...prev, loading: true }))
    getExplanationQuality(API_BASE_URL, savedSession())
      .then(data => { qualityCache = data; setState({ loading: false, data, error: null }) })
      .catch(err => setState({ loading: false, data: null, error: describeCareerError(err, API_BASE_URL) }))
  }, [seen]) // eslint-disable-line react-hooks/exhaustive-deps
  const q = state.data?.best
  return <Section id="c3-quality" className="c3-card c3-full c3-quality">
    <div ref={ref}>
      <h3>How trustworthy is this explanation?</h3>
      <p className="c3-card-sub">Four automatic checks that the reasons shown for {q ? q.job : 'your best match'} really match how the score was calculated. Hover a tile for details.</p>
      {state.loading && <p className="c3-whynot-loading"><Spinner /> Testing the explanation…</p>}
      {state.error && <p className="c3-note" role="alert">Quality checks unavailable: {state.error}</p>}
      {q && <QualityBody q={q} d={state.data} />}
    </div>
  </Section>
}

function QualityBody({ q, d }) {
  const [ref, seen] = useSeen(0.25)
  const tiles = [
    { label: 'Adds up exactly', value: q.additivity_error < 0.001 ? 'Yes' : q.additivity_error.toFixed(3), sub: 'the points add up to the score',
      tip: 'Baseline plus all SHAP points equals the model score. Measured, not assumed.' },
    { label: 'Short and clear', value: `${q.features_for_80} of ${q.features}`, sub: 'reasons explain 80% of the score',
      tip: `The top 3 factors carry ${Math.round(q.top3_share * 100)}% of the explanation, so a short list is enough.` },
    { label: 'Shows the real reasons', value: `${(q.deletion_drop_shap / Math.max(q.deletion_drop_random, 0.01)).toFixed(1)}×`, sub: 'bigger effect than random reasons',
      tip: `Removing the factors SHAP ranks highest drops the score by ${q.deletion_drop_shap.toFixed(1)} pts on average over ${d.deletion_k} removals; random removals drop it ${q.deletion_drop_random.toFixed(1)} pts. Beats ${Math.round(q.deletion_win_rate * 100)}% of ${d.random_orders} random orders.` },
    { label: 'Passes the removal test', value: q.ablation_spearman.toFixed(2), sub: 'agreement, 1 = perfect',
      tip: 'Rank agreement between SHAP points and the score change when one factor alone is removed.' },
  ]
  const all = [...q.deletion_curve_shap, ...q.deletion_curve_random]
  const lo = Math.min(...all), hi = Math.max(...all)
  const W = 320, H = 120
  return <div ref={ref} className={`c3-quality-body ${seen ? 'is-in' : ''}`}>
    <ul className="c3-quality-tiles">{tiles.map((tile, index) => <li key={tile.label} style={{ '--i': index }}>
      <Tip text={tile.tip} className="c3-quality-tile"><span className="c3-quality-label">{tile.label}</span>
        <strong>{tile.value}</strong><span className="c3-quality-sub">{tile.sub}</span></Tip>
    </li>)}</ul>
    <figure className="c3-quality-chart">
      <svg viewBox={`-6 -6 ${W + 12} ${H + 24}`} role="img" aria-label={`Deletion test: removing SHAP's top factors drops the score from ${q.deletion_curve_shap[0].toFixed(1)} to ${q.deletion_curve_shap.at(-1).toFixed(1)}; random removal ends at ${q.deletion_curve_random.at(-1).toFixed(1)}.`}>
        <line x1="0" y1={H} x2={W} y2={H} className="c3-quality-axis" />
        <path d={linePath(q.deletion_curve_random, W, H, lo, hi)} className="c3-quality-line random" pathLength="1" />
        <path d={linePath(q.deletion_curve_shap, W, H, lo, hi)} className="c3-quality-line shap" pathLength="1" />
        <text x="0" y={H + 16} className="c3-quality-tick">0 removed</text>
        <text x={W} y={H + 16} textAnchor="end" className="c3-quality-tick">{q.deletion_curve_shap.length - 1} removed</text>
      </svg>
      <figcaption><span className="shap">SHAP order</span><span className="random">Random order (mean of {d.random_orders})</span></figcaption>
    </figure>
    <p className="c3-note">{d.meaning} Reference value for a removed factor: {d.reference}.</p>
  </div>
}
