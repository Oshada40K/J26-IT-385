// "Why is #1 ahead?": contrastive explanation. The student picks any occupation and sees, from the
// exact SHAP difference on the same model, why the best match ranks above it and which skill
// changes would flip the order. Every number shown comes from /api/career/contrast.
// The words come from src/content/component03Text.js; numbers use one decimal (dec1).
import { useEffect, useId, useMemo, useRef, useState } from 'react'
import Icon from '../../components/Icon.jsx'
import { Spinner } from '../../components/loading/index.js'
import { API_BASE_URL } from '../../api/client.js'
import { savedSession } from '../component01/skillApi.js'
import { describeCareerError, getCareerContrast, getOccupations } from './careerApi.js'
import { contrastSummary, contrastWidths, dec1, factorName, levelPhrase, searchOccupations, signed1, toolName } from './c3Model.js'
import { PanelHead, Rich, Section, Tip, useSeen } from './c3Ui.jsx'
import { AHEAD, LABELS } from '../../content/component03Text.js'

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
        <PanelHead title={AHEAD.title} method={AHEAD.method} shows={AHEAD.shows(bestTitle)} read={AHEAD.read} />
        <span className="c3-whynot-badge"><Icon name="spark" size={14} /> {AHEAD.badge}</span>
      </div>

      <div className="c3-whynot-picker">
        <div className="c3-whynot-picks" role="group" aria-label={AHEAD.picks}>
          {picks.map(pick => <button key={pick.code} type="button" className={`c3-whynot-pick ${selected?.code === pick.code ? 'is-on' : ''}`}
            aria-pressed={selected?.code === pick.code} onClick={() => compare(pick)}>
            <span className="c3-whynot-rank">#{pick.ranking}</span>{pick.title}
          </button>)}
        </div>
        <OccupationSearch occupations={occupations} exclude={bestCode ? [bestCode] : []} onPick={compare} label={AHEAD.search} />
      </div>
      {listError && <p className="c3-note" role="alert">{AHEAD.listError} {listError}</p>}

      <div className="c3-whynot-result" aria-live="polite" aria-busy={state.loading}>
        {state.loading && <p className="c3-whynot-loading"><Spinner /> {AHEAD.loading(selected?.title, bestTitle)}</p>}
        {state.error && !state.loading && <div className="c3-error" role="alert"><span>{state.error}</span>
          <button type="button" className="c3-whynot-retry" onClick={() => compare(selected)}>{LABELS.retry}</button></div>}
        {data && <Contrast key={data.target_code} c={data} dim={state.loading} />}
      </div>
    </div>
  </Section>
}

export function OccupationSearch({ occupations, exclude, onPick, label = AHEAD.search }) {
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
      placeholder={occupations ? LABELS.searchAll(occupations.length) : LABELS.loadingJobs} disabled={!occupations}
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
        <span className="c3-versus-tag">{AHEAD.bestTag}</span>
        <strong>{c.best_job}</strong>
        <span className="c3-versus-score">{dec1(c.best_score)}</span>
        <span className="c3-versus-bar" aria-hidden="true"><i style={{ '--w': c.best_score / max }} /></span>
      </div>
      <div className="c3-versus-gap" aria-label={AHEAD.gapAria(dec1(c.score_gap))}>
        <span>VS</span><b>{signed1(c.score_gap)}</b><small>{AHEAD.gap}</small>
      </div>
      <div className="c3-versus-side target">
        <span className="c3-versus-tag">{AHEAD.targetTag(c.target_rank)}</span>
        <strong>{c.target_job}</strong>
        <span className="c3-versus-score">{dec1(c.target_score)}</span>
        <span className="c3-versus-bar" aria-hidden="true"><i style={{ '--w': c.target_score / max }} /></span>
      </div>
    </div>

    <ul className="c3-contrast-summary">{summary.map((line, index) => <li key={index} style={{ '--i': index }}>{line}</li>)}</ul>

    <div className="c3-contrast-grid">
      <div>
        <h4>{AHEAD.diffTitle}</h4>
        <p className="c3-hint">{AHEAD.diffRead}</p>
        <div className="c3-tug-legend" aria-hidden="true"><span className="target">{AHEAD.helpsTarget(c.target_job)}</span><span className="best">{AHEAD.helpsBest(c.best_job)}</span></div>
        <ul className="c3-tug">
          {factors.map((f, index) => <li key={f.feature} className={`c3-tug-row ${f.favours}`} style={{ '--i': index }}>
            <Tip className="c3-tug-label" text={AHEAD.pointsTip(c.best_job, signed1(f.best_points), c.target_job, signed1(f.target_points))}>{factorName(f.label)}</Tip>
            <span className="c3-tug-track" aria-hidden="true"><i style={{ '--w': widths[index] }} /></span>
            <span className="c3-tug-value">{f.favours === 'best' ? '+' : '−'}{dec1(Math.abs(f.difference))}
              <span className="sr-only">{AHEAD.inFavour(f.favours === 'best' ? c.best_job : c.target_job)}</span></span>
          </li>)}
        </ul>
        {c.factors.length > SHOWN_FACTORS && <button type="button" className="c3-whynot-more" onClick={() => setShowAll(v => !v)}>
          {showAll ? AHEAD.fewer : AHEAD.more(c.factors.length - SHOWN_FACTORS)}</button>}
        <p className="c3-note">{AHEAD.diffNote(dec1(c.raw_gap))}</p>
      </div>

      <div>
        <h4>{AHEAD.flipTitle}</h4>
        <Flip c={c} />
        <SkillGroups c={c} />
      </div>
    </div>

    <p className="c3-note"><Rich text={`${c.meaning}${c.scores_clipped ? AHEAD.clipped : ''}`} /></p>
  </div>
}

function Flip({ c }) {
  const steps = c.path.steps
  const verb = step => step.action === 'learn' ? AHEAD.learn(toolName(step.technology)) : AHEAD.raise(toolName(step.technology), levelPhrase(step.to_level))
  if (c.path.overtakes_best) {
    return <div className="c3-flip is-yes">
      <p><strong>{AHEAD.flipCount(steps.length)}</strong>{AHEAD.flipYes(c.target_job, c.best_job)}</p>
      <ol className="c3-flip-steps">{steps.map((step, index) => <li key={step.technology} style={{ '--i': index }}>
        <span className="c3-flip-num">{index + 1}</span><span>{verb(step)}</span>
        <span className="c3-flip-effect">{dec1(step.new_score)} · #{step.new_rank}</span>
      </li>)}
        <li className="c3-flip-end" style={{ '--i': steps.length }}><Icon name="check" size={14} /> {AHEAD.flipEnd(c.target_job, c.best_job)}</li>
      </ol>
    </div>
  }
  const best = c.moves[0]
  return <div className="c3-flip">
    <p>{AHEAD.flipNo(c.target_job, c.best_job)}{best && best.score_gain > 0 ? AHEAD.flipClosest : ''}</p>
    {best && best.score_gain > 0 && <ol className="c3-flip-steps">{c.moves.filter(m => m.score_gain > 0).slice(0, 3).map((move, index) => <li key={move.technology} style={{ '--i': index }}>
      <span className="c3-flip-num">{index + 1}</span><span>{verb(move)}</span>
      <span className="c3-flip-effect">{AHEAD.flipMove(dec1(move.score_gain), dec1(move.new_gap))}</span>
    </li>)}</ol>}
  </div>
}

function SkillGroups({ c }) {
  const groups = [
    ['have', AHEAD.both, c.skills.used_by_both],
    ['have', AHEAD.onlyTarget(c.target_job), c.skills.used_only_by_target],
    ['learn', AHEAD.missing(c.target_job), c.skills.missing_in_demand_for_target],
  ].filter(([, , list]) => list.length)
  return groups.map(([kind, title, list]) => <div key={title} className="c3-whynot-skills">
    <h5>{title}</h5>
    <ul className="c3-chips">{list.map((skill, index) => <li key={skill} className={`c3-chip ${kind === 'have' ? 'have' : 'want'}`} style={{ '--i': index }} title={skill}>{toolName(skill)}</li>)}</ul>
  </div>)
}
