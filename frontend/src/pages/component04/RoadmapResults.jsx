// Owner: Dewmi - Component 04: explainable results for a Career Readiness Assessment, arranged in tabs.
// Dashboard, skill gaps, confidence, learning style, priorities, the adaptive roadmap (roadmap steps with the
// learning coach's lessons inside), resources and roadmap updates. All values come from the C4 analysis and plan APIs.
import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import Icon from '../../components/Icon.jsx'
import { ErrorState, PageLoader, ReloadButton, SkeletonRoadmap, SkeletonSkillGap } from '../../components/loading/index.js'
import { cached, candidateKey, hasCached, peek, prime } from '../../api/resourceCache.js'
import { C3TopJobs, c3SourceText, fallbackText } from './C3Career.jsx'
import { Activity, CoachRules, NextActivityCard, Prompt, QuestionForm, RoadmapEvents, SKILL_STATUS, SkillLessons,
  activityRequest, lessonTotals, lessonsBySkill, useLearningPlan } from './LearningCoach.jsx'
import { certificateCourses, deleteEvidence, generateLessons, getAnalysis, getCareerCheck, hasCvSession, listEvidence,
  openCertificateCheck, recheckEvidence, submitCertificateCheck, submitEvidence } from './assessmentApi.js'
import { evidenceSourceText, lessonTone, placeLabels, priorityReason, readinessDrivers, statusTone } from './resultsUi.js'
import './RoadmapResults.css'

const STATUS = {
  gap: 'Gap', unverified: 'Claimed – Not Verified', review: 'Review', met: 'Met', prerequisite: 'Prerequisite',
}
// The same chip (label and colour) for a status on every tab. Severity is shown for gaps when asked.
function StatusChip({ status, severity, showSeverity = false }) {
  const withSeverity = showSeverity && status === 'gap' && severity && severity !== 'none'
  return <span className={`c4r-status tone-${statusTone(status, severity)}`}>{STATUS[status] || status}{withSeverity ? ` · ${severity}` : ''}</span>
}
function LessonChip({ status }) {
  return <span className={`c4r-status tone-${lessonTone(status)}`}>{SKILL_STATUS[status] || status}</span>
}
// "How is this calculated?" / "Why?": longer explanations, closed until the student opens them.
function More({ summary, children, className = '' }) {
  return <details className={`c4r-breakdown c4r-more ${className}`}><summary>{summary}</summary>{children}</details>
}
const FACTOR_CLASS = ['f1', 'f2', 'f3', 'f4', 'f5']
const formatDate = value => value ? new Date(value).toLocaleString('en-GB', { dateStyle: 'medium', timeStyle: 'short' }) : '—'
const signed = value => `${value >= 0 ? '+' : '−'}${Math.abs(value).toFixed(1)}`

function formatValue(term) {
  if (term.unit === 'percent') return `${Math.round(term.value * 100)}%`
  if (term.unit === 'number') return term.value.toFixed(1)
  return String(Math.round(term.value))
}

function LevelBar({ current, required }) {
  return <span className="c4r-level" role="img" aria-label={`CV evidence level ${current} of 5; required level ${required} of 5`}>
    {[1, 2, 3, 4, 5].map(level => <span key={level} className={`${level <= current ? 'filled' : ''} ${level === required ? 'target' : ''}`} />)}
  </span>
}

function ScoreRing({ score }) {
  const radius = 52
  const circumference = 2 * Math.PI * radius
  return <svg className="c4r-ring" viewBox="0 0 128 128" role="img" aria-label={`Readiness score ${Math.round(score)} out of 100`}>
    <circle cx="64" cy="64" r={radius} className="c4r-ring-track" />
    <circle cx="64" cy="64" r={radius} className="c4r-ring-value" strokeDasharray={circumference}
      strokeDashoffset={circumference * (1 - score / 100)} transform="rotate(-90 64 64)" />
    <text x="64" y="62" textAnchor="middle" className="c4r-ring-score">{Math.round(score)}</text>
    <text x="64" y="82" textAnchor="middle" className="c4r-ring-max">/ 100</text>
  </svg>
}

function Readiness({ readiness, assessment }) {
  const previous = assessment.previous?.readiness_score
  const { helped, held } = readinessDrivers(readiness)
  return <section className="card c4r-section" aria-labelledby="c4r-readiness">
    <div className="c4r-section-title"><h2 id="c4r-readiness">Career readiness score</h2></div>
    <div className="c4r-readiness">
      <div className="c4r-score">
        <ScoreRing score={readiness.score} />
        <span className={`c4r-band band-${readiness.band.toLowerCase().replace(/\s+/g, '-')}`}>{readiness.band}</span>
        {previous != null && <small className="c4r-delta">{signed(readiness.score - previous)} since your previous assessment</small>}
        {readiness.potential_score != null && <p className="c4r-potential">Up to {readiness.potential_score}/100 if you verify: {readiness.potential_skills.join(', ')}</p>}
      </div>
      <div className="c4r-readiness-text">
        {(helped.length > 0 || held.length > 0) && <p className="c4r-drivers">
          {helped.length > 0 && <span><strong>Helped by:</strong> {helped.join(', ')}</span>}
          {helped.length > 0 && held.length > 0 && <span className="c4r-sep" aria-hidden="true">·</span>}
          {held.length > 0 && <span><strong>Held back by:</strong> {held.join(', ')}</span>}
        </p>}
        <p className="c4r-caution"><Icon name="spark" size={15} />Not a probability of getting a job.</p>
        <details className="c4r-breakdown">
          <summary>How this score was calculated</summary>
          <p className="c4r-summary">{readiness.summary}</p>
          <p className="muted">This score summarises the evidence available for this career. It is not a probability of getting a job.</p>
          <p className="muted">{readiness.formula}</p>
          <div className="table-scroll"><table>
            <thead><tr><th>Factor</th><th>Your value</th><th>Coefficient</th><th>Points</th></tr></thead>
            <tbody>
              <tr><td>Model intercept (starting value)</td><td>—</td><td>—</td><td className="c4r-points">{signed(readiness.intercept)}</td></tr>
              {readiness.groups.map(group => [
                <tr key={group.name} className="c4r-group-row"><td colSpan={3}>{group.name}</td><td className="c4r-points">{signed(group.points)}</td></tr>,
                ...group.terms.map(term => <tr key={term.feature}>
                  <td>{term.label}</td><td>{formatValue(term)}</td><td>{term.coefficient.toFixed(2)}</td>
                  <td className={`c4r-points ${term.points >= 0 ? 'is-positive' : 'is-negative'}`}>{signed(term.points)}</td>
                </tr>),
              ])}
              <tr className="c4r-total-row"><td colSpan={3}>Total (limited to 0–100)</td><td className="c4r-points">{readiness.score.toFixed(1)}</td></tr>
            </tbody>
          </table></div>
          <p className="muted">Bands: {readiness.bands.map(b => `${b.band} ${b.range}`).join(' · ')}</p>
        </details>
      </div>
    </div>
  </section>
}

const PROOF_TYPES = [
  { value: 'github', label: 'GitHub repository', hint: 'https://github.com/<owner>/<repo> – a repository you own or contributed to' },
  { value: 'certificate_link', label: 'Certificate link', hint: 'For example a Credly, Coursera or Microsoft Learn link (the page is never opened)' },
  { value: 'certificate_file', label: 'Certificate file', hint: 'PDF, PNG or JPG, up to 5 MB' },
]
const MAX_PROOF_BYTES = 5 * 1024 * 1024

// Optional proof for a claimed skill. The roadmap never waits for it.
function ProofModal({ skill, onClose, onSubmitted }) {
  const [type, setType] = useState('github')
  const [url, setUrl] = useState('')
  const [file, setFile] = useState(null)
  const [description, setDescription] = useState('')
  const [courses, setCourses] = useState(null)              // { check_available, courses } for certificates
  const [resourceId, setResourceId] = useState('')
  const [error, setError] = useState('')
  const [saving, setSaving] = useState(false)
  const isFile = type === 'certificate_file'
  const isCertificate = type !== 'github'
  const id = `c4r-proof-${skill.skill_id}`

  useEffect(() => {
    let active = true
    certificateCourses(skill.skill_id).then(data => { if (active) setCourses(data) }).catch(() => { if (active) setCourses(null) })
    return () => { active = false }
  }, [skill.skill_id])

  useEffect(() => {
    const onKey = event => { if (event.key === 'Escape') onClose() }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [onClose])

  async function handleSubmit(event) {
    event.preventDefault()
    if (isFile && !file) return setError('Choose a certificate file (PDF, PNG or JPG).')
    if (isFile && file.size > MAX_PROOF_BYTES) return setError('The file is larger than 5 MB.')
    if (!isFile && !/^https:\/\/\S+$/.test(url.trim())) return setError('The link must be a full https:// address.')
    setSaving(true)
    setError('')
    try {
      onSubmitted(await submitEvidence(skill.skill_id, type, isFile ? null : url.trim(),
        { file: isFile ? file : null, description: description.trim(), resourceId: isCertificate ? resourceId : '' }))
    } catch (err) {
      setError(err.message)                                  // validation messages from the API
      setSaving(false)
    }
  }

  return <div className="c4r-modal-backdrop" onMouseDown={event => { if (event.target === event.currentTarget) onClose() }}>
    <div className="card c4r-modal" role="dialog" aria-modal="true" aria-labelledby={`${id}-title`}>
      <h3 id={`${id}-title`}>Add proof for {skill.skill_name}</h3>
      <p className="muted">Optional. A GitHub repository that is yours and uses this skill gives a provisional level of 3/5. A certificate (link or file) is uploaded, not verified: it counts only after you pass the system's certificate check, or when a reviewer or Component 01 confirms it.</p>
      {type === 'github' && <p className="muted">We compare the repository owner and contributors with the GitHub username in your Component 01 CV upload, then look for signs of {skill.skill_name} in its languages, topics, README and files.</p>}
      {isCertificate && courses && !courses.check_available && <p className="c4r-note">There is no certificate check for {skill.skill_name} in C4 yet, so a certificate counts only when a reviewer approves it or your updated CV shows the skill. A GitHub repository can count now.</p>}
      <form className="c4r-evidence-form" onSubmit={handleSubmit} noValidate>
        <fieldset>
          <legend>Type of proof</legend>
          {PROOF_TYPES.map((option, i) => <label key={option.value} className="c4r-radio">
            <input type="radio" name={`${id}-type`} value={option.value} checked={type === option.value} autoFocus={i === 0}
              onChange={() => { setType(option.value); setError('') }} />
            <span><strong>{option.label}</strong><small>{option.hint}</small></span>
          </label>)}
        </fieldset>
        {isFile
          ? <><label htmlFor={`${id}-file`}>Certificate file</label>
            <input id={`${id}-file`} type="file" accept=".pdf,.png,.jpg,.jpeg,application/pdf,image/png,image/jpeg"
              onChange={event => { setFile(event.target.files?.[0] || null); setError('') }} /></>
          : <><label htmlFor={`${id}-url`}>Link</label>
            <input id={`${id}-url`} type="url" value={url} placeholder="https://" aria-invalid={Boolean(error)}
              aria-describedby={error ? `${id}-error` : undefined} onChange={event => { setUrl(event.target.value); setError('') }} /></>}
        {isCertificate && courses?.courses?.length > 0 && <>
          <label htmlFor={`${id}-course`}>Course this certificate is from <small className="muted">(optional)</small></label>
          <select id={`${id}-course`} value={resourceId} onChange={event => setResourceId(event.target.value)}>
            <option value="">Not listed / not sure (the check covers Beginner topics)</option>
            {courses.courses.map(c => <option key={c.resource_id} value={c.resource_id}>{c.title} · {c.level} {c.type}</option>)}
          </select>
          <small className="muted">The course's level sets which topics the certificate check covers (it counts at most 3/5).</small>
        </>}
        <label htmlFor={`${id}-description`}>Description <small className="muted">(optional)</small></label>
        <textarea id={`${id}-description`} rows={2} maxLength={500} value={description} onChange={event => setDescription(event.target.value)}
          placeholder="What does this show about your skill?" />
        {error && <p className="c4-field-error" id={`${id}-error`} role="alert">{error}</p>}
        <div className="c4r-actions c4r-modal-actions">
          <button type="button" className="button-secondary" onClick={onClose}>Cancel</button>
          <button type="submit" disabled={saving}>{saving ? 'Checking…' : 'Submit'}</button>
        </div>
      </form>
    </div>
  </div>
}

function EvidenceBadge({ skill, onRetry }) {
  const status = skill.evidence_status
  if (status === 'pending') return <div className="c4r-evidence-status is-pending">
    <span>Proof submitted – not counted yet</span>
    {skill.evidence_detail && <small className="c4r-evidence-reason">{skill.evidence_detail} See “My evidence” below.</small>}
  </div>
  if (status === 'provisional') return <p className="c4r-evidence-status is-provisional">Counts provisionally ({Math.round(skill.evidence_level ?? 0)}/5, not verified)</p>
  if (status === 'verified') return <p className="c4r-evidence-status is-verified">✓ Verified</p>
  if (status === 'rejected') return <div className="c4r-evidence-status is-rejected">
    <span>Proof not accepted: {skill.evidence_detail || 'it could not be matched to this skill.'}</span>
    <button type="button" className="button-secondary" onClick={onRetry}>Try again</button>
  </div>
  return null
}

function SkillGaps({ gaps, onEvidenceChange }) {
  const { summary, skills } = gaps
  const [proofSkill, setProofSkill] = useState(null)
  const canAddProof = hasCvSession()
  return <section className="card c4r-section" aria-labelledby="c4r-gaps">
    <div className="c4r-section-title"><h2 id="c4r-gaps">Skill gap analysis</h2></div>
    <p className="c4r-lead">CV evidence vs. what this career needs.</p>
    <More summary="How is this calculated?">
      <p className="muted">Your CV evidence (Component 01) compared with the O*NET requirements for this career. Self-ratings are shown alongside but never count as proficiency.</p>
    </More>
    <ul className="c4r-counts" aria-label="Skill counts">
      <li className="tone-critical"><strong>{summary.gaps + (summary.unverified || 0)}</strong> gaps ({summary.critical} critical)</li>
      <li className="tone-moderate"><strong>{summary.review}</strong> to review</li>
      <li className="tone-met"><strong>{summary.met}</strong> met</li>
      <li><strong>{summary.required}</strong> required skills</li>
    </ul>
    <div className="c4r-skill-cols" aria-hidden="true"><span>Skill</span><span>CV level → needed</span><span>Your rating</span><span>Status</span></div>
    <div className="c4r-skill-list">
      {skills.map(skill => <article key={skill.skill_id} className={`c4r-skill tone-${statusTone(skill.status, skill.severity)}`}>
        {/* The row is the toggle: clicking it opens the skill's details. */}
        <details className="c4r-row-more">
          <summary className="c4r-skill-row" title="Show details">
            <h3>{skill.skill_name}</h3>
            <span className="c4r-skill-level"><LevelBar current={skill.current_level} required={skill.required_level} />
              <small>{skill.current_level}/5 → {skill.required_level}/5</small></span>
            <span className="c4r-skill-rating">{skill.not_studied ? 'Not studied' : skill.self_rating == null ? 'Not rated' : `Rated ${skill.self_rating}/5`}</span>
            <StatusChip status={skill.status} severity={skill.severity} showSeverity />
          </summary>
          {(skill.is_essential || skill.hot_technology || skill.priority_rank) && <div className="c4r-tags">
            {skill.is_essential && <span className="c4r-tag">Essential</span>}
            {skill.hot_technology && <span className="c4r-tag">O*NET Hot Technology</span>}
            {skill.priority_rank && <span className="c4r-tag">Priority #{skill.priority_rank}</span>}
          </div>}
          {skill.status === 'unverified' && skill.message && <p className="c4r-claim-message">{skill.message}</p>}
          <dl className="c4r-skill-facts">
            <div><dt>CV evidence</dt><dd>{skill.current_level}/5 · needed {skill.required_level}/5</dd></div>
            <div><dt>Your confidence</dt><dd>{skill.not_studied ? 'Not studied' : skill.self_rating == null ? 'Not rated' : `${skill.self_rating}/5`}</dd></div>
            <div><dt>Evidence source</dt><dd>{evidenceSourceText(skill)}</dd></div>
            {skill.related_in_cv?.length > 0 && <div><dt>Related in CV</dt><dd>{skill.related_in_cv.join(', ')} (not counted)</dd></div>}
          </dl>
          {skill.notes.filter(n => !n.startsWith('No self-rating')).map(note => <p key={note} className="c4r-note">{note}</p>)}
          {skill.status === 'unverified' && <div className="c4r-actions c4r-evidence-actions">
            <Link className="button button-secondary" to="/component01">Upload updated CV</Link>
          </div>}
        </details>
        <EvidenceBadge skill={skill} onRetry={() => setProofSkill(skill)} />
        {skill.status === 'unverified' && skill.evidence_status !== 'rejected' && <div className="c4r-actions c4r-evidence-actions">
          <button type="button" className="button-secondary" disabled={!canAddProof}
            title={canAddProof ? undefined : 'Upload your CV in Component 01 first'} onClick={() => setProofSkill(skill)}>+ Add proof</button>
        </div>}
      </article>)}
    </div>
    {proofSkill && <ProofModal skill={proofSkill} onClose={() => setProofSkill(null)}
      onSubmitted={response => { setProofSkill(null); onEvidenceChange(response) }} />}
  </section>
}

const CHECK_RESULT = {
  passed: { icon: '✓', label: 'Passed', className: 'is-passed' },
  failed: { icon: '✗', label: 'Failed', className: 'is-failed' },
  not_checked: { icon: '–', label: 'Not checked', className: 'is-skipped' },
}
const PROOF_LABEL = { github: 'GitHub repository', certificate_link: 'Certificate link', certificate_file: 'Certificate file' }

function evidenceStatusLabel(item) {
  if (item.certificate) {                                    // certificates: how the system counts them now
    const level = item.usable_level != null ? ` (counts ${Math.round(item.usable_level)}/5)` : ' (counts 0)'
    return item.certificate.state === 'check_passed' ? `${item.certificate.label} · check passed${level}` : `${item.certificate.label}${level}`
  }
  if (item.status === 'pending') return 'Pending'
  if (item.status === 'provisional') return `Provisionally verified (${Math.round(item.provisional_level ?? 3)}/5)`
  if (item.status === 'verified') return `✓ Verified${item.verified_level != null ? ` (${Math.round(item.verified_level)}/5)` : ''}`
  if (item.status === 'rejected') return 'Not accepted'
  return item.status
}

// The system's certificate check for one certificate: questions without answers, then what it changed and what it
// did not. The answers are never shown afterwards (each stage has only a few questions).
function CertificateCheckModal({ item, onClose, onDone }) {
  const [state, setState] = useState({ loading: true, error: '', check: null, result: null, busy: false })
  useEffect(() => {
    let active = true
    openCertificateCheck(item.evidence_id)
      .then(check => { if (active) setState(s => ({ ...s, loading: false, check })) })
      .catch(err => { if (active) setState(s => ({ ...s, loading: false, error: err.message })) })
    return () => { active = false }
  }, [item.evidence_id])
  useEffect(() => {
    const onKey = event => { if (event.key === 'Escape') onClose() }
    document.addEventListener('keydown', onKey)
    return () => document.removeEventListener('keydown', onKey)
  }, [onClose])

  async function submit(answers) {
    setState(s => ({ ...s, busy: true, error: '' }))
    try {
      const response = await submitCertificateCheck(item.evidence_id, answers)
      setState(s => ({ ...s, busy: false, result: response }))
      onDone(response)
    } catch (err) { setState(s => ({ ...s, busy: false, error: err.message })) }
  }

  const { check, result } = state
  const outcome = result?.check_result
  return <div className="c4r-modal-backdrop" onMouseDown={event => { if (event.target === event.currentTarget) onClose() }}>
    <div className="card c4r-modal c4r-cert-check" role="dialog" aria-modal="true" aria-labelledby="c4r-cert-check-title">
      <h3 id="c4r-cert-check-title">Certificate check: {item.skill_name}</h3>
      {state.loading && <p className="muted">Loading the questions…</p>}
      {state.error && <p className="error-message" role="alert">{state.error}</p>}
      {check && !outcome && <>
        <p className="muted">{check.reason}</p>
        <QuestionForm questions={check.questions} submitLabel="Submit the certificate check" busy={state.busy} onSubmit={submit} />
      </>}
      {outcome && <div className="c4r-cert-result" role="status">
        <p className={`c4r-evidence-status ${outcome.passed ? 'is-provisional' : 'is-pending'}`}>
          {outcome.passed ? 'Passed' : 'Not passed'} · {outcome.correct}/{outcome.total} correct</p>
        <p>{outcome.message}</p>
        <ul className="c4r-cert-answers">{outcome.results.map(r => <li key={r.id} className={r.correct ? 'is-passed' : 'is-failed'}>
          <span aria-hidden="true">{r.correct ? '✓' : '✗'}</span> <span><Prompt text={r.prompt} /> <small className="muted">({r.concept})</small></span>
        </li>)}</ul>
        <p className="muted"><small>The answers are not shown: the lessons explain these ideas.</small></p>
      </div>}
      <div className="c4r-actions c4r-modal-actions">
        <button type="button" className="button-secondary" onClick={onClose}>{outcome ? 'Close' : 'Cancel'}</button>
      </div>
    </div>
  </div>
}

function EvidencePanel({ version, onEvidenceChange }) {
  const [items, setItems] = useState([])
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(null)                     // { id, action: 'remove' | 'recheck' }
  const [checking, setChecking] = useState(null)             // the certificate whose check is open

  useEffect(() => {
    let active = true
    listEvidence().then(list => { if (active) { setItems(list); setError('') } }).catch(err => { if (active) setError(err.message) })
    return () => { active = false }
  }, [version])

  async function run(item, action) {
    setBusy({ id: item.evidence_id, action })
    setError('')
    try { onEvidenceChange(await (action === 'remove' ? deleteEvidence : recheckEvidence)(item.evidence_id)) }
    catch (err) { setError(err.message) }
    finally { setBusy(null) }
  }

  if (!hasCvSession() || (!items.length && !error)) return null
  const isBusy = (item, action) => busy?.id === item.evidence_id && busy.action === action
  return <section className="card c4r-section" aria-labelledby="c4r-evidence-title">
    <h2 id="c4r-evidence-title">My evidence</h2>
    <p className="c4r-lead">Certificates count only after the system's certificate check.</p>
    <More summary="Why?">
      <p className="muted">Proof you added for claimed skills, with what was checked. Removing or re-checking an item updates your roadmap. Certificates are uploaded, not verified: they count after the system's certificate check.</p>
    </More>
    {error && <p className="error-message" role="alert">{error}</p>}
    <ul className="c4r-evidence-list">
      {items.map(item => <li key={item.evidence_id} className={`c4r-evidence-item is-${item.status}`}>
        <div className="c4r-evidence-head">
          <div>
            <strong>{item.skill_name}</strong>
            <small className="muted"> · {PROOF_LABEL[item.proof_type] || item.proof_type}</small>
            <p className="c4r-proof-cell">{item.url
              ? <a href={item.url} target="_blank" rel="noopener noreferrer">{item.url.replace(/^https:\/\//, '')}</a>
              : item.file_name}</p>
          </div>
          <span className={`c4r-evidence-status is-${item.status}`}>{evidenceStatusLabel(item)}</span>
        </div>
        {item.status_reason && <p className="c4r-evidence-reason">{item.status_reason}</p>}
        {item.check_details?.length > 0 && <details className="c4r-checks" open={item.status !== 'provisional' && item.status !== 'verified'}>
          <summary>What we checked</summary>
          <ul>{item.check_details.map((step, i) => {
            const result = CHECK_RESULT[step.result] || CHECK_RESULT.not_checked
            return <li key={`${step.check}-${i}`} className={result.className}>
              <span className="c4r-check-icon" aria-hidden="true">{result.icon}</span>
              <span><strong>{step.check}</strong> <span className="sr-only">{result.label}</span>{step.detail && <small>{step.detail}</small>}</span>
            </li>
          })}</ul>
        </details>}
        {item.certificate?.course && <p className="muted"><small>Linked course: {item.certificate.course.title} ({item.certificate.course.level})</small></p>}
        {item.certificate?.locked_lessons?.length > 0 && <p className="c4r-note">Lessons to finish first: {item.certificate.locked_lessons.join(', ')}</p>}
        <div className="c4r-actions c4r-evidence-actions">
          {item.certificate?.can_take_check && <button type="button" disabled={Boolean(busy)} onClick={() => setChecking(item)}>
            {item.certificate.state === 'check_failed' ? 'Take the certificate check again' : 'Take the certificate check'}</button>}
          {item.can_recheck && <button type="button" className="button-secondary" disabled={Boolean(busy)} onClick={() => run(item, 'recheck')}>
            {isBusy(item, 'recheck') ? 'Checking…' : 'Check again'}</button>}
          <button type="button" className="button-secondary c4r-remove" disabled={Boolean(busy)} onClick={() => run(item, 'remove')}>
            {isBusy(item, 'remove') ? 'Removing…' : 'Remove'}</button>
        </div>
      </li>)}
    </ul>
    {checking && <CertificateCheckModal item={checking} onClose={() => setChecking(null)} onDone={onEvidenceChange} />}
  </section>
}

function Priorities({ priorities, method }) {
  if (!priorities.length) return null
  return <section className="card c4r-section" aria-labelledby="c4r-priorities">
    <div className="c4r-section-title"><h2 id="c4r-priorities">Skill priorities</h2></div>
    <p className="c4r-lead">Highest priority first.</p>
    <ul className="c4r-legend" aria-label="Priority factors">
      {method.priority_factors.map((f, i) => <li key={f.key}><span className={`c4r-swatch ${FACTOR_CLASS[i]}`} />{f.label}</li>)}
    </ul>
    <ol className="c4r-priorities">
      {priorities.map(p => <li key={p.skill_id}>
        <span className="rank-badge">{p.rank}</span>
        <div className="c4r-priority-body">
          <div className="c4r-priority-head">
            <strong>{p.skill_name}</strong>
            <span className="c4r-tag c4r-reason">{priorityReason(p)}</span>
            {p.status === 'unverified' && <span className="c4r-status tone-claimed">Claimed – lowered</span>}
            <span className="c4r-score-num" title="Priority score">{p.priority_score.toFixed(2)}</span>
          </div>
          <div className="c4r-stack" role="img" aria-label={p.factors.map(f => `${f.label} ${f.points.toFixed(2)}`).join(', ')}>
            {p.factors.map((f, i) => <span key={f.key} className={FACTOR_CLASS[i]} style={{ width: `${f.points * (p.adjustment_factor ?? 1) * 100}%` }} />)}
          </div>
        </div>
      </li>)}
    </ol>
    <details className="c4r-breakdown">
      <summary>How the order is decided</summary>
      <p className="muted">Each gap is ranked by a transparent weighted score. The coloured bar shows how much each factor contributed.</p>
      <p><code className="c4r-formula">{method.priority_formula}</code></p>
      <ul>{method.priority_factors.map(f => <li key={f.key}><strong>{f.label}</strong> (weight {f.weight.toFixed(2)}): {f.definition}.</li>)}</ul>
      <p className="muted">{method.priority_weights_source}</p>
      <h3 className="c4r-more-title">Why each skill is here</h3>
      <ul>{priorities.map(p => <li key={p.skill_id}><strong>{p.rank}. {p.skill_name}:</strong> {p.why}</li>)}</ul>
    </details>
  </section>
}

function Resource({ resource }) {
  return <li className="c4r-resource">
    <a href={resource.url} target="_blank" rel="noopener noreferrer">{resource.title} <Icon name="arrow" size={13} /></a>
    <small>{[resource.type, resource.level, resource.duration_hours ? `${resource.duration_hours} h` : null, resource.is_free ? 'Free' : null].filter(Boolean).join(' · ')}</small>
    <small className="muted">{resource.why}</small>
  </li>
}

// One roadmap skill: a compact row (number, skill, start -> target, status, hours); opening it shows every detail.
function RoadmapStep({ step, severity, lessons, ai, onOpen, onGenerate, generating }) {
  const active = ['active', 'revision'].includes(lessons?.status)
  return <details className={`c4r-step ${active ? 'is-current' : ''}`} open={active}>
    <summary>
      <span className="c4r-step-number">{step.step}</span>
      <span className="c4r-step-title"><strong>{step.skill_name}</strong>
        {step.entry_stage && <small>{step.entry_stage} → {step.target_stage}</small>}
        {lessons?.progress && <span className="c4l-progress" aria-label={`${lessons.progress.done} of ${lessons.progress.total} lessons done`}>
          <span style={{ width: `${lessons.progress.percent}%` }} />
        </span>}
      </span>
      <span className="c4r-step-meta">
        <StatusChip status={step.status} severity={severity} />
        {lessons && <LessonChip status={lessons.status} />}
        <small>{step.estimated_hours} h</small>
      </span>
    </summary>
    <div className="c4r-step-body">
      <p className="c4r-step-reason">{step.reason}</p>
      <div className="c4r-tags">
        <span className="c4r-tag">Weeks {step.start_week}–{step.end_week}</span>
        {step.entry_stage && <span className="c4r-tag">Start: {step.entry_stage} → Target: {step.target_stage}</span>}
        {step.skipped_stages?.length > 0 && <span className="c4r-tag is-skipped">Skipped: {step.skipped_stages.join(', ')}</span>}
      </div>
      {step.placement_reason && <p className="c4r-placement">{step.placement_reason}</p>}
      <SkillLessons skill={lessons} ai={ai} onOpen={onOpen} onGenerate={onGenerate} busy={generating === step.skill_id} />
      {step.prerequisites.length > 0 && <p className="muted">Builds on: {step.prerequisites.join(', ')}</p>}
      <div className="c4r-step-grid">
        <div><h4>Learning activities</h4><ul>{step.activities.map(a => <li key={a}>{a}</li>)}</ul></div>
        <div><h4>Practical project</h4><p>{step.project}</p></div>
        <div><h4>Milestones</h4><ul className="c4r-milestones">{step.milestones.map(m => <li key={m}><Icon name="check" size={14} />{m}</li>)}</ul></div>
        <div><h4>Recommended resources</h4>{step.resources.length ? <ul className="c4r-resources">{step.resources.map(r => <Resource key={r.resource_id} resource={r} />)}</ul> : <p className="muted">{step.resource_note || 'No resources are available for this skill in the current dataset.'}</p>}</div>
      </div>
    </div>
  </details>
}

function LearnerProfile({ profile }) {
  if (!profile) return null
  return <div className={`c4r-profile profile-${profile.level.toLowerCase()}`}>
    <div className="c4r-profile-head">
      <h3>Your learning profile</h3>
      <span className="c4r-profile-level">{profile.level}</span>
      <small className="muted">{profile.score}/{profile.max_score} points</small>
    </div>
    <ul>{profile.reasons.map(reason => <li key={reason}>{reason}</li>)}</ul>
    <p className="c4r-profile-pace"><Icon name="spark" size={15} />{profile.pace_note}</p>
    <details className="c4r-breakdown">
      <summary>How your profile is used</summary>
      <p className="muted">{profile.rule}</p>
      <p className="muted">Resource types for your profile, in order: {profile.resource_type_order.join(' → ')} (the first gets 2 points, the
        second 1). Each of your learning methods adds 1 point to its type; a tie goes to this order. The profile also sets project
        difficulty and the pace note. Each skill still starts at the level your own evidence shows.</p>
    </details>
  </div>
}

// Adaptive roadmap: the roadmap steps (order, placement, weeks, priority reasons) with each skill's lessons inside.
// An opened lesson or quiz replaces the list; closing it returns to the roadmap.
function AdaptiveRoadmap({ result, coach, request, onOpen, onClose, onAttempt, onGenerate, generating }) {
  const { roadmap } = result
  const lessons = lessonsBySkill(coach.plan)
  const severity = Object.fromEntries(result.skill_gaps.skills.map(s => [s.skill_id, s.severity]))
  // The stage holding the lesson in progress opens by default; with none in progress, the first stage.
  const current = (roadmap.stages.find(stage => stage.steps.some(s => ['active', 'revision'].includes(lessons[s.skill_id]?.status)))
    || roadmap.stages[0])?.stage
  if (request) return <section className="card c4r-section">
    <Activity assessmentId={result.assessment.assessment_id} request={request} onDone={onAttempt} onClose={onClose} />
  </section>
  return <section className="card c4r-section" aria-labelledby="c4r-roadmap">
    <div className="c4r-section-title"><h2 id="c4r-roadmap">Adaptive learning roadmap</h2></div>
    <p className="c4r-lead">Each skill starts at your evidence level; lessons open in order.</p>
    <More summary="How the roadmap is built">
      <p className="muted">Each skill starts at the level your own evidence shows, prerequisites come first, and each step has its lessons
        inside. Lessons open in order; passing their quizzes updates this roadmap and your readiness score.</p>
    </More>
    {coach.plan ? <NextActivityCard plan={coach.plan} onOpen={onOpen} />
      : coach.signedIn ? <p className="c4r-notice" role="status">{coach.loading ? 'Loading your lessons…' : coach.error || 'Lessons are not available right now.'}</p>
        : <p className="c4r-notice">Upload your CV in Component 01 to unlock the interactive lessons. Your progress is saved to your own profile.</p>}
    {coach.error && coach.plan && <p className="error-message" role="alert">{coach.error}</p>}
    {roadmap.total_steps === 0 ? <p>Your CV evidence already meets every requirement for this career. Keep your skills current and add new evidence to your CV.</p> : <>
      <p className="c4r-summary-line"><span><strong>{roadmap.total_steps}</strong> skills to develop</span>
        <span><strong>{Math.round(roadmap.total_hours)}</strong> h</span>
        <span><strong>{roadmap.total_weeks}</strong> weeks at {roadmap.weekly_hours} h/week</span></p>
      <div className="c4r-stages">
        {roadmap.stages.map(stage => <details key={stage.stage} className={`c4r-stage stage-${stage.stage.toLowerCase()}`}
          open={stage.stage === current}>
          <summary className="c4r-stage-head">
            <h3>{stage.stage}</h3>
            <small>{stage.steps.length} {stage.steps.length === 1 ? 'skill' : 'skills'} · weeks {stage.start_week}–{stage.end_week} · {Math.round(stage.estimated_hours)} h</small>
          </summary>
          <p className="c4r-stage-milestone"><Icon name="check" size={15} />{stage.milestone}</p>
          {stage.steps.map(step => <RoadmapStep key={step.step} step={step} severity={severity[step.skill_id]} lessons={lessons[step.skill_id]}
            ai={coach.plan?.ai || {}} onOpen={onOpen} onGenerate={onGenerate} generating={generating} />)}
        </details>)}
      </div>
    </>}
    {coach.plan && <CoachRules plan={coach.plan} />}
  </section>
}

// ------------------------------------------------------------------ dashboard, confidence, learning style, resources, updates
function Dashboard({ result, coach, onOpen, onTab }) {
  const { skill_gaps: { summary }, roadmap } = result
  const totals = lessonTotals(coach.plan)
  return <>
    {coach.plan ? <NextActivityCard plan={coach.plan} onOpen={onOpen} />
      : !coach.loading && <p className="c4r-notice" role="status">{coach.error ||
        'Upload your CV in Component 01 and submit your assessment to unlock the interactive lessons.'}</p>}
    <div className="c4r-kpis">
      <button type="button" className="c4r-kpi" onClick={() => onTab('gaps')}><strong>{summary.met}/{summary.required}</strong><span>Required skills met</span></button>
      <button type="button" className="c4r-kpi" onClick={() => onTab('roadmap')}><strong>{roadmap.total_steps}</strong><span>Skills to develop</span></button>
      <button type="button" className="c4r-kpi" onClick={() => onTab('roadmap')}>
        <strong>{coach.plan ? `${totals.percent}%` : '—'}</strong>
        <span>{coach.plan ? `Lessons done (${totals.done} of ${totals.total} topics)` : 'Lessons done'}</span></button>
      <button type="button" className="c4r-kpi" onClick={() => onTab('roadmap')}><strong>{roadmap.total_weeks} wks</strong><span>Estimated at {roadmap.weekly_hours} h/week</span></button>
    </div>
    <Readiness readiness={result.readiness} assessment={result.assessment} />
  </>
}

const CONFIDENCE_GROUPS = [
  { key: 'claimed', label: 'Claimed – not verified', className: 'is-claimed', text: 'You rated yourself 4–5/5 but your CV shows little or no evidence. A quick check in the lessons, a project or proof can confirm it.' },
  { key: 'over', label: 'Rated higher than your CV', className: 'is-over', text: 'Your confidence is higher than the evidence in your CV. Confidence never counts as proficiency, so show the skill in practical work.' },
  { key: 'under', label: 'CV stronger than your rating', className: 'is-under', text: 'Your CV shows more than you think. You may be underestimating yourself.' },
  { key: 'aligned', label: 'No large mismatch', className: 'is-aligned', text: 'Your rating and your CV evidence are close enough that the analysis does not flag them.' },
]
const confidenceGroup = s => s.status === 'unverified' ? 'claimed' : s.overconfident ? 'over' : s.underconfident ? 'under' : 'aligned'

// Self-rating (1–5, from the assessment form) against CV evidence (0–5, Component 01) for every rated skill.
function ConfidenceChart({ skills }) {
  const W = 420, H = 300, L = 48, B = 40, T = 16, R = 16
  const x = v => L + (v / 5) * (W - L - R)
  const y = v => H - B - (v / 5) * (H - B - T)
  const grouped = {}
  skills.forEach(s => { const k = `${s.current_level}:${s.self_rating}`; (grouped[k] ||= { lv: s.current_level, r: s.self_rating, items: [] }).items.push(s) })
  const points = Object.values(grouped).map(p => {
    const label = p.items.length > 1 ? `${p.items[0].skill_name} +${p.items.length - 1}` : p.items[0].skill_name
    return { ...p, cx: x(p.lv), cy: y(p.r), r: 5 + Math.min(p.items.length, 5), text: label.length > 30 ? `${label.slice(0, 29)}…` : label }
  })
  // Labels never overlap: each takes the first free spot around its point; if none is free it is numbered (key below).
  const spots = placeLabels(points, { x1: L - 6, x2: W - 2, y1: 2, y2: H - B - 2 })
  const numbered = points.map((p, i) => ({ p, spot: spots[i] })).filter(({ spot }) => spot.number)
  return <figure className="c4r-confidence-figure">
    <svg className="c4r-confidence-chart" viewBox={`0 0 ${W} ${H}`} role="img"
      aria-label={`Self-rating against CV evidence for ${skills.length} skills`}>
      {[0, 1, 2, 3, 4, 5].map(v => <g key={v}>
        <line x1={x(v)} x2={x(v)} y1={y(0)} y2={y(5)} className="grid" /><line x1={x(0)} x2={x(5)} y1={y(v)} y2={y(v)} className="grid" />
        <text x={x(v)} y={H - B + 16} textAnchor="middle">{v}</text><text x={L - 10} y={y(v) + 4} textAnchor="end">{v}</text>
      </g>)}
      <line x1={x(0)} y1={y(0)} x2={x(5)} y2={y(5)} className="diagonal" />
      <text x={(L + W - R) / 2} y={H - 4} textAnchor="middle" className="axis">CV evidence level (Component 01)</text>
      <text transform={`translate(12 ${(T + H - B) / 2}) rotate(-90)`} textAnchor="middle" className="axis">Your self-rating</text>
      {points.map((p, i) => {
        const group = CONFIDENCE_GROUPS.find(g => g.key === confidenceGroup(p.items[0]))
        const spot = spots[i]
        return <g key={`${p.lv}:${p.r}`} className={`point ${group.className}`}>
          <title>{p.items.map(s => s.skill_name).join(', ')}: self-rating {p.r}/5, CV level {p.lv}/5</title>
          <circle cx={p.cx} cy={p.cy} r={p.r} />
          {spot.number ? <text x={p.cx} y={p.cy + 3.5} textAnchor="middle" className="c4r-point-number">{spot.number}</text>
            : <text x={spot.x} y={spot.y} textAnchor={spot.anchor} className="c4r-point-label">{p.text}</text>}
        </g>
      })}
    </svg>
    {numbered.length > 0 && <figcaption><ol className="c4r-chart-key">{numbered.map(({ p, spot }) => <li key={spot.number} value={spot.number}>
      {p.items.map(s => s.skill_name).join(', ')} <small className="muted">(rated {p.r}/5 · CV {p.lv}/5)</small></li>)}</ol></figcaption>}
  </figure>
}

function ConfidenceAnalysis({ gaps, onTab }) {
  const rated = gaps.skills.filter(s => s.self_rating != null)
  const groups = CONFIDENCE_GROUPS.map(g => ({ ...g, skills: rated.filter(s => confidenceGroup(s) === g.key) }))
  return <section className="card c4r-section" aria-labelledby="c4r-confidence">
    <div className="c4r-section-title"><h2 id="c4r-confidence">Confidence analysis</h2></div>
    <p className="c4r-lead">Self-rating vs. CV evidence: points above the diagonal are rated higher than your CV.</p>
    <More summary="How is this used?">
      <p className="muted">Your self-ratings from the assessment compared with the evidence Component 01 found in your CV. Points on the
        diagonal match; points above it are rated higher than the evidence. Confidence never counts as proficiency: it flags claims to check
        and adds the "low self-confidence" factor to skill priorities.</p>
    </More>
    {rated.length === 0 ? <p className="c4r-notice">No self-ratings were collected for this career's skills.</p> : <div className="c4r-confidence">
      <ConfidenceChart skills={rated} />
      <div className="c4r-confidence-groups">
        {groups.filter(g => g.skills.length).map(g => <details key={g.key} className={`c4r-confidence-group ${g.className}`} open={g.key !== 'aligned'}>
          <summary><span className="c4r-dot" aria-hidden="true" />{g.label} <small>({g.skills.length})</small></summary>
          {g.text && <p className="muted">{g.text}</p>}
          <ul>{g.skills.map(s => <li key={s.skill_id}><strong>{s.skill_name}</strong>
            <span>rated {s.self_rating}/5 · CV {s.current_level}/5{s.current_level < s.required_level ? ` · needed ${s.required_level}/5` : ''}</span></li>)}</ul>
        </details>)}
      </div>
    </div>}
    <div className="c4r-actions"><button type="button" className="button-secondary" onClick={() => onTab('gaps')}>See the skill gaps</button></div>
  </section>
}

const METHOD_LABELS = {
  online_courses: 'Online courses', video_tutorials: 'Video tutorials', reading: 'Reading documentation and books',
  hands_on_projects: 'Hands-on projects', interactive_exercises: 'Interactive coding exercises', instructor_led: 'Instructor-led classes',
  group_learning: 'Group learning', other: 'Other',
}
// Every sentence here follows the backend rules: delivery.choose_delivery (lesson order), tutor.lesson_mode (lesson
// version) and analysis.recommend_resources (resource ranking).
function LearningStyle({ result, onEdit }) {
  const methods = result.inputs.learning_methods || []
  const profile = result.roadmap.learner_profile || result.learner_profile
  const hours = result.inputs.weekly_study_hours
  return <section className="card c4r-section" aria-labelledby="c4r-style">
    <div className="c4r-section-title"><h2 id="c4r-style">Learning style</h2></div>
    <p className="c4r-lead">The system decides how each lesson is taught. Your choices are one input.</p>
    <More summary="Why?">
      <ul className="c4r-more-list">
        <li><strong>Lessons:</strong> how well each format suits the topic, your quiz results and your level set the order of a lesson.
          Your learning methods can tip a close call, but never outweigh the topic or your results.</li>
        <li><strong>Lesson version:</strong> after a quiz below 80% or a failed check, your result decides it (focused revision or step
          by step). Otherwise a Novice profile gets the step-by-step version on Beginner topics, an Experienced profile the fast track,
          and everyone else the standard version.</li>
        <li><strong>Resources:</strong> only at or above your starting level. Your learner profile's resource types count most; each of
          your learning methods adds one point, and a tie goes to the profile order.</li>
        <li><strong>Pace:</strong> week estimates use your {hours} hours per week.</li>
      </ul>
    </More>
    <div className="c4r-style-row">
      <ul className="c4r-methods" aria-label="Your learning methods">
        {methods.length ? methods.map(key => <li key={key} className="c4r-method-chip is-selected"><Icon name="check" size={14} />{METHOD_LABELS[key] || key}</li>)
          : <li className="muted">No learning method chosen</li>}
      </ul>
      <span className="c4r-hours"><strong>{hours}</strong> h/week</span>
      <button type="button" className="c4l-link c4r-change" onClick={onEdit} aria-label="Change my learning methods and weekly hours in my assessment">Change</button>
    </div>
    <LearnerProfile profile={profile} />
  </section>
}

function Resources({ roadmap }) {
  const [type, setType] = useState('all')
  const steps = roadmap.stages.flatMap(stage => stage.steps)
  const types = [...new Set(steps.flatMap(s => s.resources.map(r => r.type)))]
  return <section className="card c4r-section" aria-labelledby="c4r-res">
    <div className="c4r-section-title"><h2 id="c4r-res">Recommended resources</h2></div>
    <p className="c4r-lead">Matched to your starting level for each skill.</p>
    <More summary="How resources are chosen">
      <p className="muted">Level-matched resources for every roadmap skill, ranked by your learner profile and your learning methods.
        Resources below your starting stage are never shown.</p>
    </More>
    {types.length > 1 && <div className="c4r-filter" role="group" aria-label="Filter by type">
      {['all', ...types].map(t => <button key={t} type="button" className={`c4r-method-chip ${type === t ? 'is-selected' : ''}`}
        aria-pressed={type === t} onClick={() => setType(t)}>{t === 'all' ? 'All' : t}</button>)}
    </div>}
    {steps.map(step => {
      const list = step.resources.filter(r => type === 'all' || r.type === type)
      if (!list.length) return null
      return <div key={step.skill_id} className="c4r-res-group">
        <h3>{step.step}. {step.skill_name} <small className="muted">{step.entry_stage} → {step.target_stage}</small></h3>
        <ul className="c4r-res-list">{list.map(r => <li key={r.resource_id} className="c4r-res-row">
          <div className="c4r-res-line">
            <span className="c4r-tag">{r.type}</span>
            <strong className="c4r-res-title">{r.title}</strong>
            <small className="c4r-res-meta">{[r.level, r.duration_hours ? `${r.duration_hours} h` : null, r.is_free ? 'Free' : 'Paid'].filter(Boolean).join(' · ')}</small>
            {r.url && <a className="button button-secondary c4r-open" href={r.url} target="_blank" rel="noopener noreferrer">
              Open<span className="sr-only"> {r.title} (opens in a new tab)</span> <Icon name="arrow" size={13} /></a>}
            <details className="c4r-res-why">
              <summary>Why?<span className="sr-only"> Why {r.title} is recommended</span></summary>
              <p>{r.why}</p>
              {(r.provider || r.rating) && <small className="muted">{[r.provider, r.rating ? `rating ${r.rating}` : null].filter(Boolean).join(' · ')}</small>}
            </details>
          </div>
        </li>)}</ul>
      </div>
    })}
  </section>
}

function Updates({ result, coach }) {
  const { assessment } = result
  return <section className="card c4r-section" aria-labelledby="c4r-updates">
    <div className="c4r-section-title"><h2 id="c4r-updates">Roadmap updates</h2></div>
    <p className="c4r-lead">Your roadmap rebuilds when your evidence changes.</p>
    <More summary="What triggers an update">
      <p className="muted">Your roadmap is rebuilt automatically when you pass lessons and quick checks, add or remove proof, update your
        assessment or upload an updated CV in Component 01. Changes come from these rules, not from guesses.</p>
    </More>
    {assessment.changes.map(message => <p key={message} className="c4r-notice" role="status">{message}</p>)}
    <h3 className="c4r-subhead">Why your roadmap changed</h3>
    {coach.plan ? <RoadmapEvents events={coach.plan.events}
      skillNames={Object.fromEntries((coach.plan.skills || []).map(s => [s.skill_id, s.skill_name]))} />
      : <p className="muted">{coach.signedIn ? 'Loading…' : 'Upload your CV in Component 01 to save your learning progress.'}</p>}
    {assessment.history.length > 1 && <>
      <h3 className="c4r-subhead">Assessment history</h3>
      <div className="table-scroll"><table className="c4r-history">
        <thead><tr><th>Submitted</th><th>Career</th><th>Readiness at submission</th></tr></thead>
        <tbody>{assessment.history.map(h => <tr key={h.assessment_id} className={h.assessment_id === assessment.assessment_id ? 'is-current' : ''}>
          <td>{formatDate(h.submitted_at)}</td><td>{h.career_name}</td><td>{h.readiness_score == null ? '—' : Math.round(h.readiness_score)}</td>
        </tr>)}</tbody>
      </table></div>
    </>}
  </section>
}

const TABS = [
  { key: 'dashboard', label: 'Roadmap Dashboard' },
  { key: 'gaps', label: 'Skill Gap Overview' },
  { key: 'confidence', label: 'Confidence Analysis' },
  { key: 'style', label: 'Learning Style' },
  { key: 'priority', label: 'Priority Engine' },
  { key: 'roadmap', label: 'Adaptive Roadmap' },
  { key: 'resources', label: 'Resources' },
  { key: 'updates', label: 'Roadmap Updates' },
]
const TAB_KEY = 'careernova-c4-tab'
const savedTab = () => { try { return TABS.some(t => t.key === sessionStorage.getItem(TAB_KEY)) ? sessionStorage.getItem(TAB_KEY) : 'dashboard' } catch { return 'dashboard' } }

function Method({ result }) {
  const { method, model_info: model } = result
  return <details className="card c4r-method">
    <summary>Method, data sources and limitations</summary>
    <h3>Skill gap analysis</h3><p>{method.gap_analysis}</p>
    <h3>Resources and roadmap</h3><p>{method.resource_ranking}</p><p>{method.roadmap_ordering}</p>
    {method.adaptive_placement && <><h3>Adaptive placement</h3><p>{method.adaptive_placement}</p></>}
    {method.learner_profile && <><h3>Learner profile</h3><p>{method.learner_profile}</p></>}
    {method.learning_coach && <><h3>Learning coach</h3><p>{method.learning_coach}</p></>}
    <h3>Data sources</h3><ul>{method.data_sources.map(s => <li key={s}>{s}</li>)}</ul>
    <h3>Limitations</h3><ul>{method.limitations.map(s => <li key={s}>{s}</li>)}</ul>
    <p className="muted">Models: {model.gap_model} (skill gap), {model.readiness_model} (readiness) · C4 {model.versions?.c4} · trained {model.versions?.trained_at} on {model.versions?.training_data} · O*NET {model.versions?.onet}</p>
  </details>
}

// Where the target career came from (Component 03 rank, score and top 5; or a legacy student choice) and whether
// Component 03 now recommends another career. Read-only: regenerating is the student's decision, never automatic.
const LEGACY_TEXT = 'This roadmap was built for a career you chose before the system followed Component 03. Generate it for your recommended career.'

function CareerOrigin({ result, check, onRegenerate }) {
  const c3 = result.c3_recommendation
  const legacy = result.career_source !== 'c3'
  const current = check.data?.current
  const canRegenerate = hasCvSession()
  return <div className="c4r-career-origin">
    {c3?.fallback_used && <p className="c4r-notice" role="note">{fallbackText(c3)}</p>}
    {legacy && <div className="c4r-notice c4r-link-cv" role="status">
      <span>{LEGACY_TEXT}{current ? ` Component 03 now recommends ${current.career_name} (rank ${current.c3_rank}).` : ''}</span>
      {canRegenerate && <button type="button" onClick={onRegenerate}>Generate for my recommended career</button>}
    </div>}
    {!legacy && check.data?.changed && <div className="c4r-notice c4r-link-cv c4r-career-changed" role="status">
      <span>{check.data.message} Your CV (and so Component 03's result) has changed. This roadmap stays as it is until you generate a new one.</span>
      <button type="button" onClick={onRegenerate}>Generate my roadmap for {current.career_name}</button>
    </div>}
    {check.error && <p className="c4r-notice" role="status">We could not check whether Component 03's recommendation has changed: {check.error.message}</p>}
  </div>
}

export default function RoadmapResults({ assessmentId, onEdit, onRegenerate }) {
  // The last analysis is shown at once on a revisit and refreshed in the background.
  const cacheKey = `c04:analysis:${assessmentId}`
  const [state, setState] = useState(() => ({ loading: true, error: '', result: peek(cacheKey) ?? null }))
  const [fresh] = useState(() => !hasCached(cacheKey))
  const [reload, setReload] = useState(0)
  const [evidenceVersion, setEvidenceVersion] = useState(0)
  const [tab, setTabState] = useState(savedTab)
  const [request, setRequest] = useState(null)             // the lesson / quick check open in the Adaptive Roadmap tab
  const [generating, setGenerating] = useState(null)
  const coach = useLearningPlan(assessmentId, evidenceVersion)
  const tabsRef = useRef(null)
  // Is Component 03's current recommendation still the career this roadmap was built for? (cleared on a new CV)
  const checkKey = candidateKey(`c04:careerCheck:${assessmentId}`)
  const [check, setCheck] = useState(() => ({ data: peek(checkKey) ?? null, error: null }))

  // Proof added or removed: use the regenerated roadmap from the response (or reload it).
  function handleEvidenceChange(response) {
    if (response?.analysis?.assessment?.assessment_id === assessmentId) { prime(cacheKey, response.analysis); setState(s => ({ ...s, result: response.analysis })) }
    else setReload(v => v + 1)
    setEvidenceVersion(v => v + 1)                           // the lesson plan follows the new roadmap
  }

  // A quiz or quick check was graded: show the regenerated roadmap and the new lesson plan.
  function handleAttempt(response) {
    if (response.plan) coach.setPlan(response.plan)
    if (response.analysis?.assessment?.assessment_id === assessmentId) { prime(cacheKey, response.analysis); setState(s => ({ ...s, result: response.analysis })) }
  }

  async function handleGenerate(skillId) {
    setGenerating(skillId)
    try { coach.setPlan(await generateLessons(assessmentId, skillId)) }
    catch (error) { coach.setError(error.message) }
    finally { setGenerating(null) }
  }

  const scrollToTabs = () => tabsRef.current?.scrollIntoView({ behavior: 'smooth', block: 'start' })
  function setTab(key) {
    setTabState(key)
    try { sessionStorage.setItem(TAB_KEY, key) } catch { /* storage unavailable */ }
  }
  function openActivity(next) {
    setRequest(activityRequest(next))
    setTab('roadmap')
    scrollToTabs()
  }
  function closeActivity() {
    setRequest(null)
    scrollToTabs()
  }

  useEffect(() => {
    let active = true
    // Keep the current roadmap on screen while the same assessment refreshes.
    setState(prev => ({ loading: true, error: '', result: prev.result?.assessment?.assessment_id === assessmentId ? prev.result : peek(cacheKey) ?? null }))
    cached(cacheKey, () => getAnalysis(assessmentId))
      .then(result => { if (active) setState({ loading: false, error: '', result }) })
      .catch(error => { if (active) setState(prev => ({ loading: false, error: error.message, result: prev.result })) })
    return () => { active = false }
  }, [assessmentId, reload]) // eslint-disable-line react-hooks/exhaustive-deps -- cacheKey follows assessmentId

  useEffect(() => {
    if (!hasCvSession()) return undefined                 // Component 03 needs the CV session
    let active = true
    cached(checkKey, () => getCareerCheck(assessmentId))
      .then(data => { if (active) setCheck({ data, error: null }) })
      .catch(error => { if (active) setCheck({ data: null, error }) })
    return () => { active = false }
  }, [assessmentId]) // eslint-disable-line react-hooks/exhaustive-deps -- checkKey follows assessmentId

  const refresh = () => setReload(v => v + 1)
  if (state.loading && !state.result) return <PageLoader variant="roadmap" delay={0} label="Analysing your skills and building your roadmap…"
    skeleton={<div className="sk-stack"><SkeletonSkillGap /><SkeletonRoadmap /></div>} />
  if (state.error && !state.result) return <ErrorState title="We could not build your roadmap" message={state.error} onRetry={refresh}>
    <button type="button" className="button-secondary" onClick={onEdit}>Edit my assessment</button>
  </ErrorState>

  const { result } = state
  const index = TABS.findIndex(t => t.key === tab)
  const next = TABS[index + 1]
  return <div className={`c4r ${fresh ? 'fx-stagger' : ''}`} aria-busy={state.loading}>
    {state.error && <ErrorState title="We could not refresh your roadmap" message={state.error} onRetry={refresh} />}
    <section className="card c4r-overview">
      <div className="c4r-overview-main">
        <p className="eyebrow">TARGET CAREER</p>
        <h2>{result.target_career.career_name}</h2>
        {result.c3_recommendation
          ? <p className="c4r-c3-source"><Icon name="career" size={15} />{c3SourceText(result.c3_recommendation)}</p>
          : <p className="c4r-c3-source is-legacy">Chosen by you before the system followed Component 03</p>}
      </div>
      <div className="c4r-actions">
        <button type="button" onClick={onEdit}>Update my assessment</button>
        <ReloadButton onClick={refresh} loading={state.loading} label="Refresh roadmap" />
      </div>
      {!result.candidate_id && hasCvSession() ? <div className="c4r-notice c4r-link-cv" role="status">
        <span>Your CV is uploaded, but this assessment was submitted before it, so it does not use your CV evidence and the lessons
          are locked. Submit the assessment again to link it to your CV.</span>
        <button type="button" onClick={onEdit}>Submit again with my CV</button>
      </div> : !result.candidate_id && <div className="c4r-notice c4r-link-cv" role="status">
        <span>Upload your CV in Component 01, then submit this assessment again: your roadmap will use your CV evidence and the
          interactive lessons will unlock.</span>
        <Link className="button" to="/component01">Upload my CV</Link>
      </div>}
      <CareerOrigin result={result} check={check} onRegenerate={onRegenerate} />
      {[...result.assessment.changes, ...result.warnings.filter(w => (result.candidate_id || !w.startsWith('No CV skills'))
        && !(result.c3_recommendation && w.startsWith("C3's top job")))]   /* the C3 fallback is shown above in plain words */
        .map(message => <p key={message} className="c4r-notice" role="status">{message}</p>)}
      <details className="c4r-breakdown c4r-more c4r-origin-more">
        <summary>{result.c3_recommendation ? "See Component 03's top 5 and unused CV skills" : 'See dates and unused CV skills'}</summary>
        {result.c3_recommendation && <>
          <p className="c4r-c3-label">Component 03's top {result.c3_recommendation.jobs.length} careers when this assessment was submitted</p>
          <C3TopJobs jobs={result.c3_recommendation.jobs} compact />
        </>}
        <p className="muted c4r-dates">Assessment submitted {formatDate(result.assessment.submitted_at)} · CV assessed {formatDate(result.assessment.cv_assessed_at)}</p>
        {result.inputs.cv_skills_not_in_catalogue.length > 0 && <p className="c4r-notice">CV skills not covered by the C4 skills catalogue (not used): {result.inputs.cv_skills_not_in_catalogue.join(', ')}.</p>}
        {result.inputs.cv_skills_related?.length > 0 && <p className="c4r-notice">Related, not counted: {result.inputs.cv_skills_related.map(r => `${r.name} (${r.skill_name})`).join(', ')}.</p>}
      </details>
    </section>

    <div className="c4r-tabs" role="tablist" aria-label="Learning roadmap sections" ref={tabsRef}>
      {TABS.map(t => <button key={t.key} type="button" role="tab" id={`c4r-tab-${t.key}`} aria-selected={tab === t.key}
        aria-controls="c4r-tabpanel" className={tab === t.key ? 'is-active' : ''} onClick={() => setTab(t.key)}>
        {t.label}{t.key === 'roadmap' && request && <span className="c4r-tab-dot" title="A lesson is open" />}</button>)}
    </div>

    <div className="c4r-tabpanel" id="c4r-tabpanel" role="tabpanel" aria-labelledby={`c4r-tab-${tab}`}>
      {tab === 'dashboard' && <Dashboard result={result} coach={coach} onOpen={openActivity} onTab={setTab} />}
      {tab === 'gaps' && <>
        <SkillGaps gaps={result.skill_gaps} onEvidenceChange={handleEvidenceChange} />
        <EvidencePanel version={evidenceVersion} onEvidenceChange={handleEvidenceChange} />
      </>}
      {tab === 'confidence' && <ConfidenceAnalysis gaps={result.skill_gaps} onTab={setTab} />}
      {tab === 'style' && <LearningStyle result={result} onEdit={onEdit} />}
      {tab === 'priority' && (result.priorities.length ? <Priorities priorities={result.priorities} method={result.method} />
        : <section className="card c4r-section"><p>No skill gaps to prioritise: your evidence meets this career's requirements.</p></section>)}
      {tab === 'roadmap' && <AdaptiveRoadmap result={result} coach={coach} request={request} onOpen={openActivity}
        onClose={closeActivity} onAttempt={handleAttempt} onGenerate={handleGenerate} generating={generating} />}
      {tab === 'resources' && <Resources roadmap={result.roadmap} />}
      {tab === 'updates' && <Updates result={result} coach={coach} />}
    </div>

    {next && !(tab === 'roadmap' && request) && <div className="c4r-next-tab">
      <button type="button" onClick={() => { setTab(next.key); scrollToTabs() }}>View {next.label} <Icon name="arrow" size={14} /></button>
    </div>}
    <Method result={result} />
  </div>
}
