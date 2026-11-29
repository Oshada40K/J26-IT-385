// "Add your tools": tools the student uses that Component 1 did not find in the CV (its skill list
// is mainly IT, so e.g. a doctor's CV can come back empty). Saved in this browser per candidate and
// sent with every career request; the backend merges them with the CV skills as self-reported.
import { useEffect, useState } from 'react'
import Icon from '../../components/Icon.jsx'
import { API_BASE_URL } from '../../api/client.js'
import { invalidate } from '../../api/resourceCache.js'
import { manualSkills, saveManualSkills, searchTools } from './careerApi.js'

export function ManualSkills({ candidateId, required = false }) {
  const [skills, setSkills] = useState(() => manualSkills(candidateId))
  const [open, setOpen] = useState(required)
  const [query, setQuery] = useState('')
  const [hits, setHits] = useState([])
  const saved = JSON.stringify(manualSkills(candidateId))
  const dirty = JSON.stringify(skills) !== saved

  useEffect(() => {
    if (query.trim().length < 2) { setHits([]); return undefined }
    const timer = setTimeout(() => searchTools(API_BASE_URL, query).then(setHits).catch(() => setHits([])), 250)
    return () => clearTimeout(timer)
  }, [query])

  function add(name) {
    setSkills(list => list.some(s => s.name === name) ? list : [...list, { name, level: 3 }])
    setQuery('')
    setHits([])
  }
  function apply() {
    saveManualSkills(candidateId, skills)
    invalidate('c03')                        // cached career results used the old profile
    window.location.reload()                 // every section reloads with the new tools
  }

  return <section className={`c3-card c3-full c3-manual ${required ? 'is-required' : ''}`} aria-labelledby="c3-manual-title">
    <div className="c3-card-head">
      <div>
        <h3 id="c3-manual-title">{required ? 'We could not find skills the career model can use in your CV' : 'Add tools not found in your CV'}</h3>
        <p className="c3-card-sub">{required
          ? 'Skill assessment currently reads mainly IT skills, so tools from fields like medicine, engineering or transport can be missed. Add the tools you use and rate yourself 1–5.'
          : `Using a tool your CV did not show? Add it with your level. ${skills.length ? `${skills.length} added.` : ''}`}</p>
      </div>
      {!required && <button type="button" className="c3-whynot-more" aria-expanded={open} onClick={() => setOpen(v => !v)}>{open ? 'Close' : 'Add tools'}</button>}
    </div>
    {open && <div className="c3-manual-body">
      <div className="c3-whynot-search">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true"><circle cx="11" cy="11" r="7" /><path d="m20 20-3.5-3.5" /></svg>
        <input type="text" role="combobox" aria-expanded={hits.length > 0} aria-controls="c3-tool-list" aria-label="Search tools, for example Epic Systems"
          placeholder="Search tools, e.g. Epic Systems, AutoCAD, MEDITECH…" value={query} onChange={e => setQuery(e.target.value)} />
        {hits.length > 0 && <ul id="c3-tool-list" role="listbox" className="c3-whynot-options">
          {hits.map(hit => <li key={hit.name} role="option" aria-selected="false" onMouseDown={e => { e.preventDefault(); add(hit.name) }}>
            {hit.name}<span>used in {hit.occupations} careers</span></li>)}
        </ul>}
      </div>
      {skills.length > 0 && <ul className="c3-manual-list">{skills.map(skill => <li key={skill.name}>
        <span className="c3-manual-name">{skill.name}</span>
        <span className="c3-manual-levels" role="group" aria-label={`Your level in ${skill.name}`}>
          {[1, 2, 3, 4, 5].map(level => <button key={level} type="button" aria-pressed={skill.level === level} className={skill.level === level ? 'is-on' : ''}
            onClick={() => setSkills(list => list.map(s => s.name === skill.name ? { ...s, level } : s))}>{level}</button>)}
        </span>
        <button type="button" className="c3-manual-remove" aria-label={`Remove ${skill.name}`} onClick={() => setSkills(list => list.filter(s => s.name !== skill.name))}>
          <Icon name="close" size={14} /></button>
      </li>)}</ul>}
      <div className="c3-study-actions">
        <button type="button" className="c3-study-save" disabled={!dirty || (required && !skills.length)} onClick={apply}>
          {required ? 'Show my career matches' : 'Update my matches'}</button>
        <span className="c3-note">Levels: 1 beginner · 3 working knowledge · 5 expert. Added tools are self-reported, so the confidence ranges treat them as low-evidence. They stay in this browser only.</span>
      </div>
    </div>}
  </section>
}

// Shown when the CV names no software tools and careers were matched from job titles and knowledge.
export function ExperienceBanner({ evidence, sentences = [] }) {
  const titles = evidence?.occupations || []
  const areas = evidence?.knowledge_areas || []
  return <section className="c3-card c3-full c3-experience" aria-labelledby="c3-exp-title">
    <div className="c3-card-head">
      <div><h3 id="c3-exp-title">Matched from your work experience</h3>
        <p className="c3-card-sub">Your CV names no software tools, so your careers were matched from the job titles and the subjects your CV talks about (O*NET 30.0).</p></div>
      <span className="c3-whynot-badge"><Icon name="document" size={14} /> Evidence match</span>
    </div>
    <div className="c3-experience-grid">
      {titles.length > 0 && <div><h5>Job titles found</h5>
        <ul className="c3-chips">{titles.slice(0, 6).map((t, i) => <li key={t.code} className="c3-chip have" style={{ '--i': i }}>{t.title}</li>)}</ul></div>}
      {areas.length > 0 && <div><h5>What your CV talks about most</h5>
        <ul className="c3-exp-bars">{areas.slice(0, 5).map((a, i) => <li key={a.area} style={{ '--i': i }}>
          <span className="c3-exp-area">{a.area}</span>
          <span className="c3-exp-track" aria-hidden="true"><i style={{ '--w': a.weight / Math.max(areas[0].weight, 0.01) }} /></span>
          <span className="sr-only">{Math.round((a.weight / Math.max(areas[0].weight, 0.01)) * 100)}% of the top area</span>
        </li>)}</ul></div>}
    </div>
    {sentences.length > 0 && <blockquote className="c3-experience-quote">“{sentences[0]}”<small> from your CV</small></blockquote>}
    <p className="c3-note">Some tools on this page (what-if, skill sandbox, effort plan, confidence ranges, trust checks) need software tools from a CV, so they are hidden for this CV.</p>
  </section>
}
