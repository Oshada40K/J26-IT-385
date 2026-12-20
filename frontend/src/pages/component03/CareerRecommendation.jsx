// Owner: Oshada - Component 03: Explainable Career Recommendation.
// Loads the three career APIs and presents them as one result view. The backend
// builds the recommendation from the Component 01 and 02 profiles for the saved candidate.
// Page sections (c3Sections.jsx): best-match hero + gauge, why + SHAP factors, skills,
// what-if (single skill changes), other paths, confidence, top 5, method. The data loading
// below is unchanged; the redesign is presentation only.
import { useCallback, useEffect, useRef, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import Icon from '../../components/Icon.jsx'
import { useInViewport } from '../home/viewport.js'
import { gainsByTechnology, isTechnicalFactor, usableUnknownSkills } from './c3Model.js'
import { UNUSED } from '../../content/component03Text.js'
import { ConfidenceSection, Hero, MethodSection, PathsSection, SkillsSection, TopJobsSection, WhatIfSection, WhySection } from './c3Sections.jsx'
import { WhyNotSection } from './c3WhyNot.jsx'
import { GoalSection, QualitySection } from './c3Goal.jsx'
import { MarketFitSection } from './c3Market.jsx'
import { ExploreSection, NarrativeSection } from './c3Explore.jsx'
import { PersonalityXaiSection } from './c3PersonalityXai.jsx'
import { ExperienceBanner, ManualSkills } from './c3Manual.jsx'
import { setPersonalityChoice } from '../home/personalityChoice.js'
import { FeedbackButtons, FeedbackNote, FeedbackProvider, StudySection } from './c3Research.jsx'
import { CHAPTERS, Chapter, NoCvState } from './c3Guide.jsx'
import { API_BASE_URL } from '../../api/client.js'
import { savedSession } from '../component01/skillApi.js'
import { ENDPOINTS, NO_SKILLS_CODE, describeCareerError, getCareerInsights, getCareerResult } from './careerApi.js'
import { PageLoader, ReloadButton, SkeletonCareer, Spinner } from '../../components/loading/index.js'
import { cached, candidateKey, hasCached, peek, prime } from '../../api/resourceCache.js'
import './CareerRecommendation.css'

const emptyState = { loading: false, data: null, error: null }
const cacheKey = (key) => candidateKey(`c03:${key}`)
const INSIGHTS_KEY = 'insights'

export default function CareerRecommendation() {
  const location = useLocation()
  const [prediction] = useState(() => {
    const state = location.state
    return state?.candidateId === savedSession()?.candidate_id && state?.careerResults ? state.careerResults : null
  })
  const [fresh] = useState(() => !Object.keys(ENDPOINTS).some((key) => hasCached(cacheKey(key))))
  // Results passed from the CV upload, else the last results seen on this page, else nothing yet.
  const [results, setResults] = useState(() => prediction || Object.fromEntries(Object.keys(ENDPOINTS).map((key) =>
    [key, hasCached(cacheKey(key)) ? { ...emptyState, data: peek(cacheKey(key)) } : emptyState])))
  // Before a CV is uploaded nothing is shown as if it were the student's result; an example
  // (the sample profile) is shown only when they ask for it.
  const noCv = !savedSession()?.candidate_id
  const [example, setExample] = useState(false)
  const [insights, setInsights] = useState(() =>
    hasCached(cacheKey(INSIGHTS_KEY)) ? { ...emptyState, data: peek(cacheKey(INSIGHTS_KEY)) } : emptyState)

  async function load(key) {
    setResults((prev) => ({ ...prev, [key]: { ...prev[key], loading: true, error: null } }))
    try {
      const data = await cached(cacheKey(key), () => getCareerResult(key, API_BASE_URL, savedSession()))
      setResults((prev) => ({ ...prev, [key]: { loading: false, data, error: null } }))
      return data
    } catch (err) {
      // Keep results already on screen; the error banner offers a retry.
      setResults((prev) => ({ ...prev, [key]: { loading: false, data: prev[key].data, error: describeCareerError(err, API_BASE_URL) } }))
      return null
    }
  }

  // The insights API is slower (about 60 extra model passes), so it has its own state and
  // never blocks the core result view. Failures here only hide the insight cards.
  async function loadInsights() {
    setInsights((prev) => ({ ...prev, loading: true, error: null }))
    try {
      const data = await cached(cacheKey(INSIGHTS_KEY), () => getCareerInsights(API_BASE_URL, savedSession()))
      setInsights({ loading: false, data, error: null })
    } catch (err) {
      setInsights((prev) => ({ loading: false, data: prev.data, error: describeCareerError(err, API_BASE_URL) }))
    }
  }

  // The what-if / confidence insights need the trained tools model, so they load after the core
  // results and are skipped for CVs matched from job titles and knowledge (experience mode).
  const loadAll = async () => {
    const loaded = await Promise.all(Object.keys(ENDPOINTS).map(load))
    if (loaded.some(Boolean) && !loaded.some(data => data?.mode === 'experience')) await loadInsights()
  }
  const states = Object.values(results)
  const anyLoading = states.some((r) => r.loading)
  const errors = [...new Set(states.map((r) => r.error).filter(Boolean))]
  // Component 1 found no usable skills in the CV: ask for tools instead of showing a raw error.
  const noSkills = errors.some(e => e.includes(NO_SKILLS_CODE))

  // Load automatically unless results were passed from the CV upload (those are cached for later
  // visits). Cached results stay on screen while they are refreshed in the background.
  useEffect(() => {
    if (prediction) {
      Object.entries(prediction).forEach(([key, r]) => { if (r.data) prime(cacheKey(key), r.data) })
      if (!Object.values(prediction).some(r => r.data?.mode === 'experience')) loadInsights()
    } else if (!noCv) loadAll()
  }, []) // eslint-disable-line react-hooks/exhaustive-deps

  const best = results.bestJob.data
  const top = results.topJobs.data
  const why = results.explanation.data
  const metadata = best || top || why
  const isSample = !savedSession()?.candidate_id
  // Only show insights that belong to the recommendation on screen.
  const extra = insights.data && (!metadata || insights.data.candidate_id === metadata.candidate_id) ? insights.data : null
  // Experience mode: the CV names no tools, so careers were matched from job titles and knowledge
  // (Component 1 career evidence). Tool-based analyses are not offered in this mode.
  const experienceMode = [best, top, why].some(r => r?.mode === 'experience')
  // Soft skills from the student's own saved Personality analysis (Component 2), not the sample profile.
  const ownPersonality = [best, top, why].some(r => r?.soft_source === 'component02')
  const skippedPersonality = [best, top, why].some(r => r?.soft_source === 'skipped')
  // CV words that are not in the O*NET catalogue, without headings like "Page 2".
  const unusedSkills = usableUnknownSkills(best?.unrecognised_skills || [])
  // Tool names that can appear in the plain-language story (shown with their short names).
  const storyTools = why ? [...why.matched_technologies, ...why.skills_to_learn, ...(extra?.counterfactuals?.actions || []).map(a => a.technology)] : []

  // Interactions: what-if preview on the gauge, factor -> reason highlight, chip -> what-if row.
  const heroRef = useRef(null)
  const [hovered, setHovered] = useState(null)
  const [pinned, setPinned] = useState(null)
  const [focus, setFocus] = useState(null)
  const [flash, setFlash] = useState(null)
  const preview = hovered || pinned
  const reduced = typeof window !== 'undefined' && window.matchMedia?.('(prefers-reduced-motion: reduce)').matches
  const scrollTo = useCallback(id => document.getElementById(id)?.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' }), [reduced])
  function showSkill(skill) {
    const row = document.querySelector(`#c3-whatif [data-technology="${CSS.escape(skill)}"]`)
    if (row) { row.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'center' }); setFlash(skill); setTimeout(() => setFlash(null), 1800) }
    else scrollTo('c3-whatif')
  }
  const busy = anyLoading || insights.loading

  if (noCv && !example) return (
    <div className="page accent-career c3-page">
      <div className="c3-header">
        <div>
          <p className="eyebrow">CAREER PREDICTION</p>
          <h1 className="c3-title">Find your direction. Understand why.</h1>
          <p className="page-description">Your best career match, your top 5 careers and clear reasons for each, with ideas for what to learn next.</p>
        </div>
      </div>
      <NoCvState onExample={() => { setExample(true); loadAll() }} />
    </div>
  )

  return (
    <div className={`page accent-career c3-page ${busy && metadata ? 'is-refreshing' : ''}`} aria-busy={busy}>
      <div className="c3-header">
        <div>
          <p className="eyebrow">CAREER PREDICTION</p>
          <h1 className="c3-title" aria-label="Find your direction. Understand why.">
            {'Find your direction. Understand why.'.split(' ').map((word, index) => <span key={index} className="c3-word" aria-hidden="true"><span style={{ '--i': index }}>{word}</span></span>)}
          </h1>
          <p className="page-description">Your best career match, your top 5 careers and clear reasons for each, with ideas for what to learn next.</p>
          {!isSample && (ownPersonality
            ? <span className="c3-pill">● Based on your CV skills and your personality results</span>
            : skippedPersonality
            ? <span className="c3-pill c3-pill-muted">● Based on your CV only (you skipped the personality analysis) · <Link to="/component02" state={{ fromCv: true }} onClick={() => setPersonalityChoice(savedSession()?.candidate_id, 'fill')}>Add your personality</Link></span>
            : <span className="c3-pill c3-pill-muted">● Based on your CV and a standard personality profile · <Link to="/component02">Complete Personality analysis</Link> to use your own</span>)}
        </div>
        <ReloadButton className="c3-refresh" onClick={loadAll} loading={busy} loadingLabel="Analysing…" />
      </div>

      {experienceMode && <ExperienceBanner evidence={best?.evidence} sentences={why?.evidence_sentences} />}

      {isSample && <div className="c3-sample" role="note">
        <span className="c3-sample-icon"><Icon name="alert" size={18} /></span>
        <div><strong>You are looking at an example result.</strong><p>Upload your CV on the Home page to see careers that fit you.</p></div>
        <div className="c3-sample-actions">
          <Link to="/" className="c3-sample-button">Upload your CV <Icon name="arrow" size={15} /></Link>
          <button type="button" className="c3-sample-hide" onClick={() => setExample(false)}>Hide example</button>
        </div>
      </div>}

      {noSkills && <ManualSkills candidateId={savedSession()?.candidate_id} required />}

      {errors.filter(e => !e.includes(NO_SKILLS_CODE)).map((error) => (
        <div className="c3-error fx-reveal" role="alert" key={error}>
          <span>{error}</span>
          <ReloadButton onClick={loadAll} loading={anyLoading} label="Try again" loadingLabel="Retrying…" />
        </div>
      ))}

      {anyLoading && !metadata && <PageLoader variant="career" label="Finding your best career matches…" skeleton={<SkeletonCareer />} />}

      {metadata && <SectionNav heroRef={heroRef} onGo={scrollTo} hasWhy={Boolean(why)} hasTop={Boolean(top)} experienceMode={experienceMode} />}

      <div className={fresh ? 'fx-stagger' : undefined}>
        {/* 1. Your best match */}
        {(best || top) && <Chapter id="c3-ch-match" />}
        {(best || top) && (
          <Hero
            heroRef={heroRef}
            title={best?.best_job || top.jobs[0].job}
            score={why?.match_score ?? top?.jobs[0].score}
            occupations={metadata.eligible_occupations}
            matchedCount={why?.matched_technologies.length || 0}
            skills={why?.matched_technologies || []}
            uncertainty={extra?.uncertainty}
            preview={preview}
            onWhy={() => scrollTo('c3-why')}
          />
        )}
        {why && (
          <>
            <WhySection reasons={why.key_reasons} factors={why.factors} score={why.match_score} shapText={why.explanation.split(/(?<=\.)\s+/).filter(Boolean)} focus={focus} onFocus={setFocus} />
            {!experienceMode && <NarrativeSection tools={storyTools} />}
            <SkillsSection matched={why.matched_technologies} toLearn={why.skills_to_learn} gains={gainsByTechnology(extra?.counterfactuals?.actions)}
              target={extra?.counterfactuals?.target || best?.best_job} highlightMatched={Boolean(focus && isTechnicalFactor(focus))} onLearn={showSkill} />
          </>
        )}

        {/* 2. Your personality (not used when the CV was matched from job titles) */}
        {why && !experienceMode && <Chapter id="c3-ch-personality" />}
        {why && !experienceMode && <PersonalityXaiSection ownPersonality={ownPersonality} skipped={skippedPersonality} />}

        {/* 3. Compare careers */}
        {top && <Chapter id="c3-ch-compare" />}
        {top && <FeedbackProvider candidateId={metadata.candidate_id}><TopJobsSection jobs={top.jobs} renderExtra={job => <FeedbackButtons job={job} />} footer={<FeedbackNote />} /></FeedbackProvider>}
        {top && <WhyNotSection bestTitle={best?.best_job || top.jobs[0].job} topJobs={top.jobs} candidateId={metadata.candidate_id} />}
        {top && <MarketFitSection candidateId={metadata.candidate_id} />}

        {/* 4. Plan your next steps */}
        {top && <Chapter id="c3-ch-plan" />}
        {top && <GoalSection bestTitle={best?.best_job || top.jobs[0].job} topJobs={top.jobs} candidateId={metadata.candidate_id} />}
        {metadata && !extra && insights.loading && !experienceMode && (
          <div className="c3-card c3-full c3-insights-pending" role="status">
            <Spinner /> <span>Working out which skill changes would raise your score…</span>
          </div>
        )}
        {metadata && !extra && insights.error && !insights.loading && !insights.error.includes('EXPERIENCE_MODE') && (
          <div className="c3-error fx-reveal" role="alert">
            <span>The what-if ideas could not be loaded: {insights.error}</span>
            <ReloadButton onClick={loadInsights} loading={insights.loading} label="Try again" loadingLabel="Retrying…" />
          </div>
        )}
        {extra && (
          <div className="c3-grid">
            <WhatIfSection cf={extra.counterfactuals} preview={preview} pinned={pinned} flash={flash}
              onHover={setHovered} onPin={action => setPinned(current => current?.technology === action.technology ? null : action)} />
            <PathsSection cf={extra.counterfactuals} />
          </div>
        )}
        {top && <ExploreSection bestTitle={best?.best_job || top.jobs[0].job} skillsToLearn={why?.skills_to_learn || []} experienceMode={experienceMode}
          detectedAreas={(best?.evidence?.knowledge_areas || []).map(a => a.area)} ownPersonality={ownPersonality} />}

        {/* 5. How sure can you be? */}
        {metadata && <Chapter id="c3-ch-trust" />}
        {extra && <ConfidenceSection unc={extra.uncertainty} stability={extra.explanation_stability} />}
        {metadata && !experienceMode && <QualitySection candidateId={metadata.candidate_id} />}
        {unusedSkills.length > 0 && <p className="c3-note c3-unrecognised">{UNUSED.line(unusedSkills.join(', '))}</p>}
        {metadata && <MethodSection data={metadata} />}
        {metadata && <StudySection />}
      </div>
    </div>
  )
}

// Sticky chapter menu, shown once the hero has scrolled away. The active chapter follows scroll.
function SectionNav({ heroRef, onGo, hasWhy, hasTop, experienceMode }) {
  const heroVisible = useInViewport(heroRef)
  const shownChapters = { 'c3-ch-match': true, 'c3-ch-personality': hasWhy && !experienceMode, 'c3-ch-compare': hasTop,
    'c3-ch-plan': hasTop, 'c3-ch-trust': true }
  const items = CHAPTERS.filter(chapter => shownChapters[chapter.id]).map(chapter => [chapter.id, `${chapter.number}. ${chapter.title}`])
  const ids = items.map(([id]) => id).join()
  const [active, setActive] = useState(items[0][0])
  useEffect(() => {
    let frame = 0
    const list = ids.split(',')
    const update = () => {
      frame = 0
      let current = list[0]
      for (const id of list) { const el = document.getElementById(id); if (el && el.getBoundingClientRect().top <= 160) current = id }
      setActive(current)
    }
    const onScroll = () => { if (!frame) frame = requestAnimationFrame(update) }
    update()
    window.addEventListener('scroll', onScroll, { passive: true })
    return () => { window.removeEventListener('scroll', onScroll); cancelAnimationFrame(frame) }
  }, [ids])
  const shown = Boolean(heroRef.current) && !heroVisible
  return <nav className={`c3-section-nav ${shown ? 'is-shown' : ''}`} aria-label="Sections on this page" aria-hidden={!shown}>
    {items.map(([id, label]) => <button key={id} type="button" tabIndex={shown ? 0 : -1} className={active === id ? 'is-active' : ''}
      aria-current={active === id ? 'true' : undefined} onClick={() => onGo(id)}>{label}</button>)}
  </nav>
}
