// Pop-up after a CV is analysed: fill in Personality analysis (Component 2) for better career
// matches, or skip and see matches from the CV only.
import { useEffect, useRef } from 'react'
import Icon from '../../components/Icon.jsx'

export default function PersonalityPrompt({ skillCount, onFill, onSkip }) {
  const dialog = useRef(null)
  const fillButton = useRef(null)
  useEffect(() => {
    const previous = document.activeElement
    fillButton.current?.focus()
    const onKey = event => {
      if (event.key === 'Escape') onSkip()
      if (event.key === 'Tab') {             // keep focus inside the dialog
        const items = dialog.current.querySelectorAll('button')
        const first = items[0], last = items[items.length - 1]
        if (event.shiftKey && document.activeElement === first) { event.preventDefault(); last.focus() }
        else if (!event.shiftKey && document.activeElement === last) { event.preventDefault(); first.focus() }
      }
    }
    document.addEventListener('keydown', onKey)
    document.body.style.overflow = 'hidden'
    return () => { document.removeEventListener('keydown', onKey); document.body.style.overflow = ''; previous?.focus?.() }
  }, [onSkip])

  return <div className="pp-backdrop" role="presentation" onMouseDown={event => { if (event.target === event.currentTarget) onSkip() }}>
    <div ref={dialog} className="pp-dialog" role="dialog" aria-modal="true" aria-labelledby="pp-title" aria-describedby="pp-text">
      <span className="pp-icon" aria-hidden="true"><Icon name="personality" size={26} /></span>
      <p className="pp-done"><Icon name="check" size={14} /> CV analysed{typeof skillCount === 'number' ? ` · ${skillCount} skill${skillCount === 1 ? '' : 's'} found` : ''}</p>
      <h2 id="pp-title">Add your personality for better career matches?</h2>
      <p id="pp-text">Your career matches can use your CV only, or your CV <strong>and</strong> your personality. The personality analysis takes about 10 minutes: a short questionnaire, a few written answers and workplace scenarios. Your soft skills then come from your own answers instead of a standard profile.</p>
      <ul className="pp-points">
        <li><Icon name="check" size={14} /> Fill: matches use your CV and your personality results</li>
        <li><Icon name="check" size={14} /> Skip: matches use your CV only (you can add personality later)</li>
      </ul>
      <div className="pp-actions">
        <button ref={fillButton} type="button" className="button" onClick={onFill}>Fill personality analysis <Icon name="arrow" size={16} /></button>
        <button type="button" className="button button-secondary" onClick={onSkip}>Skip, use my CV only</button>
      </div>
    </div>
  </div>
}
