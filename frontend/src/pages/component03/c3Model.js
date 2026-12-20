// Pure presentation helpers for Component 03 (no browser APIs, so they run under node --test).
// They only reformat values the career APIs return; nothing here changes a score.
// The words come from src/content/component03Text.js.
import { AHEAD, BUILD, FACTOR_NAMES, GOAL, LABELS, LEVELS, MARKET, TOOL_NAMES, TOOL_VENDORS, TOOL_VENDORS_CAREFUL, TOP5 } from '../../content/component03Text.js'

// ---------- Number format: one decimal everywhere (32.3, never 32.27) ----------
// A tiny non-zero value reads "<0.1" rather than a misleading "0.0".
export function dec1(value) {
  if (value == null || !Number.isFinite(value)) return '—'
  const size = Math.abs(value)
  const text = size > 0 && size < 0.05 ? '<0.1' : size.toFixed(1)
  return value < 0 && text !== '0.0' ? `−${text}` : text
}
export const signed1 = value => `${value > 0 ? '+' : ''}${dec1(value)}`

// ---------- Short tool names (display only; the data keeps the full O*NET name) ----------
const ACRONYM = /^[A-Z][A-Z0-9+#./-]*[A-Z0-9+#]$/
const PRODUCT_WORD = /^[A-Z0-9][A-Z0-9/.+#-]+$|[a-z][A-Z]/        // "DB2", "PL/SQL" or "PeopleSoft"
const SMALL_WORDS = new Set(['and', 'for', 'of', 'on', 'the', 'to', 'in', '&'])
const CAPITALISED = /^[A-Z0-9]/
const isSubsequence = (needle, hay) => { let i = 0; for (const ch of hay) if (ch === needle[i]) i++; return i === needle.length }
// The acronym starts with the word's first letter ("eXtensible" counts for X).
const startsAcronym = (word, letter) => word[0] === letter || (letter === 'x' && word.startsWith('ex'))

// True when the words before an acronym spell it out ("Cascading style sheets CSS"), so the
// acronym alone says the same. "Microsoft Power BI" is not spelled out, so it stays as it is.
function spelledOut(words, acronym) {
  const letters = acronym.toLowerCase().replace(/[^a-z0-9]/g, '')
  if (letters.length < 3) return false
  const parts = words.filter(w => !SMALL_WORDS.has(w.toLowerCase())).map(w => w.toLowerCase())
  for (let m = 1; m <= parts.length; m++) {
    const group = parts.slice(-m)
    const ok = startsAcronym(group[0], letters[0]) && (m === 1
      ? isSubsequence(letters, group[0])
      : isSubsequence(group.slice(1).map(w => w[0]).join(''), letters.slice(1)) && isSubsequence(letters, group.join('')))
    if (ok) return true
  }
  return false
}

export function toolName(name) {
  if (typeof name !== 'string') return name
  if (TOOL_NAMES[name]) return TOOL_NAMES[name]
  let words = name.trim().split(/\s+/)
  // "Microsoft Azure software" -> "Microsoft Azure" (not "Spreadsheet software", a kind of tool).
  if (words.length > 2 && /^software$/i.test(words.at(-1)) && words.slice(0, -1).every(w => CAPITALISED.test(w))) words = words.slice(0, -1)
  const short = words.join(' ')
  if (TOOL_NAMES[short]) return TOOL_NAMES[short]
  // 3+ words ending in an acronym that they spell out -> the acronym.
  if (words.length >= 3 && ACRONYM.test(words.at(-1)) && spelledOut(words.slice(0, -1), words.at(-1))) return words.at(-1)
  // Company name in front of a one-word product -> the product.
  for (const vendor of [...TOOL_VENDORS, ...TOOL_VENDORS_CAREFUL]) {
    if (!short.startsWith(`${vendor} `)) continue
    const rest = short.slice(vendor.length + 1)
    if (!rest.includes(' ') && (TOOL_VENDORS.includes(vendor) || PRODUCT_WORD.test(rest))) return rest
  }
  return short
}

// Long tool names inside a sentence (from the API) replaced by their short names.
export function shortenTools(text, names = []) {
  if (typeof text !== 'string') return text
  return [...new Set(names)].sort((a, b) => b.length - a.length).reduce((out, name) => {
    const short = toolName(name)
    return short === name ? out : out.split(name).join(short)
  }, text)
}

// Friendlier factor names (display only: the raw label still links factors to reasons).
export const factorName = label => FACTOR_NAMES[label] || label

// The same friendlier factor names inside a sentence from the API (display only).
export const plainFactors = text => typeof text !== 'string' ? text
  : Object.entries(FACTOR_NAMES).reduce((out, [raw, plain]) => out.split(raw).join(plain), text)

// Skill level in words: 3 -> "a good level".
export const levelPhrase = level => LEVELS[Math.min(5, Math.max(1, Math.round(level)))] || `level ${level}`

// ---------- Technical words with an ⓘ tooltip ----------
const escapeRegExp = text => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')

// Splits text into plain parts and the first mention of each term, so the page can add a tooltip.
export function linkTerms(text, terms) {
  if (typeof text !== 'string' || !text) return [{ text: text ?? '' }]
  const names = [...terms].sort((a, b) => b.length - a.length)
  const pattern = new RegExp(`(^|[^\\w*])(${names.map(escapeRegExp).join('|')})(?![\\w*])`, 'gi')
  const parts = [], seen = new Set()
  let last = 0
  for (const match of text.matchAll(pattern)) {
    const term = names.find(name => name.toLowerCase() === match[2].toLowerCase())
    if (seen.has(term)) continue
    seen.add(term)
    const start = match.index + match[1].length
    if (start > last) parts.push({ text: text.slice(last, start) })
    parts.push({ text: match[2], term })
    last = start + match[2].length
  }
  if (last < text.length) parts.push({ text: text.slice(last) })
  return parts
}

// ---------- CV words that are not skills ----------
// Headings and page furniture read from the CV ("NON-RELATED REFERENCES", "Page 2") are not shown
// in the list of skills that could not be used.
const NOT_SKILLS = /^(achievements?|certifications?|contact|curriculum vitae|cv|declaration|education|experience|hobbies|interests|languages?|objective|page|profile|projects?|referees?|references?|resume|skills?|summary)$/i
export function usableUnknownSkills(list = []) {
  const seen = new Set()
  return list.filter(item => {
    const text = String(item ?? '').trim()
    const key = text.toLowerCase()
    if (!text || seen.has(key)) return false
    seen.add(key)
    const words = text.split(/\s+/)
    if (!/[a-z]/i.test(text) || /\bpage\s*\d+/i.test(text) || NOT_SKILLS.test(text)) return false
    if (words.length > 1 && text === text.toUpperCase() && words.every(w => w.replace(/[^A-Z]/g, '').length >= 4)) return false
    return text.length <= 40 && words.length <= 5
  })
}

// A score range in whole numbers. "42–42" reads as broken, so equal ends read "about 42".
export function rangeLabel(low, high) {
  const a = Math.round(low), b = Math.round(high)
  return a === b ? LABELS.about(a) : `${a}–${b}`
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

// Gap to the #1 score. Ties use the precision the API reports (2 decimals); the label uses one.
export function gapToTop(score, topScore) {
  const gap = Math.round((topScore - score) * 100) / 100
  return { gap, tied: gap === 0, label: gap === 0 ? TOP5.tied : TOP5.behind(dec1(gap)) }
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

// ---------- "Why is #1 ahead?" ----------
const fmt = value => dec1(Math.abs(value))

// Plain-language summary of a contrast response, built only from its numbers.
export function contrastSummary(c) {
  const lead = c.factors.filter(f => f.favours === 'best')
  const back = c.factors.filter(f => f.favours === 'target')
  const lines = []
  lines.push(c.score_gap === 0
    ? AHEAD.same(c.best_job, c.target_job)
    : AHEAD.ahead(c.best_job, fmt(c.score_gap), c.target_job, c.target_rank))
  if (lead[0]) lines.push(AHEAD.biggest(factorName(lead[0].label), c.best_job, fmt(lead[0].difference)))
  if (back[0]) lines.push(AHEAD.behind(c.target_job, factorName(back[0].label), fmt(back[0].difference)))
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
  if (g.is_best) return GOAL.already(g.target_job)
  const n = g.steps.length
  if (!n) return GOAL.noMove(g.target_job)
  return g.reaches_rank_1
    ? GOAL.makesTop(n, g.target_job, g.start.rank)
    : GOAL.moves(n, g.target_job, g.start.rank, g.final.rank, dec1(g.steps[n - 1].gap_to_top), g.steps[n - 1].leader)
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

export const DEMAND_TEXT = MARKET.demand

// ---------- Charts ----------
// Groups for the "How your score was built" waterfall (works for the tools model and for
// experience mode, where the factors are job titles and knowledge areas).
const BUILD_GROUPS = [
  ['tech', BUILD.rows.tech, label => /technical skills used|tool category coverage|in-demand tool coverage|technolog/i.test(label)],
  ['title', BUILD.rows.title, label => /^job title in your cv/i.test(label)],
  ['knowledge', BUILD.rows.knowledge, label => /^knowledge:/i.test(label)],
  ['soft', BUILD.rows.soft, () => true],
]

// Waterfall rows: start -> each positive group -> what lowered it -> the match score.
// Only the explanation API's factors and score are used; "Starting point" is whatever the
// listed factors do not cover (the model's average start plus factors too small to list).
export function scoreBuild(factors = [], score = 0) {
  const groups = BUILD_GROUPS.map(([key, label]) => ({ key, label, value: 0, items: [] }))
  const lowered = { key: 'lowered', label: BUILD.rows.lowered, value: 0, items: [] }
  for (const factor of factors) {
    if (factor.points < 0) { lowered.value += factor.points; lowered.items.push(factor); continue }
    const group = groups[BUILD_GROUPS.findIndex(([, , test]) => test(factor.label))]
    group.value += factor.points
    group.items.push(factor)
  }
  const listed = factors.reduce((sum, factor) => sum + factor.points, 0)
  const rest = score - listed
  const rows = []
  if (Math.abs(rest) >= 0.05) rows.push({ key: 'start', label: BUILD.rows.start, value: rest, items: [] })
  rows.push(...groups.filter(group => group.value > 0), ...(lowered.value < 0 ? [lowered] : []))
  let running = 0
  const steps = rows.map(row => {
    const start = running
    running += row.value
    return { ...row, start, end: running, kind: row.value < 0 ? 'down' : row.key === 'start' ? 'base' : 'up' }
  })
  steps.push({ key: 'total', label: BUILD.rows.total, value: score, start: 0, end: score, items: [], kind: 'total' })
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
