// "Why not X?": contrastive explanation. The student picks any occupation and sees, from the
// exact SHAP difference on the same model, why the best match ranks above it and which skill
// changes would flip the order. Every number shown comes from /api/career/contrast.
import { useEffect, useId, useMemo, useRef, useState } from 'react'
import Icon from '../../components/Icon.jsx'
import { Spinner } from '../../components/loading/index.js'
import { API_BASE_URL } from '../../api/client.js'
import { savedSession } from '../component01/skillApi.js'
import { describeCareerError, getCareerContrast, getOccupations } from './careerApi.js'
import { contrastSummary, contrastWidths, searchOccupations } from './c3Model.js'
import { Section, Tip, useSeen } from './c3Ui.jsx'

const SHOWN_FACTORS = 8
let occupationList = null            // the catalogue is the same for everyone; fetch it once per page load
const contrastCache = new Map()      // `${candidate}:${code}` -> response

export function useOccupations() {
  const [list, setList] = useState(occupationList)
  const [error, setError] = useState(null)
  useEffect(() => {
    if (occupationList) return
    let live = true
    getOccupations(API_BASE_URL)
      .then(data => { occupationList = data; if (live) setList(data) })
      .catch(err => { if (live) setError(describeCareerError(err, API_BASE_URL)) })
    return () => { live = false }
  }, [])
  return [list, error]
}

export function WhyNotSection({ bestTitle, topJobs, candidateId }) {
  const [occupations, listError] = useOccupations()
  const [selected, setSelected] = useState(null)       // { code, title }
  const [state, setState] = useState({ loading: false, data: null, error: null })
  const [ref, seen] = useSeen(0.15)
  const request = useRef(0)

  const byTitle = useMemo(() => new Map((occupations || []).map(o => [o.title, o.code])), [occupations])
  const bestCode = byTitle.get(bestTitle)
  const picks = topJobs.filter(job => job.ranking > 1).map(job => ({ code: byTitle.get(job.job), title: job.job, ranking: job.ranking })).filter(p => p.code)

  async function compare(option) {
    setSelected(option)
    const key = `${candidateId}:${option.code}`
    if (contrastCache.has(key)) { setState({ loading: false, data: contrastCache.get(key), error: null }); return }
    const id = ++request.current
    setState(prev => ({ loading: true, data: prev.data, error: null }))
    try {
      const data = await getCareerContrast(API_BASE_URL, savedSession(), option.code)
      contrastCache.set(key, data)
      if (id === request.current) setState({ loading: false, data, error: null })
    } catch (err) {
      if (id === request.current) setState({ loading: false, data: null, error: describeCareerError(err, API_BASE_URL) })
    }
  }

  // Start with the runner-up once the section is on screen, so it never sits empty.
  useEffect(() => {
    if (seen && !selected && picks[0]) compare(picks[0])
  }, [seen, picks[0]?.code]) // eslint-disable-line react-hooks/exhaustive-deps

  const data = state.data && selected && state.data.target_code === selected.code ? state.data : null

  return <Section id="c3-whynot" className="c3-card c3-full c3-whynot">
    <div ref={ref}>
      <div className="c3-card-head">
        <div>
          <h3>Why not another career?</h3>
          <p className="c3-card-sub">Pick any career to see exactly why <strong>{bestTitle}</strong> ranks above it, and what would change that.</p>
        </div>
        <span className="c3-whynot-badge"><Icon name="spark" size={14} /> Contrastive explanation</span>
      </div>

      <div className="c3-whynot-picker">
        <div className="c3-whynot-picks" role="group" aria-label="Compare with one of your top matches">
          {picks.map(pick => <button key={pick.code} type="button" className={`c3-whynot-pick ${selected?.code === pick.code ? 'is-on' : ''}`}
            aria-pressed={selected?.code === pick.code} onClick={() => compare(pick)}>
            <span className="c3-whynot-rank">#{pick.ranking}</span>{pick.title}
          </button>)}
        </div>
        <OccupationSearch occupations={occupations} exclude={bestCode ? [bestCode] : []} onPick={compare} />
      </div>
      {listError && <p className="c3-note" role="alert">Career list unavailable: {listError}</p>}

      <div className="c3-whynot-result" aria-live="polite" aria-busy={state.loading}>
        {state.loading && <p className="c3-whynot-loading"><Spinner /> Comparing {selected?.title} with {bestTitle}…</p>}
        {state.error && !state.loading && <div className="c3-error" role="alert"><span>{state.error}</span>
          <button type="button" className="c3-whynot-retry" onClick={() => compare(selected)}>Try again</button></div>}
        {data && <Contrast key={data.target_code} c={data} dim={state.loading} />}
      </div>
    </div>
  </Section>
}

export function OccupationSearch({ occupations, exclude, onPick, label = 'Search any career to compare' }) {
  const [query, setQuery] = useState('')
  const [open, setOpen] = useState(false)
  const [active, setActive] = useState(0)
  const id = useId()
  const hits = occupations ? searchOccupations(occupations, query, exclude) : []
  const shown = open && hits.length > 0
  function pick(option) { onPick(option); setQuery(''); setOpen(false) }
  function onKey(event) {
    if (!shown) return
    if (event.key === 'ArrowDown') { event.preventDefault(); setActive(i => (i + 1) % hits.length) }
    else if (event.key === 'ArrowUp') { event.preventDefault(); setActive(i => (i - 1 + hits.length) % hits.length) }
    else if (event.key === 'Enter') { event.preventDefault(); pick(hits[active]) }
    else if (event.key === 'Escape') setOpen(false)
  }
  return <div className="c3-whynot-search">
    <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true"><circle cx="11" cy="11" r="7" /><path d="m20 20-3.5-3.5" /></svg>
    <input type="text" role="combobox" aria-expanded={shown} aria-controls={`${id}-list`} aria-autocomplete="list"
      aria-activedescendant={shown ? `${id}-${active}` : undefined} aria-label={label}
      placeholder={occupations ? `Or search all ${occupations.length} careers…` : 'Loading careers…'} disabled={!occupations}
      value={query} onChange={event => { setQuery(event.target.value); setOpen(true); setActive(0) }}
      onFocus={() => setOpen(true)} onBlur={() => setTimeout(() => setOpen(false), 120)} onKeyDown={onKey} />
    {shown && <ul id={`${id}-list`} role="listbox" className="c3-whynot-options">
      {hits.map((hit, index) => <li key={hit.code} id={`${id}-${index}`} role="option" aria-selected={index === active}
        className={index === active ? 'is-active' : ''} onMouseDown={event => { event.preventDefault(); pick(hit) }} onMouseEnter={() => setActive(index)}>
        {hit.title}<span>{hit.code}</span>
      </li>)}
    </ul>}
  </div>
}

function Contrast({ c, dim }) {
  const [showAll, setShowAll] = useState(false)
  const factors = showAll ? c.factors : c.factors.slice(0, SHOWN_FACTORS)
  const widths = contrastWidths(c.factors)
  const summary = contrastSummary(c)
  const max = Math.max(c.best_score, c.target_score, 1)
  const [ref, seen] = useSeen(0.2)
  return <div ref={ref} className={`c3-contrast ${seen ? 'is-in' : ''} ${dim ? 'is-dim' : ''}`}>
    <div className="c3-versus">
      <div className="c3-versus-side best">
        <span className="c3-versus-tag">★ Your best match</span>
        <strong>{c.best_job}</strong>
        <span className="c3-versus-score">{c.best_score.toFixed(2)}</span>
        <span className="c3-versus-bar" aria-hidden="true"><i style={{ '--w': c.best_score / max }} /></span>
      </div>
      <div className="c3-versus-gap" aria-label={`Gap ${c.score_gap.toFixed(2)} points`}>
        <span>VS</span><b>{c.score_gap > 0 ? `+${c.score_gap.toFixed(2)}` : c.score_gap.toFixed(2)}</b><small>pts gap</small>
      </div>
      <div className="c3-versus-side target">
        <span className="c3-versus-tag">Rank #{c.target_rank} of all careers</span>
        <strong>{c.target_job}</strong>
        <span className="c3-versus-score">{c.target_score.toFixed(2)}</span>
        <span className="c3-versus-bar" aria-hidden="true"><i style={{ '--w': c.target_score / max }} /></span>
      </div>
    </div>

    <ul className="c3-contrast-summary">{summary.map((line, index) => <li key={index} style={{ '--i': index }}>{line}</li>)}</ul>

    <div className="c3-contrast-grid">
      <div>
        <h4>What separates them</h4>
        <div className="c3-tug-legend" aria-hidden="true"><span className="target">← favours {c.target_job}</span><span className="best">favours {c.best_job} →</span></div>
        <ul className="c3-tug">
          {factors.map((f, index) => <li key={f.feature} className={`c3-tug-row ${f.favours}`} style={{ '--i': index }}>
            <Tip className="c3-tug-label" text={`${c.best_job}: ${f.best_points >= 0 ? '+' : ''}${f.best_points.toFixed(2)} pts · ${c.target_job}: ${f.target_points >= 0 ? '+' : ''}${f.target_points.toFixed(2)} pts`}>{f.label}</Tip>
            <span className="c3-tug-track" aria-hidden="true"><i style={{ '--w': widths[index] }} /></span>
            <span className="c3-tug-value">{f.favours === 'best' ? '+' : '−'}{Math.abs(f.difference).toFixed(2)}
              <span className="sr-only"> points in favour of {f.favours === 'best' ? c.best_job : c.target_job}</span></span>
          </li>)}
        </ul>
        {c.factors.length > SHOWN_FACTORS && <button type="button" className="c3-whynot-more" onClick={() => setShowAll(v => !v)}>
          {showAll ? 'Show fewer' : `Show ${c.factors.length - SHOWN_FACTORS} smaller differences`}</button>}
        <p className="c3-note">Each bar is a factor's exact share of the gap; all of them add up to {c.raw_gap.toFixed(2)} pts on the model's unrounded score.</p>
      </div>

      <div>
        <h4>What would change it?</h4>
        <Flip c={c} />
        <SkillGroups c={c} />
      </div>
    </div>

    <p className="c3-note">{c.meaning}{c.scores_clipped ? ' One of the scores was clipped to the 0–100 range, so the displayed gap can differ from the model gap.' : ''}</p>
  </div>
}

function Flip({ c }) {
  const steps = c.path.steps
  const verb = step => step.action === 'learn' ? `Learn ${step.technology}` : `Raise ${step.technology} to ${step.to_level}`
  if (c.path.overtakes_best) {
    return <div className="c3-flip is-yes">
      <p><strong>{steps.length === 1 ? 'One change' : `${steps.length} changes`}</strong> would put {c.target_job} above {c.best_job}:</p>
      <ol className="c3-flip-steps">{steps.map((step, index) => <li key={step.technology} style={{ '--i': index }}>
        <span className="c3-flip-num">{index + 1}</span><span>{verb(step)}</span>
        <span className="c3-flip-effect">{step.new_score.toFixed(2)} · #{step.new_rank}</span>
      </li>)}
        <li className="c3-flip-end" style={{ '--i': steps.length }}><Icon name="check" size={14} /> {c.target_job} passes {c.best_job}</li>
      </ol>
    </div>
  }
  const best = c.moves[0]
  return <div className="c3-flip">
    <p>No single change, or short path of up to 3 changes, makes {c.target_job} pass {c.best_job}.
      {best && best.score_gain > 0 ? ' The closest moves:' : ''}</p>
    {best && best.score_gain > 0 && <ol className="c3-flip-steps">{c.moves.filter(m => m.score_gain > 0).slice(0, 3).map((move, index) => <li key={move.technology} style={{ '--i': index }}>
      <span className="c3-flip-num">{index + 1}</span><span>{verb(move)}</span>
      <span className="c3-flip-effect">+{move.score_gain.toFixed(2)} · gap {move.new_gap.toFixed(2)}</span>
    </li>)}</ol>}
  </div>
}

function SkillGroups({ c }) {
  const groups = [
    ['have', `Your skills used by both`, c.skills.used_by_both],
    ['have', `Your skills only ${c.target_job} uses`, c.skills.used_only_by_target],
    ['learn', `In demand for ${c.target_job}, not on your CV`, c.skills.missing_in_demand_for_target],
  ].filter(([, , list]) => list.length)
  return groups.map(([kind, title, list]) => <div key={title} className="c3-whynot-skills">
    <h5>{title}</h5>
    <ul className="c3-chips">{list.map((skill, index) => <li key={skill} className={`c3-chip ${kind === 'have' ? 'have' : 'want'}`} style={{ '--i': index }}>{skill}</li>)}</ul>
  </div>)
}
