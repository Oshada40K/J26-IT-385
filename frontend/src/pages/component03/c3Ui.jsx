// Small building blocks for the Career prediction page: scroll reveal (once), tooltips,
// count-up numbers, an accordion and plain-language panel headings. Animation is CSS
// (transform/opacity), started by a class when the element is first seen; the global
// reduced-motion rule turns it off.
import { Fragment, useEffect, useId, useRef, useState } from 'react'
import { useInViewport } from '../home/viewport.js'
import { useCountUp } from '../home/useCountUp.js'
import { LABELS, TERMS } from '../../content/component03Text.js'
import { linkTerms } from './c3Model.js'

const TERM_NAMES = Object.keys(TERMS)

// Fires once when the element is first on screen.
export function useSeen(amount = 0.2) {
  const ref = useRef(null)
  return [ref, useInViewport(ref, { amount, once: true })]
}

// Width of an element in pixels (updates on resize), for charts drawn at their real size.
export function useWidth(fallback = 560) {
  const ref = useRef(null)
  const [width, setWidth] = useState(fallback)
  useEffect(() => {
    const element = ref.current
    if (!element) return undefined
    const measure = () => setWidth(Math.max(280, Math.round(element.getBoundingClientRect().width)))
    measure()
    if (typeof ResizeObserver === 'undefined') return undefined
    const observer = new ResizeObserver(measure)
    observer.observe(element)
    return () => observer.disconnect()
  }, [])
  return [ref, width]
}

// A page section that rises in once. `id` is used by the section nav.
export function Section({ id, className = '', children, amount = 0.12, as: Tag = 'section', ...props }) {
  const [ref, seen] = useSeen(amount)
  return <Tag ref={ref} id={id} className={`c3-reveal ${seen ? 'is-in' : ''} ${className}`} {...props}>{children}</Tag>
}

// Hover/focus tooltip. The trigger is focusable and described by the tip.
export function Tip({ text, children, className = '', as: Tag = 'span' }) {
  const id = useId()
  return <Tag className={`c3-tip ${className}`} tabIndex={0} aria-describedby={id}>
    {children}<span role="tooltip" id={id} className="c3-tip-body">{text}</span>
  </Tag>
}

// A technical word with an ⓘ tooltip that gives its plain meaning (from TERMS).
export function Term({ name, children }) {
  return <Tip text={TERMS[name]} className="c3-term">{children ?? name}<span className="c3-term-i" aria-hidden="true">ⓘ</span></Tip>
}

// Text in which the first mention of each technical word gets an ⓘ tooltip.
export function Rich({ text }) {
  if (typeof text !== 'string') return text ?? null
  return linkTerms(text, TERM_NAMES).map((part, index) => part.term
    ? <Term key={index} name={part.term}>{part.text}</Term>
    : <Fragment key={index}>{part.text}</Fragment>)
}

// Panel heading: a plain title, an optional lead line, the technical method in a small grey tag,
// then one line on what the panel shows and one on how to read it.
export function PanelHead({ title, lead, method, shows, read, as: Heading = 'h3', id }) {
  return <div className="c3-panel-head">
    <Heading id={id}>{title}</Heading>
    {lead && <p className="c3-lead">{lead}</p>}
    {method && <span className="c3-method-tag"><Rich text={method} /></span>}
    {shows && <p className="c3-shows"><b>{LABELS.shows}</b> <Rich text={shows} /></p>}
    {read && <p className="c3-read"><b>{LABELS.read}</b> <Rich text={read} /></p>}
  </div>
}

// Counts from 0 once `active` (critically damped; reduced motion jumps straight to the value).
export function Count({ value, active, decimals = 0, suffix = '' }) {
  const shown = useCountUp(value, { active })
  return <>{(active ? shown : 0).toFixed(decimals)}{suffix}</>
}

export function Accordion({ title, children, className = '' }) {
  const [open, setOpen] = useState(false)
  const id = useId()
  return <div className={`c3-accordion ${open ? 'is-open' : ''} ${className}`}>
    <button type="button" className="c3-accordion-button" aria-expanded={open} aria-controls={id} onClick={() => setOpen(value => !value)}>
      <span>{title}</span><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" aria-hidden="true"><path d="m6 9 6 6 6-6" /></svg>
    </button>
    <div id={id} className="c3-accordion-body" hidden={!open}>{children}</div>
  </div>
}

// Check / minus icons that draw themselves (stroke draw, small SVG).
export function Mark({ down }) {
  return <svg className="c3-mark" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path d={down ? 'M6 12h12' : 'm5 12.5 4.5 4.5L19 7.5'} pathLength="1" />
  </svg>
}
