// Plain-language help for the Career prediction page: a "How to read this page" guide with a
// short glossary, and numbered chapter headings that group the sections into five simple steps.
import { useState } from 'react'
import Icon from '../../components/Icon.jsx'

const GUIDE_KEY = 'careernova-c3-guide'

// The five chapters of the page (ids are used by the chapter menu).
export const CHAPTERS = [
  { id: 'c3-ch-match', number: 1, title: 'Your best match', icon: 'career',
    text: 'The career that fits you best, its match score out of 100, and the main reasons for it.' },
  { id: 'c3-ch-personality', number: 2, title: 'Your personality', icon: 'personality',
    text: 'How the results of your Personality analysis added points to your career scores.' },
  { id: 'c3-ch-compare', number: 3, title: 'Compare careers', icon: 'grid',
    text: 'Your top 5 careers, why your #1 ranks above any other career you pick, and how many jobs are open.' },
  { id: 'c3-ch-plan', number: 4, title: 'Plan your next steps', icon: 'roadmap',
    text: 'Choose a dream career, see which skills would raise your score most, and try changes yourself.' },
  { id: 'c3-ch-trust', number: 5, title: 'How sure can you be?', icon: 'check',
    text: 'How stable your ranking is, automatic checks on the explanation, and how everything is calculated.' },
]

const STEPS = [
  { icon: 'career', title: 'See your best match', text: 'At the top: the career that fits your CV best, with a match score out of 100.' },
  { icon: 'spark', title: 'Read why', text: 'Green bars raised your score, red bars lowered it. Hover or tap anything with a dotted underline for help.' },
  { icon: 'grid', title: 'Compare and explore', text: 'Check your top 5, compare any career with your #1, and see real job demand and salaries.' },
  { icon: 'roadmap', title: 'Plan', text: 'Pick a dream career or a skill to learn and see how your score and rank would change.' },
]

const TERMS = [
  ['Match score', 'How well your skills fit a career, from 0 to 100. It compares you with about 900 careers; it is not a chance of getting hired.'],
  ['Factor points (SHAP)', 'SHAP is a standard method that splits a score into points per reason, so you can see exactly what raised or lowered it.'],
  ['LIME', 'A second explanation method. When SHAP and LIME agree, you can trust the explanation more.'],
  ['O*NET', 'The official U.S. occupation database (version 30.0). It lists the tools, skills and knowledge each career needs.'],
  ['Confidence range', 'The score range you could get if your CV skill levels were slightly different. A narrow range means a stable result.'],
  ['What-if', 'A re-calculation with one change, for example "learn Docker", to show how your score and rank would move.'],
]

export function ReadingGuide() {
  const [open, setOpen] = useState(() => { try { return localStorage.getItem(GUIDE_KEY) !== 'closed' } catch { return true } })
  function toggle() {
    setOpen(value => {
      try { localStorage.setItem(GUIDE_KEY, value ? 'closed' : 'open') } catch { /* not remembered */ }
      return !value
    })
  }
  return <section className={`c3-card c3-full c3-guide ${open ? 'is-open' : ''}`} aria-labelledby="c3-guide-title">
    <div className="c3-card-head">
      <div><h2 id="c3-guide-title" className="c3-guide-title"><Icon name="spark" size={18} /> How to read this page</h2>
        <p className="c3-card-sub">A two-minute guide to your results and the words used on this page.</p></div>
      <button type="button" className="c3-whynot-more" aria-expanded={open} aria-controls="c3-guide-body" onClick={toggle}>{open ? 'Hide guide' : 'Show guide'}</button>
    </div>
    {open && <div id="c3-guide-body" className="c3-guide-body">
      <ol className="c3-guide-steps">{STEPS.map((step, index) => <li key={step.title} style={{ '--i': index }}>
        <strong><span className="c3-guide-num" aria-hidden="true">{index + 1}</span>{step.title}</strong>
        <p>{step.text}</p>
      </li>)}</ol>
      <details className="c3-guide-terms"><summary>Words you will see on this page</summary>
        <dl>{TERMS.map(([term, meaning]) => <div key={term}><dt>{term}</dt><dd>{meaning}</dd></div>)}</dl>
      </details>
      <p className="c3-note">These results are estimates from your CV (and your personality, if you added it). Use them to explore options, not as a final decision.</p>
    </div>}
  </section>
}

export function Chapter({ id }) {
  const chapter = CHAPTERS.find(item => item.id === id)
  return <header id={id} className="c3-chapter">
    <span className="c3-chapter-num" aria-hidden="true">{chapter.number}</span>
    <div>
      <h2><span className="sr-only">Step {chapter.number}: </span>{chapter.title}</h2>
      <p>{chapter.text}</p>
    </div>
  </header>
}
