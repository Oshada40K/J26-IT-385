// "Fits me / doesn't fit me" feedback and the short user study. Saved only when the signed-in user
// has research consent on in their Profile; the backend stores a pseudonym, never name or email.
import { createContext, useCallback, useContext, useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import Icon from '../../components/Icon.jsx'
import { API_BASE_URL } from '../../api/client.js'
import { supabase } from '../../auth/supabaseClient.js'
import { signInProvider } from '../profile/profileApi.js'
import { Section } from './c3Ui.jsx'

async function call(path, { method = 'GET', json, params } = {}) {
  const headers = {}
  if (signInProvider() === 'google' && supabase) {
    const { data } = await supabase.auth.getSession()
    if (data.session?.access_token) headers.Authorization = `Bearer ${data.session.access_token}`
  }
  if (json !== undefined) headers['Content-Type'] = 'application/json'
  const query = params ? `?${new URLSearchParams(params)}` : ''
  const response = await fetch(`${API_BASE_URL}/api/auth/career-research${path}${query}`,
    { method, credentials: 'include', headers, body: json === undefined ? undefined : JSON.stringify(json) })
  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    const error = new Error(typeof data.detail === 'string' ? data.detail : 'Could not save. Please try again.')
    error.status = response.status
    throw error
  }
  return data
}

// ---------- Feedback (thumbs on each recommended career) ----------
const FeedbackContext = createContext(null)

export function FeedbackProvider({ candidateId, children }) {
  const [state, setState] = useState({ consent: null, items: {}, signedIn: true, error: null })
  useEffect(() => {
    if (!candidateId) return
    call('/feedback', { params: { candidate_id: candidateId } })
      .then(data => setState({ consent: data.consent, items: data.items, signedIn: true, error: null }))
      .catch(err => setState(prev => ({ ...prev, signedIn: err.status !== 401, consent: false })))
  }, [candidateId])
  const vote = useCallback(async (job, verdict) => {
    const previous = state.items[job.job]
    const next = previous === verdict ? 'clear' : verdict
    setState(prev => { const items = { ...prev.items }; if (next === 'clear') delete items[job.job]; else items[job.job] = next; return { ...prev, items, error: null } })
    try {
      await call('/feedback', { method: 'PUT', json: { candidate_id: candidateId, job: job.job, ranking: job.ranking, fit_score: job.score, verdict: next } })
    } catch (err) {
      setState(prev => ({ ...prev, items: { ...prev.items, [job.job]: previous }, error: err.message }))
    }
  }, [candidateId, state.items])
  return <FeedbackContext.Provider value={{ ...state, vote }}>{children}</FeedbackContext.Provider>
}

export function FeedbackButtons({ job }) {
  const context = useContext(FeedbackContext)
  if (!context || !context.consent) return null
  const current = context.items[job.job]
  return <span className="c3-feedback" role="group" aria-label={`Does ${job.job} fit you?`}>
    <button type="button" className={current === 'fits' ? 'is-on up' : ''} aria-pressed={current === 'fits'}
      title="Fits me" onClick={() => context.vote(job, 'fits')}>👍<span className="sr-only">Fits me</span></button>
    <button type="button" className={current === 'not_fit' ? 'is-on down' : ''} aria-pressed={current === 'not_fit'}
      title="Doesn't fit me" onClick={() => context.vote(job, 'not_fit')}>👎<span className="sr-only">Doesn't fit me</span></button>
  </span>
}

export function FeedbackNote() {
  const context = useContext(FeedbackContext)
  if (!context || context.consent === null) return null
  if (context.error) return <p className="c3-note" role="alert">{context.error}</p>
  if (!context.signedIn) return null
  return context.consent
    ? <p className="c3-note">Tell us if each career fits you (👍 / 👎). Answers are saved for research under a pseudonym; you can withdraw consent in your Profile at any time.</p>
    : <p className="c3-note">Want to rate these careers for the research? <Link to="/profile" className="c3-market-link">Turn on research consent in your Profile <Icon name="arrow" size={13} /></Link></p>
}

// ---------- User study ----------
const SECTIONS = [
  ['why', 'Why this career'], ['why_not', 'Why not another career'], ['dream_career', 'Your dream career'],
  ['what_if', 'What-if changes'], ['confidence', 'Confidence ranges'], ['market', 'Fit vs market demand'],
  ['trust', 'Explanation trust checks'], ['sandbox', 'Skill sandbox'], ['career_map', 'Career map'],
]
const MEASURES = [['clarity', 'Clear', 'I understood what this section showed'], ['trust', 'Trustworthy', 'I trust the information'],
  ['usefulness', 'Useful', 'It helps me decide about my career']]

export function StudySection() {
  const [state, setState] = useState({ loading: true, consent: null, answers: {}, signedIn: true })
  const [section, setSection] = useState(SECTIONS[0][0])
  const [form, setForm] = useState({ clarity: 0, trust: 0, usefulness: 0, comment: '' })
  const [status, setStatus] = useState('')
  useEffect(() => {
    call('/study').then(data => setState({ loading: false, consent: data.consent, answers: data.answers, signedIn: true }))
      .catch(err => setState({ loading: false, consent: false, answers: {}, signedIn: err.status !== 401 }))
  }, [])
  useEffect(() => {
    const saved = state.answers[section]
    setForm(saved ? { clarity: saved.clarity, trust: saved.trust, usefulness: saved.usefulness, comment: saved.comment || '' }
      : { clarity: 0, trust: 0, usefulness: 0, comment: '' })
    setStatus('')
  }, [section, state.answers])
  if (state.loading || !state.signedIn) return null
  const done = Object.keys(state.answers).length
  const ready = form.clarity && form.trust && form.usefulness

  async function save(event) {
    event.preventDefault()
    setStatus('saving')
    try {
      await call('/study', { method: 'PUT', json: { section, ...form, comment: form.comment || null } })
      setState(prev => ({ ...prev, answers: { ...prev.answers, [section]: { ...form } } }))
      setStatus('saved')
      const next = SECTIONS.find(([key]) => key !== section && !state.answers[key])
      if (next) setTimeout(() => setSection(next[0]), 700)
    } catch (err) { setStatus(err.message) }
  }

  return <Section id="c3-study" className="c3-card c3-full c3-study">
    <div className="c3-card-head">
      <div><h3>Help the research</h3>
        <p className="c3-card-sub">Rate how clear, trustworthy and useful each part of this page was. It takes about two minutes.</p></div>
      <span className="c3-whynot-badge"><Icon name="spark" size={14} /> {done} of {SECTIONS.length} rated</span>
    </div>
    {!state.consent
      ? <p className="c3-note">The study only saves answers from people who agreed to research use. <Link to="/profile" className="c3-market-link">Turn on research consent in your Profile <Icon name="arrow" size={13} /></Link></p>
      : <form className="c3-study-form" onSubmit={save}>
        <div className="c3-whynot-picks" role="group" aria-label="Section to rate">
          {SECTIONS.map(([key, label]) => <button key={key} type="button" aria-pressed={section === key}
            className={`c3-whynot-pick c3-goal-pick ${section === key ? 'is-on' : ''}`} onClick={() => setSection(key)}>
            {state.answers[key] && <Icon name="check" size={13} />} {label}</button>)}
        </div>
        {MEASURES.map(([key, label, hint]) => <fieldset key={key} className="c3-likert">
          <legend><strong>{label}</strong><span>{hint}</span></legend>
          <div>{[1, 2, 3, 4, 5].map(value => <label key={value} className={form[key] === value ? 'is-on' : ''}>
            <input type="radio" name={key} value={value} checked={form[key] === value} onChange={() => setForm(f => ({ ...f, [key]: value }))} />
            <span>{value}</span></label>)}
            <small>1 = strongly disagree · 5 = strongly agree</small></div>
        </fieldset>)}
        <label className="c3-study-comment">Comment (optional)
          <textarea maxLength={500} rows={2} value={form.comment} onChange={event => setForm(f => ({ ...f, comment: event.target.value }))} /></label>
        <div className="c3-study-actions">
          <button type="submit" className="c3-study-save" disabled={!ready || status === 'saving'}>{status === 'saving' ? 'Saving…' : 'Save rating'}</button>
          {status === 'saved' && <span className="c3-study-ok" role="status"><Icon name="check" size={14} /> Saved</span>}
          {status && status !== 'saved' && status !== 'saving' && <span className="c3-note" role="alert">{status}</span>}
        </div>
      </form>}
  </Section>
}
