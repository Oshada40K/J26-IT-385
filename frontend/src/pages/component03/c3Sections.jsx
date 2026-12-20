// Owner: Oshada - Component 03 result sections. Presentation only: every number shown comes
// from the career APIs (best-job, top-jobs, explanation, insights) unchanged. The words come from
// src/content/component03Text.js; numbers use one decimal (dec1).
import { useRef, useState } from 'react'
import { useInViewport } from '../home/viewport.js'
import { useCountUp } from '../home/useCountUp.js'
import { Link } from 'react-router-dom'
import Icon from '../../components/Icon.jsx'
import { Accordion, Count, Mark, PanelHead, Rich, Section, Tip, useSeen } from './c3Ui.jsx'
import { confidenceShares, dec1, factorName, gapToTop, isNarrow, isTechnicalFactor, levelPhrase, NARROW_BAND, pct, rangeLabel, reasonMatches,
  scoreBuild, signed1, toolName, zoomAxis } from './c3Model.js'
import { BUILD, CONFIDENCE, FACTORS, HERO, METHOD, PATHS, SKILLS, TERMS, TOP5, WHAT_IF } from '../../content/component03Text.js'

const RADIUS = 64
const CIRCUMFERENCE = 2 * Math.PI * RADIUS
const arcOffset = score => CIRCUMFERENCE * (1 - Math.max(0, Math.min(100, score)) / 100)

// ---------- 1. Best match hero ----------
// Animation tells the result: your real matched skills flow into the gauge, the rank counts down
// from the number of occupations to #1, and the dial's ticks light up to your score. Ambient
// motion pauses when the hero is off screen; reduced motion turns it off (global CSS rule).
const TICKS = 60
// Start points for the skill pills: spread vertically so they never bunch up.
const STREAM_Y = [-72, 46, -24, 78, -58, 18, -84, 60]

function Gauge({ score, preview, skills, live, occupations }) {
  const [ref, seen] = useSeen(0.4)
  const gain = preview ? preview.new_score - score : 0
  const lit = Math.round((Math.max(0, Math.min(100, score)) / 100) * TICKS)
  return <div ref={ref} className={`c3-gauge ${seen ? 'is-in' : ''}`}>
    <div className="c3-gauge-dial" role="img" aria-label={`Match score ${dec1(score)} out of 100${preview ? `; preview after ${toolName(preview.technology)}: ${dec1(preview.new_score)}` : ''}`}>
      {/* Matched skills drift into the dial: the score is built from them. */}
      {live && <div className="c3-stream" aria-hidden="true">{skills.slice(0, 8).map((skill, index) => <span key={skill} className="c3-stream-pill"
        style={{ '--x': `${-150 - (index % 3) * 30}px`, '--y': `${STREAM_Y[index]}px`, animationDelay: `${index * 1.4}s` }}>{toolName(skill)}</span>)}</div>}
      <span className="c3-gauge-pulse" aria-hidden="true" />
      <span className="c3-gauge-orbit" aria-hidden="true" />
      <svg className="c3-gauge-ticks" viewBox="0 0 200 200" aria-hidden="true">
        {Array.from({ length: TICKS }, (_, i) => <line key={i} x1="100" y1="6" x2="100" y2={i % 5 ? 12 : 15} transform={`rotate(${(i / TICKS) * 360} 100 100)`}
          className={i < lit ? 'is-lit' : ''} style={{ '--d': `${300 + i * 18}ms` }} />)}
      </svg>
      <svg className="c3-gauge-ring" viewBox="0 0 150 150" aria-hidden="true">
        <defs><linearGradient id="c3-arc-gradient" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stopColor="#FDE68A" /><stop offset=".55" stopColor="#FBBF24" /><stop offset="1" stopColor="#F97316" /></linearGradient></defs>
        <circle className="c3-gauge-track" cx="75" cy="75" r={RADIUS} />
        {preview && <circle className="c3-gauge-ghost" cx="75" cy="75" r={RADIUS} strokeDasharray={CIRCUMFERENCE} strokeDashoffset={arcOffset(preview.new_score)} />}
        <circle className="c3-gauge-arc" cx="75" cy="75" r={RADIUS} strokeDasharray={CIRCUMFERENCE} strokeDashoffset={seen ? arcOffset(score) : CIRCUMFERENCE} />
      </svg>
      {/* A bright head sits at the end of the arc once it has drawn. */}
      <span className="c3-gauge-head" style={{ '--a': `${(Math.min(score, 100) / 100) * 360}deg` }} aria-hidden="true"><i /></span>
      <span className="c3-gauge-glow" aria-hidden="true" />
      <div className="c3-gauge-value" aria-hidden="true">
        <strong>{preview ? dec1(preview.new_score) : <Count value={score} active={seen} decimals={1} />}</strong>
        <Tip text={TERMS['match score']} className="c3-gauge-unit">{HERO.scoreUnit} <Icon name="alert" size={11} /></Tip>
      </div>
      {preview && <span className="c3-gauge-bubble" aria-hidden="true">{gain >= 0 ? '+' : ''}{dec1(gain)}</span>}
    </div>
    {preview
      ? <p className="c3-gauge-preview" aria-live="polite">{HERO.preview(dec1(score), dec1(preview.new_score), preview.action === 'learn', toolName(preview.technology))}</p>
      : <p className="c3-gauge-note">{HERO.scoreNote(dec1(score), occupations)}</p>}
  </div>
}

// Counts the rank down from the number of occupations to #1.
function RankCountdown({ occupations, active }) {
  const climbed = useCountUp(occupations - 1, { active })
  const rank = active ? Math.max(1, Math.round(occupations - climbed)) : occupations
  return <span className={`c3-rank-badge ${rank === 1 ? 'is-top' : ''}`} aria-hidden="true"><b>#{rank}</b> {HERO.rankOf(occupations)}</span>
}

export function Hero({ heroRef, title, score, occupations, matchedCount, skills = [], uncertainty, preview, onWhy }) {
  const best = uncertainty?.jobs?.[0]
  const tests = uncertainty?.samples
  const firsts = best && tests ? Math.round(best.top1_probability * tests) : null
  const local = useRef(null)
  const visible = useInViewport(local)
  const frame = useRef(0)
  const chips = [
    matchedCount > 0 && { key: 'skills', text: HERO.chipSkills(matchedCount), tip: HERO.chipSkillsTip(matchedCount) },
    firsts != null && { key: 'tests', text: HERO.chipTests(firsts, tests), tip: HERO.chipTestsTip(firsts, tests), tone: uncertainty.stability },
    best && { key: 'range', text: HERO.chipRange(rangeLabel(best.low, best.high)), tip: HERO.chipRangeTip(tests) },
    { key: 'shap', text: HERO.chipShap, tip: TERMS.SHAP },
  ].filter(Boolean)
  // A soft spotlight follows the pointer (transform only, one update per frame).
  function onPointerMove(event) {
    if (event.pointerType === 'touch') return
    const box = local.current?.getBoundingClientRect()
    if (!box) return
    const { clientX, clientY } = event
    cancelAnimationFrame(frame.current)
    frame.current = requestAnimationFrame(() => {
      local.current?.style.setProperty('--sx', `${clientX - box.left}px`)
      local.current?.style.setProperty('--sy', `${clientY - box.top}px`)
    })
  }
  const setRefs = node => { local.current = node; if (heroRef) heroRef.current = node }
  return <section ref={setRefs} id="c3-best" className={`c3-hero ${visible ? '' : 'is-paused'}`} aria-labelledby="c3-best-title" onPointerMove={onPointerMove}>
    <div className="c3-hero-sky" aria-hidden="true"><i /><i /><i /><b className="s1">✦</b><b className="s2">✦</b><b className="s3">✦</b><span className="c3-spotlight" /></div>
    <div className="c3-hero-copy">
      <div className="c3-hero-label"><Icon name="spark" size={13} /> {HERO.label} <RankCountdown occupations={occupations} active={visible} /></div>
      <h2 id="c3-best-title" className="c3-mask"><span><span className="c3-hero-lead">{HERO.lead} </span>{title}</span></h2>
      <p><Rich text={HERO.intro(occupations)} /></p>
      <ul className="c3-hero-meta">{chips.map((chip, index) => <li key={chip.key} style={{ '--i': index }}>
        <Tip text={chip.tip} className={`c3-hero-chip ${chip.tone ? `tone-${chip.tone}` : ''}`}>{chip.text}</Tip>
      </li>)}</ul>
      <button type="button" className="c3-why-link" onClick={onWhy}>{HERO.why} <Icon name="arrow" size={14} /></button>
    </div>
    {score != null && <Gauge score={score} preview={preview} skills={skills} live={visible} occupations={occupations} />}
  </section>
}

// ---------- 2. How the score was built + which factors helped ----------
export function WhySection({ reasons, factors, shapText, focus, onFocus, score }) {
  const linked = focus ? reasonMatches(focus, reasons) : []
  const max = Math.max(...factors.map(f => Math.abs(f.points)), 1)
  const [ref, seen] = useSeen(0.2)
  return <Section id="c3-why" className="c3-grid c3-grid-stretch">
    <div className="c3-card c3-why-card">
      <PanelHead title={BUILD.title} method={BUILD.method} shows={BUILD.shows} read={BUILD.read} />
      <ScoreBuild factors={factors} score={score} />
      <p className="c3-build-subtitle">{BUILD.shortAnswer}</p>
      <ul className="c3-reasons">{reasons.map((reason, index) => {
        const down = reason.startsWith('What lowered')
        return <li key={reason} style={{ '--i': index }} className={linked.includes(index) ? 'is-linked' : ''}>
          <span className={`c3-reason-icon ${down ? 'down' : ''}`}><Mark down={down} /></span><span>{reason}</span>
        </li>
      })}</ul>
    </div>
    <div ref={ref} className={`c3-card ${seen ? 'is-in' : ''}`}>
      <PanelHead title={FACTORS.title} method={FACTORS.method} shows={FACTORS.shows} read={FACTORS.read} />
      <div className="c3-diverge" role="list">
        {factors.map((factor, index) => {
          const up = factor.points >= 0
          const active = focus === factor.label
          const size = dec1(Math.abs(factor.points))
          return <div role="listitem" key={`${factor.effect}-${factor.label}`} style={{ '--i': index }}>
            <button type="button" className={`c3-factor ${up ? 'up' : 'down'} ${active ? 'is-active' : ''}`} aria-pressed={active}
              onClick={() => onFocus(active ? null : factor.label)}>
              <span className="c3-factor-label">{factorName(factor.label)}</span>
              <span className="c3-factor-track" aria-hidden="true">
                <i style={{ '--w': Math.max(Math.abs(factor.points) / max, 0.02) }} />
              </span>
              <span className="c3-factor-points">{up ? '+' : '−'}{size}</span>
              <span className="c3-factor-tip" aria-hidden="true">{FACTORS.tip(up, size)}</span>
              <span className="sr-only">: {FACTORS.spoken(up, size)}</span>
            </button>
          </div>
        })}
      </div>
      <div className="c3-legend"><span><i />{FACTORS.helped}</span><span><i className="negative" />{FACTORS.lowered}</span></div>
      <Accordion title={FACTORS.technical}><ul className="c3-shap-text">{shapText.map(line => <li key={line}>{line}</li>)}</ul></Accordion>
    </div>
  </Section>
}

// "How your score was built": a waterfall from the starting point, through each group of
// factors, to the match score. Built only from the explanation API's factors and score.
function ScoreBuild({ factors, score }) {
  const [ref, seen] = useSeen(0.3)
  if (!factors.length || score == null) return null
  const rows = scoreBuild(factors, score)
  const tip = row => BUILD.tips[row.key] || row.items.map(f => `${factorName(f.label)} ${signed1(f.points)}`).join(' · ')
  return <div ref={ref} className={`c3-build ${seen ? 'is-in' : ''}`}>
    <ul className="c3-build-rows">{rows.map((row, index) => <li key={row.key} className={`c3-build-row ${row.kind}`} style={{ '--i': index }}>
      <Tip text={tip(row)} className="c3-build-label">{row.label}</Tip>
      <span className="c3-build-track" aria-hidden="true">
        <i style={{ left: `${row.left * 100}%`, width: `${Math.max(row.width * 100, 1)}%` }} />
      </span>
      <b className="c3-build-value">{row.kind === 'total' ? dec1(row.value) : signed1(row.value)}<span className="sr-only"> points</span></b>
    </li>)}</ul>
    <p className="c3-build-key" aria-hidden="true"><span><i className="up" />{BUILD.key.up}</span><span><i className="down" />{BUILD.key.down}</span><span><i className="total" />{BUILD.key.total}</span></p>
  </div>
}

// ---------- 3. Skills ----------
export function SkillsSection({ matched, toLearn, gains, target, highlightMatched, onLearn }) {
  return <Section id="c3-skills" className="c3-grid">
    <div className={`c3-card ${highlightMatched ? 'is-linked' : ''}`}>
      <PanelHead title={SKILLS.haveTitle} method={SKILLS.haveMethod} shows={SKILLS.haveShows} read={SKILLS.haveRead} />
      {(matched.length > 0 || toLearn.length > 0) && <div className="c3-balance" role="img" aria-label={SKILLS.balance(matched.length, toLearn.length)}>
        <div className="c3-balance-bar">
          {matched.length > 0 && <i className="have" style={{ flexGrow: matched.length }} />}
          {toLearn.length > 0 && <i className="learn" style={{ flexGrow: toLearn.length }} />}
        </div>
        <div className="c3-balance-key"><span><i className="have" /><b>{matched.length}</b> {SKILLS.have}</span>
          <span><i className="learn" /><b>{toLearn.length}</b> {SKILLS.learn}</span></div>
      </div>}
      {matched.length ? <ul className="c3-chips">{matched.map((skill, index) => <li key={skill} className="c3-chip have" style={{ '--i': index }} title={skill}><Mark />{toolName(skill)}</li>)}</ul>
        : <p className="c3-empty">{SKILLS.none}</p>}
    </div>
    <div className="c3-card">
      <PanelHead title={SKILLS.learnTitle} method={SKILLS.learnMethod} shows={SKILLS.learnShows} read={SKILLS.learnRead} />
      {toLearn.length ? <ul className="c3-chips">{toLearn.map((skill, index) => {
        const gain = gains[skill]
        return <li key={skill} style={{ '--i': index }}>
          <button type="button" className="c3-chip learn" onClick={() => onLearn(skill)} aria-describedby={`c3-gain-${index}`}>
            <span aria-hidden="true">+</span>{toolName(skill)}
            <span role="tooltip" id={`c3-gain-${index}`} className="c3-tip-body">{gain
              ? SKILLS.gainTip(levelPhrase(gain.to_level), dec1(gain.score_gain), target)
              : SKILLS.noGain}</span>
          </button>
        </li>
      })}</ul> : <p className="c3-empty">{SKILLS.none}</p>}
      {toLearn.length > 0 && <Link to="/component04" className="c3-cta">
        <span className="c3-cta-icon"><Icon name="roadmap" size={20} /></span>
        <span><strong>{SKILLS.ctaTitle}</strong><small>{SKILLS.ctaText}</small></span>
        <Icon name="arrow" size={18} />
      </Link>}
    </div>
  </Section>
}

// ---------- 4. What if ----------
export function WhatIfSection({ cf, preview, pinned, onHover, onPin, flash }) {
  const helpful = cf.actions.filter(a => a.score_gain > 0).slice(0, 5)
  const maxGain = Math.max(...helpful.map(a => a.score_gain), 0.01)
  const [ref, seen] = useSeen(0.2)
  return <Section id="c3-whatif" className="c3-card c3-whatif-card">
    <div className="c3-card-head">
      <PanelHead title={WHAT_IF.title} method={WHAT_IF.method} shows={WHAT_IF.shows(cf.target)} read={WHAT_IF.read} />
      <span className="c3-badge">{WHAT_IF.badge}</span>
    </div>
    {helpful.length ? <ul ref={ref} className={`c3-whatif ${seen ? 'is-in' : ''}`}>
      {helpful.map((action, index) => {
        const key = `${action.action}-${action.technology}`
        const active = preview?.technology === action.technology
        const from = cf.baseline_score ?? action.new_score - action.score_gain
        return <li key={key} style={{ '--i': index }} data-technology={action.technology}>
          <button type="button" className={`c3-whatif-row ${active ? 'is-active' : ''} ${flash === action.technology ? 'is-flash' : ''}`}
            aria-pressed={pinned?.technology === action.technology}
            onMouseEnter={() => onHover(action)} onMouseLeave={() => onHover(null)} onFocus={() => onHover(action)} onBlur={() => onHover(null)}
            onClick={() => onPin(action)}>
            <span className={`c3-action ${action.action}`}>{action.action === 'learn' ? WHAT_IF.learn : WHAT_IF.improve}</span>
            <span className="c3-action-text">
              <span className="c3-action-main"><strong>{toolName(action.technology)}</strong> {WHAT_IF.result(dec1(from), dec1(action.new_score), dec1(action.score_gain))}</span>
              <small>{action.action === 'learn' ? WHAT_IF.learnHow(levelPhrase(action.to_level)) : WHAT_IF.improveHow(levelPhrase(action.from_level), levelPhrase(action.to_level))}</small>
            </span>
            <span className="c3-gain-bar" aria-hidden="true"><i style={{ '--w': action.score_gain / maxGain }} /></span>
            <span className="c3-action-gain">+<Count value={action.score_gain} active={seen} decimals={1} /><small>→ {dec1(action.new_score)}</small></span>
          </button>
        </li>
      })}
    </ul> : <p className="c3-empty">{WHAT_IF.empty(cf.target)}</p>}
    <p className="c3-note"><Rich text={cf.meaning} /></p>
  </Section>
}

// ---------- 5. Other paths ----------
export function PathsSection({ cf }) {
  const path = cf.path_to_runner_up
  const [ref, seen] = useSeen(0.25)
  return <Section id="c3-paths" className="c3-card">
    <PanelHead title={PATHS.title} method={PATHS.method} shows={PATHS.shows} read={PATHS.read} />
    <ul className="c3-alts">{cf.alternatives.map((alt, index) => {
      const share = cf.baseline_score ? Math.min(alt.score / cf.baseline_score, 1) : null
      return <li key={alt.ranking} style={{ '--i': index }}>
        <div className="c3-alt-head"><strong>{alt.job}</strong><span>{PATHS.behind(dec1(alt.gap_to_best))}</span></div>
        {share != null && <div className="c3-alt-meter" role="img" aria-label={PATHS.meter(dec1(alt.score), dec1(cf.baseline_score))}><i style={{ '--w': share }} /></div>}
        {alt.best_action ? <p>{PATHS.learn} <span className="c3-pill-skill">{toolName(alt.best_action.technology)}</span>{PATHS.gain(dec1(alt.best_action.score_gain))}
          {alt.reaches_rank_1 ? PATHS.becomesBest : PATHS.moves(alt.best_action.new_rank)}</p>
          : <p>{PATHS.none}</p>}
      </li>
    })}</ul>
    {path?.steps?.length > 0 && <div ref={ref} className={`c3-path ${seen ? 'is-in' : ''}`}>
      <strong>{path.reaches_rank_1 ? PATHS.pathBest(path.job) : PATHS.pathToward(path.job)}</strong>
      <ol>{path.steps.map((step, index) => <li key={step.technology} style={{ '--i': index }}>
        <span className="c3-path-dot" aria-hidden="true">{index + 1}</span>
        <span>{PATHS.learn} <b>{toolName(step.technology)}</b></span>
        <span className="c3-path-score">{PATHS.stepScore(dec1(step.new_score), step.new_rank)}{step.becomes_best ? ' ★' : ''}</span>
      </li>)}</ol>
      {!path.reaches_rank_1 && <p className="c3-note">{PATHS.noOvertake(cf.target)}</p>}
    </div>}
  </Section>
}

// ---------- 6. Confidence ----------
function ProbabilityRing({ value }) {
  const r = 14, c = 2 * Math.PI * r
  return <svg className="c3-prob-ring" width="34" height="34" viewBox="0 0 34 34" aria-hidden="true">
    <circle cx="17" cy="17" r={r} className="track" /><circle cx="17" cy="17" r={r} className="value" strokeDasharray={c} style={{ '--off': c * (1 - value) }} transform="rotate(-90 17 17)" />
  </svg>
}

export function ConfidenceSection({ unc, stability }) {
  const [ref, seen] = useSeen(0.2)
  const shares = confidenceShares(unc.confidence_counts)
  const firsts = job => Math.round(job.top1_probability * unc.samples)
  const T = CONFIDENCE.tiles
  const tiles = [
    { key: 'label', icon: 'pulse', label: T.label.label, value: CONFIDENCE.stability[stability.label] || stability.label, text: true, tone: stability.label, tip: T.label.tip },
    { key: 'top', icon: 'check', label: T.top.label, value: pct(stability.top_factor_agreement), suffix: '%', sub: T.top.sub, tip: T.top.tip },
    { key: 'top3', icon: 'grid', label: T.top3.label, value: pct(stability.mean_top3_overlap), suffix: '%', sub: T.top3.sub, tip: T.top3.tip },
    { key: 'shift', icon: 'arrow', label: T.shift.label, value: stability.mean_abs_point_change, decimals: 1, suffix: T.shift.suffix, sub: T.shift.sub, tip: T.shift.tip },
  ]
  const counts = unc.confidence_counts
  return <Section id="c3-confidence" className="c3-card c3-full">
    <PanelHead title={CONFIDENCE.title} method={CONFIDENCE.method} shows={CONFIDENCE.shows(unc.samples, unc.jobs[0].job, firsts(unc.jobs[0]))} read={CONFIDENCE.read} />
    <div ref={ref} className={`c3-ranges ${seen ? 'is-in' : ''}`}>
      {unc.jobs.map((job, index) => {
        const narrow = isNarrow(job.low, job.high)
        return <div className="c3-range" key={job.ranking} style={{ '--i': index }}>
          <span className="c3-range-label" title={job.job}>{job.job}</span>
          <div className="c3-range-track">
            {narrow ? <i className="c3-range-dot" style={{ left: `${job.score}%` }}><em>{CONFIDENCE.dot}</em></i>
              : <><span className="c3-range-band" style={{ left: `${job.low}%`, width: `${job.high - job.low}%` }} /><i className="c3-range-point" style={{ left: `${job.score}%` }} /></>}
          </div>
          <span className="c3-range-value">{rangeLabel(job.low, job.high)}</span>
          <span className="c3-range-prob" title={CONFIDENCE.firstTip}><ProbabilityRing value={job.top1_probability} />{CONFIDENCE.firstIn(firsts(job), unc.samples)}</span>
        </div>
      })}
    </div>
    <div className="c3-legend">
      <span><i className="band" />{CONFIDENCE.legend.band}</span><span><i className="point" />{CONFIDENCE.legend.point}</span><span><i className="dot" />{CONFIDENCE.legend.dot(NARROW_BAND)}</span>
    </div>
    {shares.length > 0 && <div className="c3-evidence">
      <span>{CONFIDENCE.evidence}</span>
      <div className="c3-evidence-bar" role="img" aria-label={CONFIDENCE.evidenceAria(counts.high, counts.medium, counts.low)}>
        {shares.filter(s => s.count).map(s => <i key={s.level} className={s.level} style={{ flexGrow: s.share }} />)}
      </div>
      <small className="c3-evidence-key">{['high', 'medium', 'low'].map(level => <span key={level}><i className={level} />{counts[level] || 0} {CONFIDENCE.levels[level]}</span>)}</small>
    </div>}
    <h4 className="c3-subhead">{CONFIDENCE.reasonsTitle}</h4>
    <p className="c3-hint"><Rich text={CONFIDENCE.reasonsShows} /></p>
    <div className="c3-stats">{tiles.map(tile => <Tip key={tile.key} as="div" text={tile.tip} className="c3-stat">
      <span className="c3-stat-icon"><Icon name={tile.icon} size={16} /></span>
      <small>{tile.label}</small>
      <strong className={tile.text ? `c3-stability-text ${tile.tone}` : undefined}>{tile.text ? tile.value
        : tile.decimals && tile.value > 0 && tile.value < 0.05 ? `${dec1(tile.value)}${tile.suffix}`
        : <Count value={tile.value} active={seen} decimals={tile.decimals || 0} suffix={tile.suffix} />}</strong>
      {tile.sub && <small className="c3-stat-sub">{tile.sub}</small>}
    </Tip>)}</div>
    <p className="c3-note"><Rich text={stability.meaning} /></p>
  </Section>
}

// ---------- 7. Top 5 ----------
export function TopJobsSection({ jobs, renderExtra, footer }) {
  const [zoom, setZoom] = useState(false)
  const [ref, seen] = useSeen(0.2)
  const top = jobs[0].score
  const axis = zoomAxis(jobs.map(j => j.score))
  return <Section id="c3-top5" className="c3-card c3-full">
    <div className="c3-card-head">
      <PanelHead title={TOP5.title} method={TOP5.method} shows={TOP5.shows} read={TOP5.read} />
      <label className="c3-switch"><input type="checkbox" checked={zoom} onChange={event => setZoom(event.target.checked)} /><span aria-hidden="true" />{TOP5.zoom}</label>
    </div>
    {zoom && <p className="c3-zoom-note" role="status">{TOP5.zoomNote(dec1(axis.lo), dec1(axis.hi))}</p>}
    <ol ref={ref} className={`c3-jobs ${seen ? 'is-in' : ''}`}>
      {jobs.map((job, index) => {
        const gap = gapToTop(job.score, top)
        const width = zoom ? axis.position(job.score) : job.score
        return <li key={job.ranking} className={`c3-job ${job.ranking === 1 ? 'best' : ''}`} style={{ '--i': index }}>
          <span className="c3-rank">{job.ranking === 1 ? <span aria-hidden="true">★</span> : job.ranking}<span className="sr-only">{TOP5.rank(job.ranking)}</span></span>
          <span className="c3-job-title">{job.job}
            <span className="c3-job-tag">{job.ranking === 1 ? TOP5.best : gap.tied ? <b className="c3-tie">{gap.label}</b> : gap.label}</span></span>
          <div className="c3-bar" aria-hidden="true"><i style={{ '--w': Math.max(width, 1) / 100 }} /></div>
          <span className="c3-job-score">{dec1(job.score)}{renderExtra?.(job)}</span>
        </li>
      })}
    </ol>
    {footer}
  </Section>
}

// ---------- 8. Method ----------
export function MethodSection({ data }) {
  const [ref, seen] = useSeen(0.25)
  const tiles = [
    { icon: 'pulse', label: METHOD.tiles.model, value: 'XGBoost + SHAP' },
    { icon: 'document', label: METHOD.tiles.data, value: `O*NET ${data.onet_version}` },
    { icon: 'career', label: METHOD.tiles.jobs, count: data.eligible_occupations },
    { icon: 'grid', label: METHOD.tiles.features, count: 21 },
  ]
  const steps = METHOD.steps.map(([label, tip]) => ({ label: typeof label === 'function' ? label(21, data.eligible_occupations) : label, tip }))
  return <Section id="c3-method" className="c3-card c3-full">
    <PanelHead title={METHOD.title} lead={METHOD.first} method={METHOD.method} shows={METHOD.shows} read={METHOD.read} />
    <p className="c3-card-sub"><Rich text={`${data.score_meaning}.`} /></p>
    <div ref={ref} className="c3-stats">{tiles.map(tile => <div key={tile.label} className="c3-stat">
      <span className="c3-stat-icon"><Icon name={tile.icon} size={16} /></span><small>{tile.label}</small>
      <strong>{tile.count != null ? <Count value={tile.count} active={seen} /> : <Rich text={tile.value} />}</strong>
    </div>)}</div>
    <ol className={`c3-flow ${seen ? 'is-in' : ''}`}>{steps.map((step, index) => <li key={step.label} style={{ '--i': index }}>
      <Tip text={step.tip} className="c3-flow-node">{step.label}</Tip>
      {index < steps.length - 1 && <span className="c3-flow-line" aria-hidden="true"><i /></span>}
    </li>)}</ol>
  </Section>
}

export { isTechnicalFactor }
