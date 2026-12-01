import { useEffect, useId, useRef, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import Icon from '../../components/Icon.jsx'
import { setPersonalityChoice } from '../home/personalityChoice.js'
import { AILoader, ErrorState, PageLoader, ReloadButton, SkeletonDashboard, SkeletonForm, Spinner } from '../../components/loading/index.js'
import { cached, hasCached, peek } from '../../api/resourceCache.js'
import { analyseTextAnswers, assessProfile, getQuestionnaire, getScenarios, getStudy, scoreQuestionnaire, scoreScenarios, withdrawStudy } from './personalityApi.js'
import './PersonalityProfile.css'

// Proposal Table 4 / FR-02: about 80-150 words per answer. Must match backend config/writing.json.
const MIN_WORDS_PER_ANSWER = 80
const SUGGESTED_MAX_WORDS = 150
// Limits that protect the server; must match backend config/writing.json.
const MAX_WORDS_PER_ANSWER = 400
const MAX_CHARACTERS_PER_ANSWER = 4000
const MAX_PAGE_SIZE = 8 // pages are balanced, so 52 statements become 7 pages of 7-8
const DRAFT_KEY = 'careernova-personality-draft'

const QUESTIONS = [
  { id: 'problem', label: 'Problem solving', prompt: 'Describe how you usually approach a difficult problem in your studies or a project.' },
  { id: 'team', label: 'Teamwork', prompt: 'How do you work with others in a team? What role do you usually take?' },
  { id: 'challenge', label: 'Handling challenges', prompt: 'Tell us about a time something went wrong or you faced a setback. How did you react?' },
  { id: 'learning', label: 'Learning style', prompt: 'How do you prefer to learn something completely new to you?' },
]

const TRAITS = [
  { code: 'OPN', name: 'Openness', high: 'Curious, imaginative, enjoys new ideas', low: 'Practical, prefers the familiar', more: 'open to new ideas' },
  { code: 'CON', name: 'Conscientiousness', high: 'Organised, plans ahead, dependable', low: 'Flexible, spontaneous', more: 'organised and dependable' },
  { code: 'EXT', name: 'Extraversion', high: 'Energised by people and social settings', low: 'Reserved, prefers focused solo work', more: 'outgoing' },
  { code: 'AGR', name: 'Agreeableness', high: 'Cooperative, empathetic, trusting', low: 'Direct, competitive, sceptical', more: 'cooperative and caring' },
  { code: 'NEU', name: 'Neuroticism', high: 'Feels stress and worry more easily', low: 'Calm and steady under pressure', more: 'easily stressed' },
]

const STAGES = [
  { id: 'questionnaire', name: 'Big Five questionnaire', detail: '52 statements (2 attention checks) · about 6 minutes', ready: true },
  { id: 'writing', name: 'Behavioural answers', detail: `Four written answers about how you work · ${MIN_WORDS_PER_ANSWER}–${SUGGESTED_MAX_WORDS} words each`, ready: true },
  { id: 'sjt', name: 'Situational judgement', detail: 'Realistic workplace scenarios', ready: true },
  { id: 'final', name: 'Your profile', detail: 'Combined result and consistency', ready: true },
]

const SOURCE_LABELS = { questionnaire: 'Questionnaire', situational_judgement: 'Scenarios', text: 'Writing' }

const countWords = text => text.trim().split(/\s+/).filter(Boolean).length

function loadDraft() {
  try { return JSON.parse(sessionStorage.getItem(DRAFT_KEY) || 'null') || {} }
  catch { return {} }
}

function saveDraft(draft) {
  try { sessionStorage.setItem(DRAFT_KEY, JSON.stringify(draft)) }
  catch { /* storage unavailable: the page still works without a saved draft */ }
}

// Questionnaire scores are trait levels; only describe the person when the level is clearly high or low.
function describe(trait, level) {
  if (level >= 0.6) return trait.high
  if (level <= 0.4) return trait.low
  return 'Balanced between both ends'
}

function leaning(p) {
  if (Math.abs(p - 0.5) < 0.1) return 'Unclear'
  return p >= 0.5 ? 'Leans high' : 'Leans low'
}

function Meter({ value, label, variant }) {
  const percent = Math.round(value * 100)
  return <div className={`personality-meter personality-meter-${variant}`} role="meter" aria-label={label} aria-valuemin={0} aria-valuemax={100} aria-valuenow={percent}>
    <span className="personality-meter-fill" style={{ width: `${percent}%` }} />
    <span className="personality-meter-mid" aria-hidden="true" />
  </div>
}

function TraitRow({ trait, level, choices, writing }) {
  return <div className="personality-trait">
    <div className="personality-trait-heading">
      <div><h3>{trait.name}</h3>{level != null && <small>{describe(trait, level)}</small>}</div>
    </div>
    {level != null && <div className="personality-source">
      <span>Your answers</span>
      <Meter value={level} variant="questionnaire" label={`${trait.name} from questionnaire: ${Math.round(level * 100)} out of 100`} />
      <strong>{Math.round(level * 100)}<small className="is-inline">/100</small></strong>
    </div>}
    {choices != null && <div className="personality-source">
      <span>Your choices</span>
      <Meter value={choices} variant="sjt" label={`${trait.name} from scenario choices: ${Math.round(choices * 100)} out of 100`} />
      <strong>{Math.round(choices * 100)}<small className="is-inline">/100</small></strong>
    </div>}
    {writing != null && <div className="personality-source">
      <span>Your writing</span>
      <Meter value={writing} variant="writing" label={`${trait.name} from writing: ${Math.round(writing * 100)}% likely high`} />
      <strong>{Math.round(writing * 100)}%<small>{leaning(writing)}</small></strong>
    </div>}
  </div>
}

const smoothScroll = () => window.matchMedia?.('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth'

// Answer handler shared by the questionnaire and the scenarios. On a first answer, bring the next
// unanswered item on the page (or, after the last one, the page's buttons) into view.
// Changing an earlier answer does not move the page.
function answerAndAdvance({ items, answers, onAnswer, elementId, actionsId }) {
  return (id, value) => {
    const first = !answers[id]
    onAnswer(id, value)
    if (!first) return
    const rest = items.slice(items.findIndex(i => i.id === id) + 1)
    const target = rest.find(i => !answers[i.id])
    requestAnimationFrame(() => document.getElementById(target ? elementId(target.id) : actionsId)
      ?.scrollIntoView({ behavior: smoothScroll(), block: 'center' }))
  }
}

// After a reset: move focus to the part's heading and scroll back to the start of the form.
function returnToStart(headingId) {
  requestAnimationFrame(() => {
    const heading = document.getElementById(headingId)
    heading?.focus({ preventScroll: true })
    heading?.closest('form')?.scrollIntoView({ behavior: smoothScroll(), block: 'start' })
  })
}

// Secondary "Reset" button with a confirmation dialog. Native <dialog> keeps focus inside and closes on Escape.
function ResetPart({ part, disabled, onReset }) {
  const dialog = useRef(null)
  const cancel = useRef(null)
  const id = useId()

  function open() {
    dialog.current.showModal()
    cancel.current.focus() // the safe choice is focused first
  }

  function confirm() {
    dialog.current.close()
    onReset()
  }

  return <>
    <button type="button" className="button-secondary personality-reset" aria-label={`Reset ${part}`} disabled={disabled} onClick={open}>Reset</button>
    <dialog ref={dialog} className="personality-dialog" role="alertdialog" aria-labelledby={`${id}-title`} aria-describedby={`${id}-text`}
      onClick={event => { if (event.target === dialog.current) dialog.current.close() }}>
      <div className="personality-dialog-body">
        <h3 id={`${id}-title`}>Reset {part}?</h3>
        <p id={`${id}-text`}>Are you sure? Your answers for this part will be cleared.</p>
        <div className="personality-dialog-actions">
          <button ref={cancel} type="button" className="button-secondary" onClick={() => dialog.current.close()}>Cancel</button>
          <button type="button" className="personality-confirm-reset" onClick={confirm}>Reset</button>
        </div>
      </div>
    </dialog>
  </>
}

function Questionnaire({ answers, onAnswer, onScored, canReset, onReset }) {
  // The statements never change, so after the first load they come from the cache.
  const [data, setData] = useState(() => peek('c02:questionnaire') ?? null)
  const [fresh] = useState(() => !hasCached('c02:questionnaire'))
  const [loadError, setLoadError] = useState('')
  const [attempt, setAttempt] = useState(0)
  const [page, setPage] = useState(0)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (hasCached('c02:questionnaire')) return undefined
    let active = true
    setLoadError('')
    cached('c02:questionnaire', getQuestionnaire).then(d => { if (active) setData(d) }).catch(err => { if (active) setLoadError(err.message) })
    return () => { active = false }
  }, [attempt])

  if (loadError) return <ErrorState title="The questionnaire did not load" message={loadError} onRetry={() => setAttempt(n => n + 1)} />
  if (!data) return <div className="fx-delayed"><SkeletonForm fields={4} label="Loading the questionnaire…" /></div>

  const pages = Math.ceil(data.items.length / MAX_PAGE_SIZE)
  const pageStart = n => Math.round(n * data.items.length / pages)
  const shown = data.items.slice(pageStart(page), pageStart(page + 1))
  const answered = data.items.filter(i => answers[i.id]).length
  const pageDone = shown.every(i => answers[i.id])
  const allDone = answered === data.items.length

  async function submit(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    try { onScored(await scoreQuestionnaire(answers)) }
    catch (err) { setError(err.message) }
    finally { setLoading(false) }
  }

  function goTo(next) {
    setPage(next)
    document.getElementById('personality-stage')?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  }

  const choose = answerAndAdvance({ items: shown, answers, onAnswer, elementId: id => `likert-${id}`, actionsId: 'personality-questionnaire-actions' })

  function reset() {
    onReset()
    setPage(0)
    setError('')
    returnToStart('personality-questionnaire-title')
  }

  return <form className={`card personality-form ${fresh ? 'fx-reveal' : ''}`} onSubmit={submit}>
    <div className="personality-form-heading">
      <h2 id="personality-questionnaire-title" tabIndex={-1}>Big Five questionnaire</h2>
      <ResetPart part="Big Five questionnaire" disabled={!canReset || loading} onReset={reset} />
    </div>
    <p className="personality-duration">About 6 minutes · {data.items.length} statements</p>
    <p className="muted">How well does each statement describe you as you generally are now, not as you wish to be? There are no right or wrong answers. Two statements are attention checks that tell you exactly which answer to pick.</p>
    <div className="personality-progress" aria-label={`${answered} of ${data.items.length} answered`}>
      <span style={{ width: `${(answered / data.items.length) * 100}%` }} />
    </div>
    <p className="personality-progress-label muted">Page {page + 1} of {pages} · {answered} of {data.items.length} answered</p>
    {shown.map((item, i) => <fieldset key={item.id} id={`likert-${item.id}`} className="personality-likert"
      aria-describedby={item.hint ? `likert-hint-${item.id}` : undefined}>
      <legend><span className="personality-likert-number">{pageStart(page) + i + 1}</span>{item.text}</legend>
      {/* Explains difficult words; the statement itself stays in its original wording. */}
      {item.hint && <p id={`likert-hint-${item.id}`} className="personality-likert-hint">{item.hint}</p>}
      <div className="personality-likert-options">
        {data.scale_labels.map((label, index) => <label key={label} className={answers[item.id] === index + 1 ? 'is-selected' : ''}>
          <input type="radio" name={item.id} value={index + 1} checked={answers[item.id] === index + 1} onChange={() => choose(item.id, index + 1)} disabled={loading} />
          {label}
        </label>)}
      </div>
    </fieldset>)}
    <div className="personality-submit" id="personality-questionnaire-actions">
      <button type="button" className="button-secondary" onClick={() => goTo(page - 1)} disabled={page === 0 || loading}>Back</button>
      {page < pages - 1
        ? <button type="button" onClick={() => goTo(page + 1)} disabled={!pageDone}>Next page <Icon name="arrow" size={16} /></button>
        : <button type="submit" className="button-ai" disabled={!allDone || loading}>{loading ? <><Spinner />Scoring…</> : <>Score my answers <Icon name="spark" size={16} /></>}</button>}
    </div>
    {!pageDone && <p className="personality-hint">Answer every statement on this page to continue.</p>}
    {error && <p className="error-message" role="alert">{error}</p>}
  </form>
}

function Scenarios({ answers, onAnswer, onScored, canReset, onReset }) {
  const [data, setData] = useState(() => peek('c02:scenarios') ?? null)
  const [fresh] = useState(() => !hasCached('c02:scenarios'))
  const [loadError, setLoadError] = useState('')
  const [attempt, setAttempt] = useState(0)
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    if (hasCached('c02:scenarios')) return undefined
    let active = true
    setLoadError('')
    cached('c02:scenarios', getScenarios).then(d => { if (active) setData(d) }).catch(err => { if (active) setLoadError(err.message) })
    return () => { active = false }
  }, [attempt])

  if (loadError) return <ErrorState title="The scenarios did not load" message={loadError} onRetry={() => setAttempt(n => n + 1)} />
  if (!data) return <div className="fx-delayed"><SkeletonForm fields={3} label="Loading the scenarios…" /></div>

  const answered = data.scenarios.filter(s => answers[s.id]).length
  const allDone = answered === data.scenarios.length

  async function submit(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    try { onScored(await scoreScenarios(answers)) }
    catch (err) { setError(err.message) }
    finally { setLoading(false) }
  }

  // All scenarios are on one page, so the last one leads to the "Score my choices" row.
  const choose = answerAndAdvance({ items: data.scenarios, answers, onAnswer, elementId: id => `scenario-${id}`, actionsId: 'personality-sjt-actions' })

  function reset() {
    onReset()
    setError('')
    returnToStart('personality-sjt-title')
  }

  return <form className={`card personality-form ${fresh ? 'fx-reveal' : ''}`} onSubmit={submit}>
    <div className="personality-form-heading">
      <h2 id="personality-sjt-title" tabIndex={-1}>Situational judgement</h2>
      <ResetPart part="Situational judgement" disabled={!canReset || loading} onReset={reset} />
    </div>
    <p className="muted">{data.instruction}</p>
    <div className="personality-progress" aria-label={`${answered} of ${data.scenarios.length} answered`}>
      <span style={{ width: `${(answered / data.scenarios.length) * 100}%` }} />
    </div>
    <p className="personality-progress-label muted">{answered} of {data.scenarios.length} scenarios answered</p>
    {data.scenarios.map((s, i) => <fieldset key={s.id} id={`scenario-${s.id}`} className="personality-scenario">
      <legend><span className="step-number">{String(i + 1).padStart(2, '0')}</span><span><small>{s.topic}</small>{s.text}</span></legend>
      <div className="personality-scenario-options">
        {s.options.map(o => <label key={o.id} className={answers[s.id] === o.id ? 'is-selected' : ''}>
          <input type="radio" name={s.id} value={o.id} checked={answers[s.id] === o.id} onChange={() => choose(s.id, o.id)} disabled={loading} />
          <span className="personality-option-letter" aria-hidden="true">{o.id}</span>
          <span>{o.text}</span>
        </label>)}
      </div>
    </fieldset>)}
    <div className="personality-submit" id="personality-sjt-actions">
      <span className={allDone ? 'muted' : 'personality-hint'}>{allDone ? 'All scenarios answered' : `${data.scenarios.length - answered} scenarios left`}</span>
      <button type="submit" className="button-ai" disabled={!allDone || loading}>{loading ? <><Spinner />Scoring…</> : <>Score my choices <Icon name="spark" size={16} /></>}</button>
    </div>
    {error && <p className="error-message" role="alert">{error}</p>}
  </form>
}

function Writing({ answers, onAnswer, onScored, canReset, onReset }) {
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const counts = QUESTIONS.map(q => countWords(answers[q.id] || ''))
  const longEnough = counts.filter(n => n >= MIN_WORDS_PER_ANSWER).length
  const allLongEnough = longEnough === QUESTIONS.length
  const tooLong = counts.filter(n => n > MAX_WORDS_PER_ANSWER).length

  async function submit(event) {
    event.preventDefault()
    setLoading(true)
    setError('')
    try { onScored(await analyseTextAnswers(QUESTIONS.map(q => answers[q.id] || '').filter(a => a.trim()))) }
    catch (err) { setError(err.message) }
    finally { setLoading(false) }
  }

  function reset() {
    onReset()
    setError('')
    returnToStart('personality-writing-title')
  }

  return <form className="card personality-form" onSubmit={submit}>
    <div className="personality-form-heading">
      <h2 id="personality-writing-title" tabIndex={-1}>Behavioural answers</h2>
      <ResetPart part="Behavioural answers" disabled={!canReset || loading} onReset={reset} />
    </div>
    <p className="muted">Answer in your own words with real examples. There are no right or wrong answers. Write at least {MIN_WORDS_PER_ANSWER} words for each question ({MIN_WORDS_PER_ANSWER}–{SUGGESTED_MAX_WORDS} is ideal, at most {MAX_WORDS_PER_ANSWER}): longer answers give a more reliable result.</p>
    {QUESTIONS.map((q, i) => <label key={q.id} className="personality-question">
      <span className="personality-question-label"><span className="step-number">0{i + 1}</span>{q.label}</span>
      <span className="personality-question-prompt">{q.prompt}</span>
      <textarea rows={6} value={answers[q.id] || ''} disabled={loading} maxLength={MAX_CHARACTERS_PER_ANSWER} onChange={e => onAnswer(q.id, e.target.value)} />
      <small className={counts[i] < MIN_WORDS_PER_ANSWER || counts[i] > MAX_WORDS_PER_ANSWER ? 'personality-hint' : 'muted'}>{counts[i]} words · {counts[i] < MIN_WORDS_PER_ANSWER
        ? `${MIN_WORDS_PER_ANSWER - counts[i]} more needed`
        : counts[i] > MAX_WORDS_PER_ANSWER ? `${counts[i] - MAX_WORDS_PER_ANSWER} over the ${MAX_WORDS_PER_ANSWER}-word limit, please shorten`
          : counts[i] > SUGGESTED_MAX_WORDS ? 'more than enough' : 'good length'}</small>
    </label>)}
    <div className="personality-submit">
      <span className={allLongEnough && !tooLong ? 'muted' : 'personality-hint'}>{tooLong
        ? `${tooLong} answer${tooLong > 1 ? 's are' : ' is'} longer than ${MAX_WORDS_PER_ANSWER} words`
        : `${longEnough} of ${QUESTIONS.length} answers have at least ${MIN_WORDS_PER_ANSWER} words`}</span>
      <button type="submit" className="button-ai" disabled={!allLongEnough || tooLong > 0 || loading}>{loading ? <><Spinner />Analysing…</> : <>Analyse my answers <Icon name="spark" size={16} /></>}</button>
    </div>
    {loading && <AILoader size="sm" variant="personality" label="Analysing your answers. The first analysis can take up to a minute while the language model loads."
      messages={['Evaluating Your Personality…', 'Reading your written answers…', 'The first run can take up to a minute…']} />}
    {error && <p className="error-message" role="alert">{error}</p>}
  </form>
}

// Research participation (proposal 3.2): optional informed consent + three background questions.
// The choice lives in the session draft, not localStorage, so on a shared lab computer the next
// student never inherits someone else's study ID.
function StudyConsent({ info, study, onChange }) {
  const [agreed, setAgreed] = useState(false)
  const [context, setContext] = useState(study?.context ?? {})
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')
  const decided = study?.decision && (study.decision === 'no' || study.version === info.version)
  const complete = info.context_questions.every(q => context[q.id])

  async function withdraw() {
    setBusy(true)
    setError('')
    try {
      if (study.studyId) await withdrawStudy(study.studyId)
      onChange({ decision: 'no' })
    } catch (err) {
      if (err.status === 404) onChange({ decision: 'no' })      // nothing was saved yet
      else setError(err.message)
    } finally { setBusy(false) }
  }

  if (decided) return <section className="card personality-study is-compact" aria-label="Research participation">
    <p>{study.decision === 'yes'
      ? <>You are <strong>taking part</strong> in the research study. Your answers are saved anonymously when you open Your profile.
        {study.studyId && <> Your study ID: <code>{study.studyId}</code> (keep it if you may want to withdraw later).</>}</>
      : <>You are <strong>not taking part</strong> in the research study. Nothing is saved for research.</>}</p>
    <div className="personality-study-actions">
      {/* Once answers are saved, the only way out is withdrawing (which deletes them), never a silent "No". */}
      {!(study.decision === 'yes' && study.studyId) &&
        <button type="button" className="button button-secondary" disabled={busy} onClick={() => onChange({ ...study, decision: null })}>Change</button>}
      {study.decision === 'yes' && <button type="button" className="button button-secondary" disabled={busy} onClick={withdraw}>Withdraw from the study</button>}
    </div>
    {error && <p className="error-message" role="alert">{error}</p>}
  </section>

  return <section className="card personality-study" aria-labelledby="personality-study-title">
    <h2 id="personality-study-title">{info.title}</h2>
    <p className="muted">{info.summary}</p>
    <details>
      <summary>Read the full information</summary>
      <ul>{info.points.map(p => <li key={p}>{p}</li>)}</ul>
      <p className="muted">{info.contact}</p>
    </details>
    <div className="personality-study-context">
      {info.context_questions.map(q => <label key={q.id}><span>{q.label}</span>
        <select value={context[q.id] ?? ''} onChange={e => setContext(c => ({ ...c, [q.id]: e.target.value }))}>
          <option value="" disabled>Choose…</option>
          {q.options.map(o => <option key={o}>{o}</option>)}
        </select>
      </label>)}
    </div>
    <label className="personality-study-agree">
      <input type="checkbox" checked={agreed} onChange={e => setAgreed(e.target.checked)} /> {info.agree_label}
    </label>
    <div className="personality-study-actions">
      <button type="button" className="button-ai" disabled={!agreed || !complete}
        onClick={() => onChange({ decision: 'yes', version: info.version, context, studyId: study?.studyId ?? null })}>Take part</button>
      <button type="button" className="button button-secondary" onClick={() => onChange({ decision: 'no' })}>No thanks</button>
    </div>
    {agreed && !complete && <p className="personality-hint">Answer the three background questions to take part.</p>}
  </section>
}

// Shown when the profile was saved for the student's CV: Career prediction now uses it.
function SavedForCareers({ candidateId }) {
  useEffect(() => { setPersonalityChoice(candidateId, 'fill') }, [candidateId])
  return <section className="card personality-next" role="status">
    <span className="personality-next-icon" aria-hidden="true"><Icon name="check" size={20} /></span>
    <div><h2>Your personality is saved</h2>
      <p className="muted">Your career matches will now use your CV and these personality results.</p></div>
    <Link className="button" to="/component03">See my career matches <Icon name="arrow" size={16} /></Link>
  </section>
}

// One piece of evidence behind a trait (explain.py), described in the student's own terms.
function evidenceText(e, answered) {
  if (e.kind === 'statement') return <>You answered <strong>{e.answer}</strong> to “{e.text}”</>
  if (e.kind === 'scenario') return <>{e.topic}: you chose “{e.choice_text}”</>
  if (e.kind === 'answer') {
    const q = answered[e.answer_index]
    return <>Your answer about <strong>{q ? q.label.toLowerCase() : 'your work'}</strong>{e.words?.length ? <> (words such as {e.words.map(w => `“${w}”`).join(', ')})</> : null}</>
  }
  if (e.kind === 'style') return <>Your writing style: {e.label.charAt(0).toLowerCase() + e.label.slice(1)}</>
  return e.label
}

const EVIDENCE_SOURCE = { questionnaire: 'Questionnaire', situational_judgement: 'Scenario', text: 'Writing' }

function TraitEvidence({ trait, explanation, answered }) {
  const items = explanation?.top_evidence ?? []
  if (!items.length) return null
  const largest = Math.max(...items.map(e => e.impact)) || 1
  return <details className="personality-why">
    <summary>Why this score?</summary>
    <p className="muted">The answers that moved your {trait.name} score most, strongest first. ↑ raises the score, ↓ lowers it.</p>
    <ol>
      {items.map((e, i) => <li key={i}>
        <span className={`personality-why-direction is-${e.direction}`} aria-label={e.direction === 'raises' ? 'Raises the score' : 'Lowers the score'}>{e.direction === 'raises' ? '↑' : '↓'}</span>
        <span className="personality-why-text"><small>{EVIDENCE_SOURCE[e.source]}</small>{evidenceText(e, answered)}</span>
        <span className="personality-why-bar" aria-hidden="true"><span style={{ width: `${Math.max(8, Math.round(100 * e.impact / largest))}%` }} /></span>
      </li>)}
    </ol>
  </details>
}

function FinalProfile({ draft, studyInfo, onStudySaved }) {
  // Only send the parts that were completed and scored.
  const texts = QUESTIONS.map(q => draft.text[q.id] || '').filter(a => a.trim())
  const answered = QUESTIONS.filter(q => (draft.text[q.id] || '').trim())     // same order as texts
  const payload = {
    questionnaire: draft.questionnaire ? draft.likert : null,
    sjt: draft.sjt ? draft.choices : null,
    answers: draft.writing ? texts : null,
  }
  // Research participation travels with the request (only after consent, with the current information version).
  const s = draft.study
  const study = studyInfo?.open && s?.decision === 'yes' && s.version === studyInfo.version
    ? { consent: true, consent_version: s.version, context: s.context, study_id: s.studyId ?? null } : null
  // The same answers always give the same profile, so a revisit reuses it; "Recalculate" asks again.
  // The study ID is left out of the key: saving it after the first request must not trigger a second one.
  const cacheKey = `c02:assess:${JSON.stringify({ ...payload, study: study && { ...study, study_id: undefined } })}`
  const [result, setResult] = useState(() => peek(cacheKey) ?? null)
  const [fresh] = useState(() => !hasCached(cacheKey))
  const [loading, setLoading] = useState(() => !hasCached(cacheKey))
  const [error, setError] = useState('')
  const [reload, setReload] = useState(0)

  useEffect(() => {
    if (reload === 0 && hasCached(cacheKey)) { setResult(peek(cacheKey)); return undefined }
    let active = true
    setLoading(true)
    setError('')
    cached(cacheKey, () => assessProfile({ ...payload, study })).then(r => {
      if (r.study_id && r.study_id !== s?.studyId) onStudySaved(r.study_id)
      if (active) setResult(r)
    })
      .catch(err => { if (active) setError(err.message) })
      .finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [cacheKey, reload]) // eslint-disable-line react-hooks/exhaustive-deps -- payload is encoded in cacheKey

  const recalculate = () => setReload(v => v + 1)
  if (loading && !result) return <PageLoader variant="personality" label="Combining your answers, choices and writing…" skeleton={<SkeletonDashboard cards={2} />} />
  if (error) return <ErrorState title="We could not build your profile" message={error} onRetry={recalculate} />

  const c = result.consistency
  const used = Object.keys(result.sources).map(s => SOURCE_LABELS[s]).join(', ')
  return <div className={`personality-final ${fresh ? 'fx-stagger' : ''}`} aria-busy={loading}>
    {result.saved_for_candidate && <SavedForCareers candidateId={result.saved_for_candidate} />}
    {result.study_status === 'saved' && <p className="card personality-study is-compact" role="status">
      Your answers are saved anonymously for the research study under ID <code>{result.study_id}</code>. Thank you for taking part.</p>}
    {result.study_status === 'consent_outdated' && <p className="personality-warning" role="alert">
      The study information has changed. Please read it again and confirm above if you still want to take part.</p>}
    <section className="card personality-pcs">
      <div>
        <p className="eyebrow">PERSONALITY CONSISTENCY SCORE</p>
        {c ? <>
          <div className="personality-pcs-score"><strong>{Math.round(c.score * 100)}</strong><span>/100</span><span className={`personality-band personality-band-${c.band.label.toLowerCase()}`}>{c.band.label}</span></div>
          <p>{c.band.meaning}</p>
          {c.flagged_traits.length
            ? <p className="muted">Traits to discuss: <strong>{c.flagged_traits.map(t => TRAITS.find(x => x.code === t).name).join(', ')}</strong></p>
            : <p className="muted">No trait shows a large difference between your sources.</p>}
        </> : <p className="muted">Complete the questionnaire and at least one of the other two parts to get a consistency score.</p>}
      </div>
      <dl className="personality-pcs-meta">
        <div><dt>Based on</dt><dd>{used}</dd></div>
        {c && <div><dt>Flag threshold</dt><dd>difference ≥ {Math.round(c.threshold * 100)}</dd></div>}
        <div><dt>Method</dt><dd>Confidence-weighted fusion v{result.fusion_version}</dd></div>
      </dl>
    </section>

    <section className="card">
      <h2>Your combined Big Five profile</h2>
      <p className="muted">Each trait combines how you describe yourself with how you responded in scenarios and writing, weighted by how reliable each part is.
        Your questionnaire and writing are compared with a large reference group (70 means higher than about 70% of people), so the two can be compared fairly.</p>
      {TRAITS.map(trait => {
        const value = result.traits[trait.code]
        const pt = c?.per_trait[trait.code]
        return <div key={trait.code} className={`personality-trait personality-final-trait ${pt?.flagged ? 'is-flagged' : ''}`}>
          <div className="personality-trait-heading">
            <div><h3>{trait.name} {pt?.flagged && <span className="personality-flag">Sources disagree</span>}</h3><small>{describe(trait, value)}</small></div>
          </div>
          <div className="personality-source">
            <span>Combined</span>
            <Meter value={value} variant="questionnaire" label={`${trait.name} combined: ${Math.round(value * 100)} out of 100`} />
            <strong>{Math.round(value * 100)}<small className="is-inline">/100</small></strong>
          </div>
          {pt && <p className="personality-final-detail">
            You rated yourself <strong>{Math.round(pt.questionnaire * 100)}</strong>; your scenarios and writing suggest <strong>{Math.round(pt.behavioural * 100)}</strong>
            {' '}(difference {Math.round(pt.divergence * 100)}).
            {pt.flagged && <> {pt.direction === 'self-report higher'
              ? `You describe yourself as more ${trait.more} than your responses show.`
              : `Your responses show you as more ${trait.more} than you describe yourself.`}</>}
          </p>}
          <TraitEvidence trait={trait} explanation={result.explanations?.[trait.code]} answered={answered} />
        </div>
      })}
      {result.notes.map(n => <p key={n} className="personality-warning">{n}</p>)}
      <div className="personality-final-actions">
        <ReloadButton onClick={recalculate} loading={loading} label="Recalculate" loadingLabel="Recalculating…" />
      </div>
      <details className="personality-json">
        <summary>Profile JSON sent to career prediction (Component 3)</summary>
        <pre>{JSON.stringify(result, null, 2)}</pre>
      </details>
    </section>
  </div>
}

export default function PersonalityProfile() {
  // Arrived from the CV upload pop-up ("Fill personality analysis").
  const fromCv = Boolean(useLocation().state?.fromCv)
  const [draft, setDraft] = useState(() => ({ stage: 'questionnaire', likert: {}, text: {}, choices: {}, questionnaire: null, writing: null, sjt: null, ...loadDraft() }))
  useEffect(() => saveDraft(draft), [draft])
  const update = patch => setDraft(prev => ({ ...prev, ...patch }))
  const answer = field => (id, v) => setDraft(prev => ({ ...prev, [field]: { ...prev[field], [id]: v } }))
  // Clears a part's answers and its scored result; the effect above also saves this to sessionStorage.
  const reset = (field, part) => () => update({ [field]: {}, [part]: null })
  const hasAnswers = (field, part) => Boolean(draft[part]) || Object.values(draft[field]).some(v => String(v).trim())

  const [studyInfo, setStudyInfo] = useState(() => peek('c02:study') ?? null)
  useEffect(() => { cached('c02:study', getStudy).then(setStudyInfo).catch(() => setStudyInfo(null)) }, [])
  const setStudy = study => update({ study })

  const { questionnaire, writing, sjt } = draft
  const sources = [questionnaire, sjt, writing].filter(Boolean).length

  return <div className="page accent-personality">
    {fromCv && <div className="card personality-from-cv" role="note">
      <span className="personality-next-icon" aria-hidden="true"><Icon name="document" size={18} /></span>
      <p><strong>Your CV is analysed.</strong> Complete the parts below (at least the questionnaire), then open <strong>Your profile</strong> to save it. Your career matches will then use your CV and your personality.</p>
      <Link className="button button-secondary" to="/component03">Skip for now</Link>
    </div>}
    <div className="page-heading">
      <div><p className="eyebrow">COMPONENT 02 / CAREER INTELLIGENCE</p><h1>Discover your work personality</h1><p className="page-description">Understand your personality traits, behavioural patterns and decision-making style to find careers that fit you.</p></div>
      <span className="component-icon"><Icon name="personality" size={28} /></span>
    </div>

    <nav className="card personality-stages" aria-label="Assessment stages" id="personality-stage">
      {STAGES.map((stage, i) => {
        const isFinal = stage.id === 'final'
        const locked = isFinal && !sources
        const done = !isFinal && draft[stage.id]
        return <button key={stage.id} type="button" disabled={!stage.ready || locked} aria-current={draft.stage === stage.id ? 'step' : undefined}
          className={draft.stage === stage.id ? 'is-active' : ''} onClick={() => update({ stage: stage.id })}>
          <span className="step-number">0{i + 1}</span>
          <span><strong>{stage.name}</strong><small>{stage.detail}</small></span>
          <span className={`status ${done || (isFinal && !locked) ? 'status-ai' : 'status-neutral'}`}>
            {!stage.ready ? 'Coming soon' : isFinal ? (locked ? 'Locked' : 'View') : done ? <><Icon name="check" size={13} /> Done</> : 'To do'}
          </span>
        </button>
      })}
    </nav>

    {studyInfo?.open && <StudyConsent key={draft.study?.decision ?? 'undecided'} info={studyInfo} study={draft.study} onChange={setStudy} />}

    {/* The profile comes first in the DOM so it sits above the form on one-column layouts;
        on wide screens CSS places it in the right column. */}
    {draft.stage === 'final' && sources ? <FinalProfile draft={draft} studyInfo={studyInfo} onStudySaved={studyId => setDraft(prev => ({ ...prev, study: { ...prev.study, studyId } }))} /> : <div className="personality-layout">
      <section className="card personality-results" aria-live="polite">
        <h2>Your profile so far</h2>
        {!sources ? <div className="personality-empty">
          <span className="component-icon"><Icon name="pulse" size={24} /></span>
          <p className="muted">Complete any of the three parts to see your Big Five profile here.</p>
        </div> : <>
          <div className="personality-legend">
            {questionnaire && <span><i className="personality-key-questionnaire" />Your answers · questionnaire</span>}
            {sjt && <span><i className="personality-key-sjt" />Your choices · scenarios · <span className="personality-badge">Draft scoring key</span></span>}
            {writing && <span><i className="personality-key-writing" />Your writing · <span className="personality-badge">Text-only · low reliability</span></span>}
          </div>
          {questionnaire?.warnings?.map(w => <p key={w} className="personality-warning" role="alert">{w}</p>)}
          {TRAITS.map(trait => <TraitRow key={trait.code} trait={trait} level={questionnaire?.traits[trait.code]} choices={sjt?.traits[trait.code]} writing={writing?.traits[trait.code]} />)}
          <p className="personality-note"><Icon name="check" size={15} />
            {sources === 3
              ? 'All three parts are complete. Open 04 Your profile for your combined result and consistency score.'
              : `${sources} of 3 parts complete. Finish the others so your answers, choices and writing can be compared.`}
          </p>
          {sources === 3 && <button type="button" className="button-ai personality-see-profile" onClick={() => update({ stage: 'final' })}>See my combined profile <Icon name="arrow" size={16} /></button>}
        </>}
      </section>

      {draft.stage === 'writing'
        ? <Writing answers={draft.text} onAnswer={answer('text')} onScored={r => update({ writing: r })}
          canReset={hasAnswers('text', 'writing')} onReset={reset('text', 'writing')} />
        : draft.stage === 'sjt'
          ? <Scenarios answers={draft.choices} onAnswer={answer('choices')} onScored={r => update({ sjt: r })}
            canReset={hasAnswers('choices', 'sjt')} onReset={reset('choices', 'sjt')} />
          : <Questionnaire answers={draft.likert} onAnswer={answer('likert')} onScored={r => update({ questionnaire: r })}
            canReset={hasAnswers('likert', 'questionnaire')} onReset={reset('likert', 'questionnaire')} />}
    </div>}
  </div>
}
