// Personality XAI (new): how the student's Big Five traits (Component 2) earned points in each
// career score (Component 03), explained twice - exact SHAP and LIME - with their agreement,
// a waterfall, a careers x traits heat map, the trait -> soft-skill flow and what-if sliders.
// Every number comes from POST /api/career/personality-xai.
import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import Icon from '../../components/Icon.jsx'
import { Spinner } from '../../components/loading/index.js'
import { API_BASE_URL } from '../../api/client.js'
import { savedSession } from '../component01/skillApi.js'
import { describeCareerError, getPersonalityXai } from './careerApi.js'
import { Section, Tip, useSeen } from './c3Ui.jsx'

const COLORS = { OPN: '#8B5CF6', CON: '#0EA5E9', EXT: '#F59E0B', AGR: '#10B981', NEU: '#F43F5E' }
const fmt = v => `${v >= 0 ? '+' : '−'}${Math.abs(v).toFixed(2)}`

export function PersonalityXaiSection({ ownPersonality, skipped }) {
  const [ref, seen] = useSeen(0.1)
  const [state, setState] = useState({ loading: false, data: null, error: null })
  const [job, setJob] = useState(0)
  useEffect(() => {
    if (!seen || !ownPersonality || state.data || state.loading) return
    setState(s => ({ ...s, loading: true }))
    getPersonalityXai(API_BASE_URL, savedSession())
      .then(data => setState({ loading: false, data, error: null }))
      .catch(err => setState({ loading: false, data: null, error: describeCareerError(err, API_BASE_URL) }))
  }, [seen, ownPersonality]) // eslint-disable-line react-hooks/exhaustive-deps
  const d = state.data
  const j = d?.jobs[job]
  return <Section id="c3-personality" className="c3-card c3-full c3-pxai">
    <div ref={ref}>
      <div className="c3-card-head">
        <div><h3>How your personality shaped your matches</h3>
          <p className="c3-card-sub">How many points your five personality traits added to each career score. Two explanation methods (SHAP and LIME) are shown side by side; when they agree, you can trust the result more.</p></div>
        <span className="c3-whynot-badge"><Icon name="personality" size={14} /> SHAP + LIME</span>
      </div>
      {!ownPersonality && <div className="c3-pxai-teaser" aria-hidden="true">
        {Object.entries({ OPN: 'Openness', CON: 'Conscientiousness', EXT: 'Extraversion', AGR: 'Agreeableness', NEU: 'Neuroticism' }).map(([code, name]) =>
          <div key={code}><span><i style={{ background: COLORS[code] }} />{name}</span><span className="c3-pxai-teaser-track"><em>?</em></span></div>)}
        <p>Your five traits and the points they add will appear here</p>
      </div>}
      {!ownPersonality && <div className="c3-goal-empty"><span className="c3-goal-flag"><Icon name="personality" size={22} /></span>
        <p>{skipped ? 'You skipped Personality analysis, so your matches use your CV only.' : 'These matches use a sample personality profile.'}{' '}
          <Link to="/component02" state={{ fromCv: true }} className="c3-market-link">Complete Personality analysis <Icon name="arrow" size={13} /></Link> to see how your own traits shape each career.</p></div>}
      {ownPersonality && state.loading && <p className="c3-whynot-loading"><Spinner /> Computing exact SHAP values and LIME surrogates…</p>}
      {state.error && <p className="c3-note" role="alert">{state.error}</p>}
      {d && j && <>
        <div className="c3-whynot-picks" role="tablist" aria-label="Career to explain">
          {d.jobs.map((item, i) => <button key={item.code} type="button" role="tab" aria-selected={job === i}
            className={`c3-whynot-pick ${job === i ? 'is-on' : ''}`} onClick={() => setJob(i)}><span className="c3-whynot-rank">#{item.ranking}</span>{item.job}</button>)}
        </div>
        <Waterfall j={j} />
        <div className="c3-pxai-grid">
          <ShapVsLime j={j} />
          <Agreement j={j} />
        </div>
        <div className="c3-pxai-grid">
          <CareerHeatmap d={d} active={job} onPick={setJob} />
          {d.soft_flow && <SoftFlow flow={d.soft_flow} job={d.jobs[0].job} />}
        </div>
        <WhatIf base={d} />
        <details className="c3-pxai-method"><summary>How this is calculated</summary>
          <p><strong>SHAP:</strong> {d.method.shap}</p><p><strong>LIME:</strong> {d.method.lime}</p>
          <p><strong>Reference:</strong> {d.method.reference}</p><p><strong>Trait → soft skill flow:</strong> {d.method.flow}</p>
          <p>{d.meaning}</p></details>
      </>}
    </div>
  </Section>
}

// Reference score + each trait's SHAP points = your score (exact).
function Waterfall({ j }) {
  const [ref, seen] = useSeen(0.3)
  const parts = j.traits.filter(t => t.shap > 0)
  // Grid columns sized by points: reference first, then each trait's SHAP points (they add up to the score).
  const columns = [Math.max(j.reference_score, 0.01), ...parts.map(t => t.shap)].map(v => `${v}fr`).join(' ')
  return <div ref={ref} className={`c3-pxai-waterfall ${seen ? 'is-in' : ''}`}>
    <p className="c3-pxai-headline">Your personality earned <strong>{fmt(j.personality_effect)} points</strong> of {j.job}'s score of <strong>{j.score.toFixed(2)}</strong>.</p>
    <div className="c3-pxai-stack" style={{ gridTemplateColumns: columns }} role="img" aria-label={`Reference ${j.reference_score.toFixed(2)} plus ${j.traits.map(t => `${t.name} ${fmt(t.shap)}`).join(', ')} equals ${j.score.toFixed(2)}`}>
      <span className="c3-pxai-seg ref"><small>Reference {j.reference_score.toFixed(1)}</small></span>
      {parts.map((t, i) => <Tip key={t.trait} text={`${t.name}: ${fmt(t.shap)} points (SHAP)`} className="c3-pxai-seg"
        ><i style={{ '--c': COLORS[t.trait], '--i': i }} /></Tip>)}
    </div>
    <ul className="c3-pxai-legend">{j.traits.map(t => <li key={t.trait}><i style={{ background: COLORS[t.trait] }} />{t.name} <b>{fmt(t.shap)}</b></li>)}</ul>
  </div>
}

// Grouped bars: SHAP (solid) and LIME (outlined, with its run-to-run spread) per trait.
function ShapVsLime({ j }) {
  const [ref, seen] = useSeen(0.3)
  const max = Math.max(...j.traits.flatMap(t => [Math.abs(t.shap), Math.abs(t.lime) + t.lime_sd]), 0.01)
  return <div ref={ref} className={`c3-pxai-panel ${seen ? 'is-in' : ''}`}>
    <h4>Points per trait: SHAP and LIME</h4>
    <ul className="c3-pxai-bars">{j.traits.map((t, i) => <li key={t.trait} style={{ '--i': i }}>
      <span className="c3-pxai-trait"><i style={{ background: COLORS[t.trait] }} />{t.name}<small>{Math.round(t.value * 100)}%</small></span>
      <span className="c3-pxai-pair">
        <Tip text={`SHAP (exact): ${fmt(t.shap)} points`} className="c3-pxai-bar shap"><i style={{ '--w': Math.abs(t.shap) / max, '--c': COLORS[t.trait] }} /><b>{fmt(t.shap)}</b></Tip>
        <Tip text={`LIME: ${fmt(t.lime)} ± ${t.lime_sd.toFixed(2)} points across seeds`} className="c3-pxai-bar lime"><i style={{ '--w': Math.abs(t.lime) / max, '--c': COLORS[t.trait] }} /><b>{fmt(t.lime)}</b></Tip>
      </span>
    </li>)}</ul>
    <p className="c3-pxai-key"><span className="shap" /> SHAP (exact) <span className="lime" /> LIME (surrogate)</p>
  </div>
}

function Agreement({ j }) {
  const a = j.agreement
  const tiles = [
    ['Same order', a.spearman.toFixed(2), 'Do both methods put the traits in the same order? 1 = exactly the same order (Spearman correlation)'],
    ['Same direction', `${Math.round(a.sign_agreement * 100)}%`, 'Traits where SHAP and LIME agree on + or −'],
    ['Mean difference', `${a.mean_abs_difference.toFixed(2)} pts`, 'Average gap between the two methods per trait'],
    ['LIME fit', `${Math.round(a.lime_r2 * 100)}%`, 'How well LIME\'s simple model copies the real model near you (R²). Higher is better.'],
  ]
  return <div className="c3-pxai-panel">
    <h4>Do the two methods agree?</h4>
    <ul className="c3-quality-tiles">{tiles.map(([label, value, tip], i) => <li key={label} style={{ '--i': i }}>
      <Tip text={tip} className="c3-quality-tile"><span className="c3-quality-label">{label}</span><strong>{value}</strong></Tip></li>)}</ul>
    <p className="c3-note">SHAP is exact and adds up to the score. LIME fits a simple linear model, so it can underestimate traits that work together; agreement in ranking shows both explanations tell the same story.</p>
  </div>
}

// Careers x traits: SHAP points, darker = more points. Click a column to explain that career.
function CareerHeatmap({ d, active, onPick }) {
  const max = Math.max(...d.jobs.flatMap(j => j.traits.map(t => Math.abs(t.shap))), 0.01)
  return <div className="c3-pxai-panel">
    <h4>Which careers suit your personality most</h4>
    <div className="c3-heat" style={{ '--cols': d.jobs.length }} role="table" aria-label="SHAP points per trait and career">
      <span role="columnheader" />
      {d.jobs.map((j, i) => <button key={j.code} type="button" role="columnheader" className={`c3-heat-col ${active === i ? 'is-on' : ''}`} onClick={() => onPick(i)} title={j.job}>#{j.ranking}</button>)}
      {d.traits.map(t => <div key={t.trait} role="row" className="c3-heat-row">
        <span role="rowheader" className="c3-heat-label"><i style={{ background: COLORS[t.trait] }} />{t.name}</span>
        {d.jobs.map((j, i) => { const v = j.traits.find(x => x.trait === t.trait).shap
          return <Tip key={j.code} text={`${j.job} · ${t.name}: ${fmt(v)} points`} className={`c3-heat-cell ${active === i ? 'is-on' : ''}`}>
            <i style={{ '--a': Math.abs(v) / max, '--c': COLORS[t.trait] }} /><b>{v.toFixed(1)}</b></Tip> })}
      </div>)}
      <div role="row" className="c3-heat-row c3-heat-total"><span role="rowheader" className="c3-heat-label">Total</span>
        {d.jobs.map(j => <b key={j.code} className="c3-heat-sum">{fmt(j.personality_effect)}</b>)}</div>
    </div>
  </div>
}

// Model SHAP of each soft skill, split onto the traits that build it (top skills only).
function SoftFlow({ flow, job }) {
  const rows = [...flow].sort((a, b) => Math.abs(b.shap) - Math.abs(a.shap)).slice(0, 8)
  const max = Math.max(...rows.map(r => Math.abs(r.shap)), 0.01)
  return <div className="c3-pxai-panel">
    <h4>From traits to soft skills ({job})</h4>
    <ul className="c3-flow-rows">{rows.map((r, i) => <li key={r.skill} style={{ '--i': i }}>
      <span className="c3-flow-skill">{r.skill}</span>
      <span className="c3-flow-bar" style={{ '--w': Math.abs(r.shap) / max }}>
        {Object.entries(r.by_trait).filter(([, v]) => Math.abs(v) > 0.0005).map(([t, v]) =>
          <span key={t} className="c3-flow-part" title={`${t}: ${fmt(v)} of ${r.skill}'s ${fmt(r.shap)} SHAP points`}
            style={{ flexGrow: Math.abs(v), background: COLORS[t] }} />)}
      </span>
      <b className="c3-market-num">{fmt(r.shap)}</b>
    </li>)}</ul>
    <p className="c3-note">The model's own SHAP value for each soft skill, split onto the traits in proportion to how each skill is estimated from them.</p>
  </div>
}

// Move the traits and re-run SHAP + LIME on the same careers.
function WhatIf({ base }) {
  const own = Object.fromEntries(base.traits.map(t => [t.trait, t.own]))
  const [traits, setTraits] = useState(own)
  const [state, setState] = useState({ loading: false, data: null, error: null })
  const id = useRef(0)
  const changed = base.traits.some(t => Math.abs(traits[t.trait] - t.own) > 1e-6)
  useEffect(() => {
    if (!changed) { setState({ loading: false, data: null, error: null }); return undefined }
    const mine = ++id.current
    const timer = setTimeout(() => {
      setState(s => ({ ...s, loading: true }))
      getPersonalityXai(API_BASE_URL, savedSession(), traits)
        .then(data => { if (mine === id.current) setState({ loading: false, data, error: null }) })
        .catch(err => { if (mine === id.current) setState({ loading: false, data: null, error: describeCareerError(err, API_BASE_URL) }) })
    }, 400)
    return () => clearTimeout(timer)
  }, [JSON.stringify(traits)]) // eslint-disable-line react-hooks/exhaustive-deps
  return <details className="c3-pxai-whatif"><summary>What if my personality were different?</summary>
    <div className="c3-sandbox-grid">
      <ul className="c3-sliders">{base.traits.map(t => <li key={t.trait} className={Math.abs(traits[t.trait] - t.own) > 1e-6 ? 'is-changed' : ''}>
        <label htmlFor={`px-${t.trait}`}><i className="c3-pxai-dot" style={{ background: COLORS[t.trait] }} />{t.name}</label>
        <input id={`px-${t.trait}`} type="range" min="0" max="1" step="0.05" value={traits[t.trait]} onChange={e => setTraits(v => ({ ...v, [t.trait]: Number(e.target.value) }))} />
        <output>{Math.round(traits[t.trait] * 100)}%</output></li>)}
        {changed && <li><button type="button" className="c3-whynot-more" onClick={() => setTraits(own)}>Reset to my results</button></li>}
      </ul>
      <div>
        {!changed && <p className="c3-note">Move a trait to see how each career's score would change. Your CV skills stay the same.</p>}
        {state.loading && <p className="c3-whynot-loading"><Spinner /> Re-scoring…</p>}
        {state.error && <p className="c3-note" role="alert">{state.error}</p>}
        {state.data && <ol className="c3-sandbox-jobs">{state.data.jobs.map((j, i) => { const delta = j.score - j.score_with_own_traits
          return <li key={j.code} style={{ '--i': i }}><span className="c3-whynot-rank">#{j.ranking}</span><span className="c3-sandbox-job">{j.job}</span>
            <span className="c3-market-num">{j.score.toFixed(2)}</span>
            <span className={`c3-goal-move ${delta > 0.005 ? 'up' : delta < -0.005 ? 'down' : ''}`}>{Math.abs(delta) < 0.005 ? '–' : fmt(delta)}</span></li> })}</ol>}
      </div>
    </div>
  </details>
}
