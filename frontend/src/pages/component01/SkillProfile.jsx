import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import Icon from '../../components/Icon.jsx'
import { ErrorState, PageLoader, ReloadButton, SkeletonDashboard } from '../../components/loading/index.js'
import { cached, candidateKey, hasCached, peek } from '../../api/resourceCache.js'
import { getSkillDetails } from './skillApi.js'
import './SkillProfile.css'

function ProfileIcon({ platform }) {
  return <svg width="17" height="17" viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">
    {platform === 'github' ? <path d="M12 .9a11.1 11.1 0 0 0-3.51 21.63c.55.1.76-.24.76-.54v-2.07c-3.09.67-3.74-1.31-3.74-1.31-.5-1.28-1.23-1.62-1.23-1.62-1.01-.69.08-.68.08-.68 1.12.08 1.7 1.15 1.7 1.15.99 1.69 2.59 1.2 3.22.92.1-.72.39-1.2.7-1.48-2.47-.28-5.06-1.24-5.06-5.49 0-1.21.43-2.2 1.14-2.97-.11-.28-.49-1.41.11-2.94 0 0 .93-.3 3.05 1.14a10.6 10.6 0 0 1 5.55 0c2.12-1.44 3.05-1.14 3.05-1.14.6 1.53.22 2.66.11 2.94.71.77 1.14 1.76 1.14 2.97 0 4.26-2.6 5.2-5.08 5.48.4.35.75 1.02.75 2.06v3.04c0 .3.2.65.77.54A11.1 11.1 0 0 0 12 .9Z" /> : <>
      <rect x="1" y="1" width="22" height="22" rx="2" />
      <path fill="white" d="M5 9h3v10H5z M6.5 4.7a1.7 1.7 0 1 0 0 3.4 1.7 1.7 0 0 0 0-3.4 M10 9h2.9v1.4c.5-.9 1.4-1.7 3-1.7 3.2 0 3.6 2.1 3.6 4.8V19h-3v-4.9c0-1.2 0-2.7-1.7-2.7s-1.9 1.3-1.9 2.6v5h-3Z" />
    </>}
  </svg>
}

// Job titles and knowledge areas found in the CV (career_evidence). Shown for every CV; for CVs that
// name no software tools (e.g. medicine) it is the main result, and Career prediction matches from it.
const hasCareerEvidence = result => Boolean(result?.career_evidence?.occupations?.length || result?.career_evidence?.knowledge_areas?.length)

function CareerEvidence({ evidence, noTools }) {
  const titles = evidence.occupations || []
  const areas = (evidence.knowledge_areas || []).slice(0, 6)
  return <section className="card skill-evidence" aria-labelledby="skill-evidence-title">
    <h2 id="skill-evidence-title">Professional experience found in your CV</h2>
    <p>{noTools
      ? 'Your CV describes professional experience rather than software tools, so no technical skill levels were estimated. These job titles and areas of expertise were found instead; Career prediction uses them to match your careers.'
      : 'Besides the technical skills, these job titles and areas of expertise were found in your CV.'}</p>
    {titles.length > 0 && <div className="skill-evidence-group"><h3>Job titles (O*NET occupations)</h3>
      <ul className="skill-evidence-list">{titles.slice(0, 5).map(item => <li key={item.code}>
        <strong>{item.title}</strong><span className="skill-evidence-meta">matched “{item.matched[0]}” · {item.mentions} mention{item.mentions > 1 ? 's' : ''}</span>
        {item.evidence[0] && <blockquote><small>from your CV</small>{item.evidence[0]}</blockquote>}
      </li>)}</ul></div>}
    {areas.length > 0 && <div className="skill-evidence-group"><h3>Areas of expertise</h3>
      <div className="skill-evidence-areas">{areas.map(area => <article key={area.area} className="skill-evidence-area">
        <strong>{area.area}</strong>
        <ul className="skill-evidence-terms">{area.terms.map(term => <li key={term}>{term}</li>)}</ul>
        {area.examples?.[0] && <details><summary>View CV evidence</summary><blockquote>{area.examples[0]}</blockquote></details>}
      </article>)}</div></div>}
    <p className="skill-evidence-note">Explicit matches against O*NET 30.0 job titles and knowledge areas. They describe what your CV mentions, not a verified competency level.</p>
  </section>
}

export default function SkillProfile() {
  // Show the last result at once when returning to this page; refresh it in the background.
  const cacheKey = candidateKey('c01:details')
  const [result, setResult] = useState(() => peek(cacheKey) ?? null)
  const [fresh] = useState(() => !hasCached(cacheKey)) // only animate content that was not on screen before
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [reload, setReload] = useState(0)
  useEffect(() => {
    let active = true
    setLoading(true)
    setError('')
    cached(cacheKey, getSkillDetails).then(data => { if (active) setResult(data) }).catch(err => { if (active) setError(err.message) }).finally(() => { if (active) setLoading(false) })
    return () => { active = false }
  }, [cacheKey, reload])
  const retry = () => setReload(value => value + 1)
  return <div className="page">
    <div className="page-heading"><div><p className="eyebrow">YOUR CV, EXPLAINED</p><h1>Your technical strengths</h1><p className="page-description">Estimated skill levels based on the evidence in your CV.</p></div><div className="page-actions">{(result || loading || error) && <ReloadButton onClick={retry} loading={loading} />}<Link className="button button-secondary" to="/">Upload another CV <Icon name="upload" size={17} /></Link></div></div>
    {loading && !result ? <PageLoader variant="skills" label="Loading your assessment…" skeleton={<SkeletonDashboard />} /> : error && !result ? <ErrorState title="We could not load your skills" message={error} onRetry={retry} /> : !result ? <div className={`card skill-empty ${fresh ? 'fx-reveal' : ''}`}><span className="component-icon"><Icon name="document" size={25} /></span><h2>Start with your CV</h2><p>Upload a PDF or DOCX to discover your skills and the evidence behind each estimate.</p><Link className="button" to="/">Choose your CV <Icon name="arrow" size={17} /></Link></div> : <div className={fresh ? 'fx-stagger' : ''} aria-busy={loading}>
      {error && <ErrorState title="We could not refresh your skills" message={error} onRetry={retry} />}
      <div className="skill-result-summary card"><span className="status status-ai"><Icon name="check" size={15} /> Assessment complete</span><strong>{result.skills.length} technical skills identified</strong><p>{result.limitations}</p></div>
      {['github', 'linkedin'].some(platform => result.external_profiles?.some(profile => profile.platform === platform)) && <div className="skill-profile-detection" aria-label="Detected profiles">
        {['github', 'linkedin'].filter(platform => result.external_profiles.some(profile => profile.platform === platform)).map(platform => <span className={`skill-profile-chip skill-profile-chip-${platform}`} key={platform}><ProfileIcon platform={platform} />{platform === 'github' ? 'GitHub Profile Detected' : 'LinkedIn Profile Detected'}</span>)}
      </div>}
      {result.skills.length === 0 && !hasCareerEvidence(result) && <div className="card"><h2>No recognized technical skills found</h2><p>Your CV was processed successfully. Add specific technologies and examples of your work, then upload an updated CV.</p></div>}
      {hasCareerEvidence(result) && <CareerEvidence evidence={result.career_evidence} noTools={result.skills.length === 0} />}
      <div className={`skill-results-grid ${fresh ? 'fx-stagger' : ''}`}>{result.skills.map(skill => <article className="card skill-result" key={skill.name}><div className="skill-result-heading"><h2>{skill.name}</h2><span className="skill-level">{skill.level}<small>/ 5 estimated</small></span></div><div className="skill-level-bars" aria-hidden="true">{[1,2,3,4,5].map(level => <span key={level} className={level <= skill.level ? 'filled' : ''} />)}</div><p className="skill-confidence">{skill.confidence === 'low' ? 'Limited evidence · review recommended' : 'Moderate evidence'} · {skill.status.replaceAll('_', ' ')}</p><p>{skill.reason}</p><details><summary>View CV evidence ({skill.evidence.length})</summary>{skill.evidence.map((evidence, index) => <blockquote key={index}><small>{evidence.section}</small>{evidence.text}</blockquote>)}</details></article>)}</div>
      {!!result.external_profiles.length && <section className="card skill-profile-links"><h2>Profiles found in your CV</h2><p>Identifiers only. Ownership and external experience have not been verified.</p>{result.external_profiles.map(profile => <a key={profile.platform} href={profile.url} target="_blank" rel="noopener noreferrer">{profile.platform === 'github' ? 'GitHub' : 'LinkedIn'}: {profile.handle} <Icon name="arrow" size={15} /></a>)}</section>}
      <details className="card skill-method"><summary>Assessment method and limitations</summary><p>{result.assessment_method} · {result.model_version}</p>{result.warnings.map((warning, index) => <p key={index}>{warning}</p>)}</details>
    </div>}
  </div>
}
