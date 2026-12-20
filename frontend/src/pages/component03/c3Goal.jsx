// Dream-career goal mode and the explanation-quality card. Every number comes from
// /api/career/goal and /api/career/explanation-quality (re-runs of the saved model).
// The words come from src/content/component03Text.js; numbers use one decimal (dec1).
import { useEffect, useRef, useState } from 'react'
import Icon from '../../components/Icon.jsx'
import { Spinner } from '../../components/loading/index.js'
import { API_BASE_URL } from '../../api/client.js'
import { savedSession } from '../component01/skillApi.js'
import { describeCareerError, getCareerGoal, getExplanationQuality } from './careerApi.js'
import { dec1, goalSeries, goalSummary, levelPhrase, linePath, toolName } from './c3Model.js'
import { Count, PanelHead, Rich, Section, Tip, useSeen, useWidth } from './c3Ui.jsx'
import { OccupationSearch, useOccupations } from './c3WhyNot.jsx'
import { GOAL, LABELS, QUALITY } from '../../content/component03Text.js'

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
      <PanelHead title={GOAL.title} method={GOAL.method} shows={GOAL.shows} read={GOAL.read} />
      <span className="c3-whynot-badge"><Icon name="roadmap" size={14} /> {GOAL.badge}</span>
    </div>
    <div className="c3-whynot-picker">
      <OccupationSearch occupations={occupations} exclude={[]} onPick={plan} label={GOAL.search} />
      {ideas.length > 0 && <div className="c3-whynot-picks" role="group" aria-label={GOAL.ideas}>
        {ideas.map(idea => <button key={idea.code} type="button" className={`c3-whynot-pick c3-goal-pick ${selected?.code === idea.code ? 'is-on' : ''}`}
          aria-pressed={selected?.code === idea.code} onClick={() => plan(idea)}>{idea.title}</button>)}
      </div>}
    </div>
    {listError && <p className="c3-note" role="alert">{GOAL.listError} {listError}</p>}

    <div className="c3-goal-result" aria-live="polite" aria-busy={state.loading}>
      {!selected && <div className="c3-goal-empty"><span className="c3-goal-flag"><Icon name="roadmap" size={22} /></span>
        <p>{GOAL.empty(bestTitle)}</p></div>}
      {state.loading && <p className="c3-whynot-loading"><Spinner /> {GOAL.loading(selected?.title)}</p>}
      {state.error && !state.loading && <div className="c3-error" role="alert"><span>{state.error}</span>
        <button type="button" className="c3-whynot-retry" onClick={() => plan(selected)}>{LABELS.retry}</button></div>}
      {data && <GoalPlan key={data.target_code} g={data} total={occupations?.length} dim={state.loading} />}
    </div>
  </Section>
}

function GoalPlan({ g, total, dim }) {
  const [ref, seen] = useSeen(0.2)
  const verb = step => step.action === 'learn' ? GOAL.learn(toolName(step.technology)) : GOAL.raise(toolName(step.technology), levelPhrase(step.to_level))
  const climb = g.start.rank > 1 ? (g.start.rank - g.final.rank) / (g.start.rank - 1) : 1
  return <div ref={ref} className={`c3-goal-plan ${seen ? 'is-in' : ''} ${dim ? 'is-dim' : ''}`}>
    <div className="c3-goal-top">
      <div className="c3-goal-now">
        <span className="c3-versus-tag">{GOAL.today}</span>
        <strong>{g.target_job}</strong>
        <span className="c3-goal-rank">#<Count value={g.start.rank} active={seen} /><small>{total ? GOAL.of(total) : ''}</small></span>
        <span className="c3-goal-meta">{GOAL.score(dec1(g.start.score))}{g.start.gap_to_top > 0 ? GOAL.behind(dec1(g.start.gap_to_top), g.start.leader) : ''}</span>
      </div>
      <div className="c3-goal-meter" aria-hidden="true"><i style={{ '--w': climb }} /><span>{g.reaches_rank_1 ? GOAL.reaches : GOAL.climbs(g.final.rank)}</span></div>
      <div className={`c3-goal-then ${g.reaches_rank_1 ? 'is-top' : ''}`}>
        <span className="c3-versus-tag">{GOAL.after(g.steps.length)}</span>
        <span className="c3-goal-rank">#<Count value={g.final.rank} active={seen} /></span>
        <span className="c3-goal-meta">{GOAL.score(dec1(g.final.score))}</span>
      </div>
    </div>
    <p className="c3-goal-summary">{g.note || goalSummary(g)}</p>
    {g.steps.length > 0 && <GoalChart g={g} seen={seen} />}
    {g.steps.length > 0 && <ol className="c3-goal-steps">
      {g.steps.map((step, index) => <li key={`${step.technology}-${index}`} style={{ '--i': index }} className={step.reaches_rank_1 ? 'is-top' : ''}>
        <span className="c3-goal-dot">{step.reaches_rank_1 ? <Icon name="check" size={14} /> : index + 1}</span>
        <div className="c3-goal-step">
          <strong>{verb(step)}</strong>
          {step.in_demand && <span className="c3-goal-hot">{GOAL.inDemand}</span>}
          <span className="c3-goal-step-meta">
            <Tip text={GOAL.stepTip(g.target_job, dec1(step.score_gain))}>{GOAL.score(dec1(step.new_score))}</Tip>
            <span className={`c3-goal-move ${step.rank_change > 0 ? 'up' : ''}`}>#{step.new_rank}{step.rank_change > 0 ? ` ▲${step.rank_change}` : ''}</span>
            {!step.reaches_rank_1 && step.gap_to_top > 0 && <span>{GOAL.behindTop(dec1(step.gap_to_top))}</span>}
          </span>
        </div>
      </li>)}
    </ol>}
    <p className="c3-note"><Rich text={g.meaning} /></p>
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
    <figcaption><strong>{GOAL.chartTitle}</strong><span>{GOAL.chartSub}</span></figcaption>
    <div ref={box} className="c3-chart-box"><svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} role="img" aria-label={points.map((p, i) => GOAL.chartAria(i ? GOAL.step(i) : GOAL.today, dec1(p.score), p.rank)).join('; ')}>
      {[lo, (lo + hi) / 2, hi].map(v => <g key={v}><line x1={L} x2={L + pw} y1={y(v)} y2={y(v)} className="c3-gc-grid" />
        <text x={L - 8} y={y(v) + 4} textAnchor="end" className="c3-fd-tick">{Math.round(v)}</text></g>)}
      <path d={line('leader')} className="c3-gc-line leader" pathLength="1" />
      <path d={line('score')} className="c3-gc-line goal" pathLength="1" />
      {points.map((p, i) => <g key={i} className="c3-gc-dot" style={{ '--i': i }}>
        <circle cx={x(i)} cy={y(p.score)} r={p.rank === 1 ? 7 : 5} className={p.rank === 1 ? 'top' : ''} />
        <text x={x(i)} y={p.score < p.leader ? y(p.score) + 20 : y(p.score) - 12} textAnchor="middle" className="c3-gc-rank">#{p.rank}</text>
        <text x={x(i)} y={T + ph + 22} textAnchor={i === 0 ? 'start' : i === points.length - 1 ? 'end' : 'middle'} className="c3-fd-tick">{i ? GOAL.step(i) : GOAL.today}</text>
      </g>)}
    </svg></div>
    <p className="c3-fd-key" aria-hidden="true"><span><i className="c3-gc-key goal" />{g.target_job}</span><span><i className="c3-gc-key leader" />{GOAL.keyLeader}</span><span>{GOAL.keyRank}</span></p>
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
      <PanelHead title={QUALITY.title} method={QUALITY.method} shows={QUALITY.shows(q ? q.job : QUALITY.yourJob)} read={QUALITY.read} />
      {state.loading && <p className="c3-whynot-loading"><Spinner /> {QUALITY.loading}</p>}
      {state.error && <p className="c3-note" role="alert">{QUALITY.error} {state.error}</p>}
      {q && <QualityBody q={q} d={state.data} />}
    </div>
  </Section>
}

function QualityBody({ q, d }) {
  const [ref, seen] = useSeen(0.25)
  const ratio = q.deletion_drop_shap / Math.max(q.deletion_drop_random, 0.01)
  const tiles = [
    { label: QUALITY.addsUp.label, value: q.additivity_error < 0.001 ? QUALITY.addsUp.yes : QUALITY.addsUp.off(dec1(q.additivity_error)),
      sub: QUALITY.addsUp.sub, tip: QUALITY.addsUp.tip },
    { label: QUALITY.short.label, value: q.features_for_80, sub: QUALITY.short.sub(q.features), tip: QUALITY.short.tip(Math.round(q.top3_share * 100)) },
    { label: QUALITY.real.label, value: `${dec1(ratio)}×`, sub: QUALITY.real.sub,
      tip: QUALITY.real.tip(dec1(q.deletion_drop_shap), d.deletion_k, dec1(q.deletion_drop_random), Math.round(q.deletion_win_rate * 100), d.random_orders) },
    // A rank correlation: two decimals on a 0-1 scale (0.42).
    { label: QUALITY.removal.label, value: q.ablation_spearman.toFixed(2), sub: QUALITY.removal.sub, tip: QUALITY.removal.tip },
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
      <p className="c3-hint">{QUALITY.chartRead(ratio >= 5)}</p>
      <svg viewBox={`-6 -6 ${W + 12} ${H + 24}`} role="img" aria-label={QUALITY.chartAria(dec1(q.deletion_curve_shap[0]), dec1(q.deletion_curve_shap.at(-1)), dec1(q.deletion_curve_random.at(-1)))}>
        <line x1="0" y1={H} x2={W} y2={H} className="c3-quality-axis" />
        <path d={linePath(q.deletion_curve_random, W, H, lo, hi)} className="c3-quality-line random" pathLength="1" />
        <path d={linePath(q.deletion_curve_shap, W, H, lo, hi)} className="c3-quality-line shap" pathLength="1" />
        <text x="0" y={H + 16} className="c3-quality-tick">{QUALITY.removed(0)}</text>
        <text x={W} y={H + 16} textAnchor="end" className="c3-quality-tick">{QUALITY.removed(q.deletion_curve_shap.length - 1)}</text>
      </svg>
      <figcaption><span className="shap">{QUALITY.ours}</span><span className="random">{QUALITY.random(d.random_orders)}</span></figcaption>
    </figure>
    <p className="c3-note"><Rich text={`${d.meaning}${QUALITY.reference(d.reference)}`} /></p>
  </div>
}
