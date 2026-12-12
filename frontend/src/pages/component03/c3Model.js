// Pure presentation helpers for Component 03 (no browser APIs, so they run under node --test).
// They only reformat values the career APIs return; nothing here changes a score.

// "42–42" reads as broken: when both ends round to the same whole number, say it is stable.
export function rangeLabel(low, high) {
  const a = Math.round(low), b = Math.round(high)
  return a === b ? `Stable at ~${a}` : `${a}–${b}`
}

// A band narrower than this many points (on the 0–100 scale) is drawn as a solid dot.
export const NARROW_BAND = 0.6
export const isNarrow = (low, high) => high - low < NARROW_BAND

const WORD = /[a-z]{4,}/g
const stem = word => word.slice(0, 6)

// Links a SHAP factor to the reasons that talk about it: the reason contains the whole label,
// or shares at least two of its significant words (first six letters, so "categories" ~ "category").
export function reasonMatches(label, reasons) {
  const lower = label.toLowerCase()
  const words = [...new Set((lower.match(WORD) || []).filter(w => !['this', 'that', 'with', 'used', 'your'].includes(w)).map(stem))]
  return reasons.map((reason, index) => {
    const text = reason.toLowerCase()
    if (text.includes(lower)) return index
    const found = words.filter(word => (text.match(WORD) || []).some(w => stem(w) === word)).length
    return found >= Math.min(2, words.length) && words.length > 1 ? index : -1
  }).filter(index => index >= 0)
}

// The technical-skills factor is the one the matched skills feed.
export const isTechnicalFactor = label => /technical skills|technolog/i.test(label)

// Gap to the #1 score, at the precision the API reports (2 decimals).
export function gapToTop(score, topScore) {
  const gap = Math.round((topScore - score) * 100) / 100
  return { gap, tied: gap === 0, label: gap === 0 ? 'Tied for #1' : `−${gap.toFixed(2)} pts` }
}

// "Zoom to differences": maps scores onto a min–max axis with a little padding either side.
export function zoomAxis(scores) {
  const min = Math.min(...scores), max = Math.max(...scores)
  const pad = Math.max((max - min) * 0.25, 0.05)
  const lo = Math.max(0, min - pad), hi = Math.min(100, max + pad)
  return { lo, hi, position: score => ((score - lo) / (hi - lo)) * 100 }
}

export const pct = value => Math.round(value * 100)

// Evidence confidence counts as shares for the segmented bar.
export function confidenceShares(counts) {
  const total = (counts.high || 0) + (counts.medium || 0) + (counts.low || 0)
  if (!total) return []
  return ['high', 'medium', 'low'].map(level => ({ level, count: counts[level] || 0, share: (counts[level] || 0) / total }))
}

// What-if gains by technology, so "Skills to learn" chips can show the real model delta.
export function gainsByTechnology(actions = []) {
  const map = {}
  for (const action of actions) if (action.action === 'learn' && action.score_gain > 0) map[action.technology] = action
  return map
}

// ---------- "Why not X?" ----------
const fmt = value => Math.abs(value).toFixed(2)

// Plain-language summary of a contrast response, built only from its numbers.
export function contrastSummary(c) {
  const lead = c.factors.filter(f => f.favours === 'best')
  const back = c.factors.filter(f => f.favours === 'target')
  const lines = []
  lines.push(c.score_gap === 0
    ? `${c.best_job} and ${c.target_job} have the same displayed score; ${c.best_job} is ahead on the model's unrounded score.`
    : `${c.best_job} scores ${fmt(c.score_gap)} pts higher than ${c.target_job} (rank #${c.target_rank}).`)
  if (lead[0]) lines.push(`The biggest reason: ${lead[0].label} gives ${c.best_job} ${fmt(lead[0].difference)} pts more.`)
  if (back[0]) lines.push(`${c.target_job} is ahead on ${back[0].label} (+${fmt(back[0].difference)} pts), but not by enough.`)
  return lines
}

// Bar width (0–1) of each factor relative to the largest difference.
export function contrastWidths(factors) {
  const max = Math.max(...factors.map(f => Math.abs(f.difference)), 0.01)
  return factors.map(f => Math.abs(f.difference) / max)
}

// Occupation search: titles that start with the query first, then ones that contain it.
export function searchOccupations(list, query, exclude = [], limit = 8) {
  const q = query.trim().toLowerCase()
  if (q.length < 2) return []
  const skip = new Set(exclude)
  const hits = list.filter(o => !skip.has(o.code) && o.title.toLowerCase().includes(q))
  return hits.sort((a, b) => Number(!a.title.toLowerCase().startsWith(q)) - Number(!b.title.toLowerCase().startsWith(q)) || a.title.localeCompare(b.title)).slice(0, limit)
}

// ---------- Dream-career goal ----------
export function goalSummary(g) {
  if (g.is_best) return `${g.target_job} is already your best match.`
  const n = g.steps.length
  if (!n) return `No single skill change moves ${g.target_job} closer to #1 right now.`
  const plural = n === 1 ? 'change' : 'changes'
  return g.reaches_rank_1
    ? `${n} skill ${plural} would make ${g.target_job} your #1 match (from #${g.start.rank}).`
    : `${n} skill ${plural} would move ${g.target_job} from #${g.start.rank} to #${g.final.rank}; it would still be ${g.steps[n - 1].gap_to_top.toFixed(2)} pts behind ${g.steps[n - 1].leader}.`
}

// SVG path for a line chart of `values` in a w x h box on a shared [lo, hi] scale.
export function linePath(values, w, h, lo, hi) {
  const span = hi - lo || 1
  return values.map((v, i) => `${i ? 'L' : 'M'}${((i / Math.max(values.length - 1, 1)) * w).toFixed(1)},${(h - ((v - lo) / span) * h).toFixed(1)}`).join(' ')
}

// ---------- Fit vs market demand ----------
export function money(value) {
  if (value == null) return '—'
  if (value >= 1000) {
    const k = Math.round(value / 100) / 10
    return `$${Number.isInteger(k) ? k : k.toFixed(1)}K`
  }
  return `$${Math.round(value)}`
}

// One salary axis for every row (p25..p75 bars and median ticks share the same scale).
export function salaryAxis(salaries) {
  const known = salaries.filter(s => s && s.median != null)
  if (!known.length) return null
  const lo = Math.min(...known.map(s => s.p25)), hi = Math.max(...known.map(s => s.p75))
  const pad = Math.max((hi - lo) * 0.08, 1000)
  const min = Math.max(0, lo - pad), max = hi + pad
  return { min, max, position: value => ((value - min) / (max - min)) * 100 }
}

// USD amount in Sri Lankan rupees at the given rate: "Rs 59.8M", "Rs 4.99M", "Rs 850K".
export function rupees(usd, rate) {
  if (usd == null || !rate) return '\u2014'
  const value = usd * rate
  if (value >= 1e6) return `Rs ${(value / 1e6).toFixed(value >= 1e8 ? 0 : value >= 1e7 ? 1 : 2)}M`
  if (value >= 1e3) return `Rs ${Math.round(value / 1e3)}K`
  return `Rs ${Math.round(value)}`
}

export const DEMAND_TEXT = { high: 'High demand', medium: 'Medium demand', low: 'Low demand', none: 'No listings seen' }

// ---------- Charts ----------
// Groups for the "How your score was built" waterfall (works for the tools model and for
// experience mode, where the factors are job titles and knowledge areas).
const BUILD_GROUPS = [
  ['tech', 'Your technical skills', label => /technical skills used|tool category coverage|in-demand tool coverage|technolog/i.test(label)],
  ['title', 'Job titles in your CV', label => /^job title in your cv/i.test(label)],
  ['knowledge', 'Your knowledge', label => /^knowledge:/i.test(label)],
  ['soft', 'Your soft skills', () => true],
]

// Waterfall rows: start -> each positive group -> what lowered it -> the match score.
// Only the explanation API's factors and score are used; "Starting point" is whatever the
// listed factors do not cover (the model's average start plus factors too small to list).
export function scoreBuild(factors = [], score = 0) {
  const groups = BUILD_GROUPS.map(([key, label]) => ({ key, label, value: 0, items: [] }))
  const lowered = { key: 'lowered', label: 'What lowered it', value: 0, items: [] }
  for (const factor of factors) {
    if (factor.points < 0) { lowered.value += factor.points; lowered.items.push(factor); continue }
    const group = groups[BUILD_GROUPS.findIndex(([, , test]) => test(factor.label))]
    group.value += factor.points
    group.items.push(factor)
  }
  const listed = factors.reduce((sum, factor) => sum + factor.points, 0)
  const rest = score - listed
  const rows = []
  if (Math.abs(rest) >= 0.05) rows.push({ key: 'start', label: 'Starting point and small factors', value: rest, items: [] })
  rows.push(...groups.filter(group => group.value > 0), ...(lowered.value < 0 ? [lowered] : []))
  let running = 0
  const steps = rows.map(row => {
    const start = running
    running += row.value
    return { ...row, start, end: running, kind: row.value < 0 ? 'down' : row.key === 'start' ? 'base' : 'up' }
  })
  steps.push({ key: 'total', label: 'Your match score', value: score, start: 0, end: score, items: [], kind: 'total' })
  const lo = Math.min(0, ...steps.map(s => Math.min(s.start, s.end)))
  const hi = Math.max(...steps.map(s => Math.max(s.start, s.end)), 1)
  return steps.map(s => ({ ...s, left: (Math.min(s.start, s.end) - lo) / (hi - lo), width: Math.abs(s.end - s.start) / (hi - lo) }))
}

// "Fit vs demand" bubble chart: fit on a zoomed x-axis, open listings on a square-root y-axis.
export function fitDemandChart(jobs = [], market) {
  const rows = jobs.filter(job => job.demand?.[market])
  if (!rows.length) return null
  const axis = zoomAxis(rows.map(job => job.fit_score))
  const maxListings = Math.max(...rows.map(job => job.demand[market].active_listings), 1)
  return {
    axis, maxListings,
    points: rows.map(job => {
      const demand = job.demand[market]
      return { ranking: job.ranking, job: job.job, fit: job.fit_score, listings: demand.active_listings, level: demand.demand_level,
        x: axis.position(job.fit_score) / 100, y: Math.sqrt(demand.active_listings) / Math.sqrt(maxListings) }
    }),
  }
}

// Dream-career chart: the goal career's score and the #1 career's score before and after each step.
export function goalSeries(g) {
  const points = [{ step: 0, score: g.start.score, leader: g.start.score + g.start.gap_to_top, rank: g.start.rank }]
  g.steps.forEach((step, index) => points.push({ step: index + 1, score: step.new_score, leader: step.new_score + step.gap_to_top, rank: step.new_rank }))
  return points
}
