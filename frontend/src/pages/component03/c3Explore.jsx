// Checked plain-language explanation and the "Explore your options" tools: skill sandbox, career
// map, effort-aware plan, personality-interest fit and domain-knowledge fit. Every number comes
// from the backend (re-runs of the saved model or O*NET data); nothing is estimated here.
// The words come from src/content/component03Text.js; numbers use one decimal (dec1).
import { useEffect, useRef, useState } from 'react'
import Icon from '../../components/Icon.jsx'
import { Spinner } from '../../components/loading/index.js'
import { API_BASE_URL } from '../../api/client.js'
import { savedSession } from '../component01/skillApi.js'
import { describeCareerError, getEffort, getInterestFit, getKnowledgeAreas, getKnowledgeFit, getNarrative, getTransition,
  personalityTraits, runSandbox } from './careerApi.js'
import { dec1, plainFactors, shortenTools, toolName } from './c3Model.js'
import { PanelHead, Rich, Section, Tip, useSeen } from './c3Ui.jsx'
import { OccupationSearch, useOccupations } from './c3WhyNot.jsx'
import { EXPLORE, LABELS, STORY } from '../../content/component03Text.js'

const session = () => savedSession()
const fail = err => describeCareerError(err, API_BASE_URL)
const remember = (key, value) => { try { localStorage.setItem(key, JSON.stringify(value)) } catch { /* not remembered */ } }
const recall = (key, fallback) => { try { return JSON.parse(localStorage.getItem(key) || 'null') ?? fallback } catch { return fallback } }

function useLoad(loader, deps, enabled = true) {
  const [state, setState] = useState({ loading: false, data: null, error: null })
  const id = useRef(0)
  useEffect(() => {
    if (!enabled) return
    const mine = ++id.current
    setState(prev => ({ ...prev, loading: true, error: null }))
    loader().then(data => { if (mine === id.current) setState({ loading: false, data, error: null }) })
      .catch(err => { if (mine === id.current) setState(prev => ({ loading: false, data: prev.data, error: fail(err) })) })
  }, deps) // eslint-disable-line react-hooks/exhaustive-deps
  return state
}

function Status({ state, label }) {
  if (state.loading && !state.data) return <p className="c3-whynot-loading"><Spinner /> {label}</p>
  if (state.error) return <p className="c3-note" role="alert">{state.error}</p>
  return null
}

// ---------- Checked plain-language explanation ----------
export function NarrativeSection({ tools = [] }) {
  const [ref, seen] = useSeen(0.1)
  const state = useLoad(() => getNarrative(API_BASE_URL, session()), [seen], seen)
  const [open, setOpen] = useState(false)
  const d = state.data
  return <Section id="c3-narrative" className="c3-card c3-full c3-narrative">
    <div ref={ref}>
      <div className="c3-card-head">
        <PanelHead title={STORY.title} method={STORY.method} shows={STORY.shows} read={STORY.read} />
        {d && <span className={`c3-verified ${d.verified === d.total ? 'ok' : 'bad'}`}><Icon name={d.verified === d.total ? 'check' : 'alert'} size={14} />
          {STORY.badge(d.verified, d.total)}</span>}
      </div>
      <Status state={state} label={STORY.loading} />
      {d && <>
        <p className="c3-narrative-text">{plainFactors(shortenTools(d.paragraph, tools))}</p>
        <button type="button" className="c3-whynot-more" aria-expanded={open} onClick={() => setOpen(v => !v)}>{open ? STORY.hide : STORY.show}</button>
        {open && <ul className="c3-checks">{d.checks.map(check => <li key={check.claim} className={check.ok ? 'ok' : 'bad'}>
          <Icon name={check.ok ? 'check' : 'alert'} size={13} /><span>{plainFactors(shortenTools(check.claim, tools))}</span><small>{check.detail}</small></li>)}</ul>}
        <p className="c3-note"><Rich text={d.method} /></p>
      </>}
    </div>
  </Section>
}

// ---------- Explore tabs ----------
const TABS = Object.entries(EXPLORE.tabs)

export function ExploreSection({ bestTitle, skillsToLearn, experienceMode = false, detectedAreas = [], ownPersonality = false }) {
  // Sandbox and effort need software tools from the CV; hidden when the CV was matched from experience.
  const tabs = experienceMode ? TABS.filter(([key]) => key !== 'sandbox' && key !== 'effort') : TABS
  const [saved, setTab] = useState(() => recall('careernova-c3-explore', experienceMode ? 'knowledge' : 'sandbox'))
  const tab = tabs.some(([key]) => key === saved) ? saved : tabs[tabs.length - 1][0]
  const choose = key => { setTab(key); remember('careernova-c3-explore', key) }
  const help = EXPLORE.help[tab]
  return <Section id="c3-explore" className="c3-card c3-full c3-explore">
    <div className="c3-card-head">
      <PanelHead title={EXPLORE.title} shows={EXPLORE.shows} read={EXPLORE.read} />
    </div>
    <div className="c3-market-tabs c3-explore-tabs" role="tablist" aria-label={EXPLORE.tabsAria}>
      {tabs.map(([key, label]) => <button key={key} type="button" role="tab" aria-selected={tab === key} className={tab === key ? 'is-on' : ''}
        onClick={() => choose(key)}>{label}</button>)}
    </div>
    <div className="c3-explore-panel" role="tabpanel">
      <div className="c3-tab-help">
        <span className="c3-method-tag"><Rich text={help.method} /></span>
        <p className="c3-shows"><b>{LABELS.shows}</b> <Rich text={help.shows} /></p>
        <p className="c3-read"><b>{LABELS.read}</b> <Rich text={help.read} /></p>
      </div>
      {tab === 'sandbox' && <Sandbox skillsToLearn={skillsToLearn} />}
      {tab === 'map' && <CareerMap bestTitle={bestTitle} />}
      {tab === 'effort' && <Effort />}
      {tab === 'interests' && <Interests ownPersonality={ownPersonality} />}
      {tab === 'knowledge' && <Knowledge detected={detectedAreas} />}
    </div>
  </Section>
}

// Sandbox: sliders for every recognised skill, plus add a tool; re-ranks after a short pause.
function Sandbox({ skillsToLearn = [] }) {
  const S = EXPLORE.sandbox
  const [changes, setChanges] = useState({})
  const [adding, setAdding] = useState('')
  const [debounced, setDebounced] = useState({})
  useEffect(() => { const t = setTimeout(() => setDebounced(changes), 350); return () => clearTimeout(t) }, [changes])
  const list = Object.entries(debounced).map(([name, level]) => ({ name, level }))
  const state = useLoad(() => runSandbox(API_BASE_URL, session(), list), [JSON.stringify(debounced)])
  const d = state.data
  const skills = d ? [...d.skills, ...Object.keys(changes).filter(n => !d.skills.some(s => s.name === n)).map(name => ({ name, original: 0, level: changes[name] }))] : []
  const set = (name, level) => setChanges(c => ({ ...c, [name]: level }))
  const changed = Object.keys(changes).length
  return <div className="c3-sandbox">
    <Status state={state} label={S.loading} />
    {d && <div className="c3-sandbox-grid">
      <div>
        <div className="c3-sandbox-head"><h4>{S.skills}</h4>
          {changed > 0 && <button type="button" className="c3-whynot-more" onClick={() => setChanges({})}>{S.reset(changed)}</button>}</div>
        <ul className="c3-sliders">{skills.map(skill => {
          const value = changes[skill.name] ?? skill.original
          return <li key={skill.name} className={value !== skill.original ? 'is-changed' : ''}>
            <label htmlFor={`sb-${skill.name}`} title={skill.name}>{toolName(skill.name)}</label>
            <input id={`sb-${skill.name}`} type="range" min="0" max="5" step="1" value={Math.round(value)} onChange={e => set(skill.name, Number(e.target.value))} />
            <output>{Math.round(value)}{value !== skill.original ? <small>{S.was(Math.round(skill.original))}</small> : null}</output>
          </li>
        })}</ul>
        <form className="c3-sandbox-add" onSubmit={e => { e.preventDefault(); if (adding.trim()) { set(adding.trim(), 3); setAdding('') } }}>
          <input type="text" list="c3-sandbox-ideas" placeholder={S.add} value={adding} onChange={e => setAdding(e.target.value)} aria-label={S.addAria} />
          <datalist id="c3-sandbox-ideas">{skillsToLearn.map(s => <option key={s} value={s} />)}</datalist>
          <button type="submit" className="c3-whynot-retry">{S.addButton}</button>
        </form>
        {d.unrecognised.length > 0 && <p className="c3-note">{S.unused(d.unrecognised.join(', '))}</p>}
      </div>
      <div>
        <h4>{S.top} {state.loading && <Spinner />}</h4>
        <ol className="c3-sandbox-jobs">{d.jobs.map((job, index) => <li key={job.code} style={{ '--i': index }}>
          <span className="c3-whynot-rank">#{job.rank}</span><span className="c3-sandbox-job">{job.job}</span>
          <span className="c3-market-num">{dec1(job.score)}</span>
          <span className={`c3-goal-move ${job.rank_change > 0 ? 'up' : job.rank_change < 0 ? 'down' : ''}`}>
            {job.rank_change > 0 ? `▲${job.rank_change}` : job.rank_change < 0 ? `▼${-job.rank_change}` : '–'}</span>
        </li>)}</ol>
        <p className="c3-note"><Rich text={d.meaning} /></p>
      </div>
    </div>}
  </div>
}

function CareerMap({ bestTitle }) {
  const M = EXPLORE.map
  const [occupations] = useOccupations()
  const [goal, setGoal] = useState(() => recall('careernova-c3-map', null))
  const state = useLoad(() => getTransition(API_BASE_URL, session(), goal.code), [goal?.code], Boolean(goal))
  const d = state.data
  return <div className="c3-map">
    <div className="c3-whynot-picker"><OccupationSearch occupations={occupations} exclude={[]} label={M.search}
      onPick={option => { setGoal(option); remember('careernova-c3-map', option) }} /></div>
    {!goal && <p className="c3-note">{M.empty(bestTitle)}</p>}
    <Status state={state} label={M.loading} />
    {d && (d.reachable ? <>
      <ol className="c3-route">{d.path.map((node, index) => <li key={node.code} style={{ '--i': index }} className={index === 0 ? 'start' : index === d.path.length - 1 ? 'goal' : ''}>
        <div className="c3-route-node"><span className="c3-versus-tag">{index === 0 ? M.today : index === d.path.length - 1 ? M.goal : M.step(index)}</span>
          <strong>{node.job}</strong><span className="c3-goal-meta">{M.score(node.rank, dec1(node.score))}</span></div>
        {d.steps[index] && <div className="c3-route-link">
          <span className="c3-route-sim">{M.shared(Math.round(d.steps[index].similarity * 100))}</span>
          <span className="c3-route-tools">{d.steps[index].shared_tools.map(t => <span key={t.tool} className={`c3-chip ${t.have ? 'have' : 'want'}`} title={t.tool}>{toolName(t.tool)}</span>)}
            {d.steps[index].shared_count > d.steps[index].shared_tools.length && <small>{M.more(d.steps[index].shared_count - d.steps[index].shared_tools.length)}</small>}</span>
        </div>}
      </li>)}</ol>
      {d.nearby.length > 0 && <div className="c3-whynot-skills"><h5>{M.nearby}</h5>
        <ul className="c3-chips">{d.nearby.map(n => <li key={n.code} className="c3-chip have"><Tip text={M.nearbyTip(n.near, n.rank)}>{n.job}</Tip></li>)}</ul></div>}
      <p className="c3-note"><Rich text={d.meaning} /></p>
    </> : <p className="c3-note">{M.none}</p>)}
  </div>
}

function Effort() {
  const E = EXPLORE.effort
  const state = useLoad(() => getEffort(API_BASE_URL, session()), [])
  const d = state.data
  const max = d ? Math.max(...d.actions.map(a => a.gain_per_10h), 0.01) : 1
  return <div className="c3-effort">
    <Status state={state} label={E.loading} />
    {d && <>
      <div className="c3-effort-wins">
        {d.quick_win && <div className="c3-goal-now"><span className="c3-versus-tag">{E.quick}</span><strong>{E.learn(toolName(d.quick_win.technology))}</strong>
          <span className="c3-goal-meta">{E.win(dec1(d.quick_win.score_gain), d.quick_win.hours)}</span></div>}
        {d.big_win && <div className="c3-goal-then is-top"><span className="c3-versus-tag">{E.big}</span><strong>{E.learn(toolName(d.big_win.technology))}</strong>
          <span className="c3-goal-meta">{E.win(dec1(d.big_win.score_gain), d.big_win.hours)}</span></div>}
      </div>
      <h4>{E.title(d.job)}</h4>
      <ul className="c3-effort-rows">{d.actions.map((a, index) => <li key={a.technology} style={{ '--i': index }}>
        <span>{a.action === 'learn' ? E.verb.learn : E.verb.improve} <strong title={a.technology}>{toolName(a.technology)}</strong><small>{E.stage(a.stage, a.c4_skill)}</small></span>
        <span className="c3-market-meter fit"><i style={{ '--w': a.gain_per_10h / max }} /></span>
        <span className="c3-market-num">{dec1(a.gain_per_10h)}</span>
        <span className="c3-goal-meta">{E.row(dec1(a.score_gain), a.hours)}</span>
      </li>)}</ul>
      {d.without_estimate.length > 0 && <p className="c3-note">{E.noHours(d.without_estimate.map(a => toolName(a.technology)).join(', '))}</p>}
      <p className="c3-note"><Rich text={`${d.hours_rule} ${d.meaning}`} /></p>
    </>}
  </div>
}

const TRAIT_NAMES = { OPN: 'Openness', CON: 'Conscientiousness', EXT: 'Extraversion', AGR: 'Agreeableness', NEU: 'Neuroticism' }

const NEUTRAL = { OPN: 0.5, CON: 0.5, EXT: 0.5, AGR: 0.5, NEU: 0.5 }
const isNeutral = traits => Boolean(traits) && Object.keys(NEUTRAL).every(code => Math.abs(traits[code] - 0.5) < 1e-9)

function Interests({ ownPersonality }) {
  const I = EXPLORE.interests
  // Where the traits come from: the saved Personality analysis (server), answers in this browser, or sliders.
  const [source, setSource] = useState(ownPersonality ? 'saved' : 'loading')
  const [traits, setTraits] = useState(null)
  useEffect(() => {
    if (ownPersonality) { setSource('saved'); return }
    personalityTraits(API_BASE_URL).then(found => {
      if (found) { setTraits(found); setSource('browser') }
      else { setTraits(recall('careernova-c3-traits', NEUTRAL)); setSource('manual') }
    }).catch(() => { setTraits(recall('careernova-c3-traits', NEUTRAL)); setSource('manual') })
  }, [ownPersonality])
  const [debounced, setDebounced] = useState(null)
  useEffect(() => { const t = setTimeout(() => setDebounced(traits), 400); return () => clearTimeout(t) }, [traits])
  // Neutral sliders carry no information, so nothing is requested until one is moved.
  const request = source === 'saved' ? 'saved' : debounced && !isNeutral(debounced) ? JSON.stringify(debounced) : null
  const state = useLoad(() => getInterestFit(API_BASE_URL, session(), source === 'saved' ? null : debounced), [request], Boolean(request))
  const d = state.data
  return <div className="c3-interests">
    <p className="c3-note">{I.intro}</p>
    {source === 'saved' && <p className="c3-note"><strong>{I.saved}</strong></p>}
    {source === 'browser' && <p className="c3-note"><strong>{I.browser}</strong></p>}
    {source === 'manual' && <p className="c3-note">{I.manual}</p>}
    {traits && source === 'manual' && <ul className="c3-sliders">{Object.keys(TRAIT_NAMES).map(code => <li key={code}>
      <label htmlFor={`tr-${code}`}>{TRAIT_NAMES[code]}</label>
      <input id={`tr-${code}`} type="range" min="0" max="1" step="0.05" value={traits[code]}
        onChange={e => { const next = { ...traits, [code]: Number(e.target.value) }; setTraits(next); remember('careernova-c3-traits', next) }} />
      <output>{Math.round(traits[code] * 100)}%</output></li>)}</ul>}
    {source === 'manual' && isNeutral(traits) && <p className="c3-note">{I.moveOne}</p>}
    <Status state={state} label={I.loading} />
    {d && <>
      <div className="c3-holland"><span className="c3-versus-tag">{I.type}</span><strong>{d.holland_code}</strong>
        <span className="c3-riasec">{d.riasec.map((name, i) => <Tip key={name} text={`${name}: ${dec1(d.estimated_profile[i])}`}>
          <i style={{ '--h': Math.max(0.06, (d.estimated_profile[i] + 0.5)) }} /><small>{name[0]}</small></Tip>)}</span></div>
      <p className="c3-note">{I.letters}</p>
      <FitTable title={I.recommended} rows={d.recommended} fitLabel={I.fit} />
      <FitTable title={I.best} rows={d.best_interest_fit} fitLabel={I.fit} />
      <p className="c3-note"><Rich text={`${d.meaning} ${d.source}`} /></p>
    </>}
  </div>
}

function Knowledge({ detected = [] }) {
  const K = EXPLORE.knowledge
  const [areas, setAreas] = useState([])
  // Start from your own choice, else the knowledge areas found in your CV.
  const [chosen, setChosen] = useState(() => { const own = recall('careernova-c3-knowledge', []); return own.length ? own : detected.slice(0, 3) })
  useEffect(() => { getKnowledgeAreas(API_BASE_URL).then(setAreas).catch(() => setAreas([])) }, [])
  const state = useLoad(() => getKnowledgeFit(API_BASE_URL, session(), chosen), [chosen.join('|')], chosen.length > 0)
  const toggle = area => setChosen(list => { const next = list.includes(area) ? list.filter(a => a !== area) : [...list, area]; remember('careernova-c3-knowledge', next); return next })
  const d = state.data
  return <div className="c3-knowledge">
    <h4>{K.title}</h4>
    <div className="c3-whynot-picks c3-knowledge-areas">{areas.map(area => <button key={area} type="button" aria-pressed={chosen.includes(area)}
      className={`c3-whynot-pick c3-goal-pick ${chosen.includes(area) ? 'is-on' : ''}`} onClick={() => toggle(area)}>{area}</button>)}</div>
    {!chosen.length && <p className="c3-note">{K.empty}</p>}
    <Status state={state} label={K.loading} />
    {d && chosen.length > 0 && <>
      <FitTable title={K.recommended} rows={d.recommended} fitLabel={K.fit} />
      <FitTable title={K.best} rows={d.best_knowledge_fit} fitLabel={K.fit} />
      {d.knowledge_and_skills.length > 0 && <FitTable title={K.both} rows={d.knowledge_and_skills} fitLabel={K.fit} showRank />}
      <p className="c3-note"><Rich text={d.meaning} /></p>
    </>}
  </div>
}

function FitTable({ title, rows, fitLabel, showRank }) {
  return <div className="c3-fit-table"><h5>{title}</h5>
    <div className="c3-fit-head" aria-hidden="true"><span>{EXPLORE.table.job}</span><span>{fitLabel}</span><span>{EXPLORE.table.model}</span></div>
    <ul>{rows.map((row, index) => <li key={row.job} style={{ '--i': index }}>
      <span>{row.ranking ? <span className="c3-whynot-rank">#{row.ranking}</span> : null} {row.job}</span>
      <span className="c3-fit-cell"><span className="c3-market-meter demand"><i style={{ '--w': row.fit / 100 }} /></span><b className="c3-market-num">{row.fit.toFixed(0)}</b></span>
      <span className="c3-market-num">{dec1(row.model_score)}{showRank && row.model_rank ? <small className="c3-market-n"> #{row.model_rank}</small> : null}</span>
    </li>)}</ul>
  </div>
}
