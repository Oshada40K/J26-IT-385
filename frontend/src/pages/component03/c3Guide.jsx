// Page structure for Career prediction: numbered chapter headings that group the sections into
// five simple steps, and the screen shown before a CV is uploaded.
import { Link } from 'react-router-dom'
import Icon from '../../components/Icon.jsx'
import { CHAPTERS, CHAPTER_STEP } from '../../content/component03Text.js'

// The five chapters of the page (ids are used by the chapter menu); names and text live in
// src/content/component03Text.js.
export { CHAPTERS }

// Shown on Career prediction before a CV is uploaded: no results are shown as if they were yours.
const PREVIEW = [
  { icon: 'career', title: 'Your best career', text: 'A match score out of 100' },
  { icon: 'grid', title: 'Your top 5', text: 'Compared side by side' },
  { icon: 'spark', title: 'Why, in charts', text: 'What raised or lowered each score' },
  { icon: 'roadmap', title: 'What to learn next', text: 'Skills that raise your score most' },
]

export function NoCvState({ onExample }) {
  return <section className="c3-card c3-full c3-nocv" aria-labelledby="c3-nocv-title">
    <div className="c3-nocv-flow" aria-hidden="true">
      <span className="c3-nocv-step"><Icon name="document" size={24} /></span><i />
      <span className="c3-nocv-step"><Icon name="skill" size={24} /></span><i />
      <span className="c3-nocv-step is-goal"><Icon name="career" size={24} /></span>
    </div>
    <h2 id="c3-nocv-title">Upload your CV to see your career matches</h2>
    <p>We compare the skills in your CV with about 900 careers. You get your best match, your top 5 and the reasons, shown as simple charts.</p>
    <ul className="c3-nocv-preview">{PREVIEW.map((item, index) => <li key={item.title} style={{ '--i': index }}>
      <span aria-hidden="true"><Icon name={item.icon} size={18} /></span><strong>{item.title}</strong><small>{item.text}</small>
    </li>)}</ul>
    <div className="c3-nocv-actions">
      <Link to="/" className="button">Upload your CV <Icon name="upload" size={16} /></Link>
      <button type="button" className="button button-secondary" onClick={onExample}>See an example first</button>
    </div>
  </section>
}

export function Chapter({ id }) {
  const chapter = CHAPTERS.find(item => item.id === id)
  return <header id={id} className="c3-chapter">
    <span className="c3-chapter-num" aria-hidden="true">{chapter.number}</span>
    <div>
      <h2><span className="sr-only">{CHAPTER_STEP(chapter.number)}</span>{chapter.title}</h2>
      <p>{chapter.text}</p>
    </div>
  </header>
}
