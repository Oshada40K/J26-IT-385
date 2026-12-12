// Owner: Dewmi - Component 04: pure helpers for the results tabs (no React, no fetching), so each one can be unit
// tested with node --test. Nothing here calculates a new number: they choose, order or quote values the API returned.

export const lowerFirst = text => text.slice(0, 1).toLowerCase() + text.slice(1)

// "Helped by / Held back by" for the readiness score: the same rule as the backend summary
// (analysis._readiness): terms sorted by points, academic year excluded, top 2 with points > 0.5 and the bottom 2
// with points < -0.5. Returns the term labels as the API sent them.
export function readinessDrivers(readiness) {
  const terms = (readiness?.groups || []).flatMap(g => g.terms).filter(t => t.feature !== 'academic_year')
  const ranked = [...terms].sort((a, b) => a.points - b.points)           // stable, like Python's sorted
  return {
    helped: [...ranked].reverse().filter(t => t.points > 0.5).slice(0, 2).map(t => t.label),
    held: ranked.filter(t => t.points < -0.5).slice(0, 2).map(t => t.label),
  }
}

// Shared status chip: one tone per meaning, used on every tab.
//   critical | moderate | claimed | met | prereq | soon
export function statusTone(status, severity) {
  if (status === 'gap') return severity === 'critical' ? 'critical' : 'moderate'
  if (status === 'unverified') return 'claimed'
  if (status === 'review') return 'moderate'
  if (status === 'met') return 'met'
  if (status === 'prerequisite') return 'prereq'
  return 'moderate'
}
// Skill Gap Overview "Evidence source". "· from Express.js" names the CV skills that were counted as this catalogue
// skill (matched_from, backend cv_skill_map); it is shown only when the CV itself is the source, never for a proof.
export function evidenceSourceText(skill) {
  const source = skill.evidence_source
  if (source === 'none') return 'Not found in CV'
  if (source !== 'CV' && !source.startsWith('derived')) return source
  const text = `${source}${skill.evidence_strength ? ` (${skill.evidence_strength})` : ''}`
  return source === 'CV' && skill.matched_from?.length ? `${text} · from ${skill.matched_from.join(', ')}` : text
}

export const lessonTone = status => status === 'self_study' ? 'soon' : status === 'completed' ? 'met'
  : ['active', 'revision'].includes(status) ? 'active' : 'neutral'

// Priority Engine: a 2-4 word reason from the factor that added the most points (the API's own factor list).
const FACTOR_REASON = {
  proficiency_gap: 'Large skill gap', labour_market_demand: 'High market demand', prerequisite_dependency: 'Needed by other skills',
  career_relevance: 'Key for this career', low_confidence: 'Low self-confidence',
}
export function priorityReason(priority) {
  const top = [...(priority.factors || [])].sort((a, b) => b.points - a.points)[0]
  return top ? FACTOR_REASON[top.key] || top.label : ''
}

// Roadmap Updates: a chip for the key change, ONLY when its value is written in the event message itself.
// Returns null when nothing matches: a value is never guessed. The patterns follow the backend messages
// (learning._roadmap_update and the tutor's quiz decisions).
const STAGE = '(Beginner|Intermediate|Advanced)'
const CHIP_RULES = [
  [/readiness score changed from (\d+(?:\.\d+)?) to (\d+(?:\.\d+)?)/i, m => `Readiness ${m[1]} → ${m[2]}`],
  [new RegExp(`now starts .+? at ${STAGE} instead of ${STAGE}`), m => `${m[2]} → ${m[1]}`],
  [/demonstrated .+? up to level (\d)\/5/, m => `Level ${m[1]}/5`],
  [/\b(\d+)\/(\d+) correct\b/, m => `${m[1]}/${m[2]} correct`],
]
export function eventChip(message) {
  for (const [pattern, format] of CHIP_RULES) {
    const match = pattern.exec(message || '')
    if (match) return format(match)
  }
  return null
}

// "Skill: first sentence. More…" -> { skill, first, rest } (rest is '' when the message is one sentence).
export function splitEventMessage(message, skillNames = []) {
  let text = String(message || '')
  let skill = ''
  const named = skillNames.find(name => text.startsWith(`${name}: `))
  if (named) { skill = named; text = text.slice(named.length + 2) }
  const cut = text.search(/[.!?]\s/)
  if (cut < 0) return { skill, first: text, rest: '' }
  return { skill, first: text.slice(0, cut + 1), rest: text.slice(cut + 2) }
}

// One timeline entry: the skill, the key-change chip (or null), and one line of detail that does not just repeat the
// chip (then the next sentence is used). `more` is true when the message has text beyond that line.
export function eventLine(message, skillNames = []) {
  const { skill, first, rest } = splitEventMessage(message, skillNames)
  const chip = eventChip(message)
  if (chip && rest && first.replace(/[.:]\s*$/, '') === chip) {
    const next = splitEventMessage(rest)
    return { skill, chip, detail: next.first, more: Boolean(next.rest) }
  }
  return { skill, chip, detail: first, more: Boolean(rest) }
}

// Confidence chart labels: every label tries a few positions around its point and takes the first one that stays
// inside the plot and does not overlap another label or point. A point whose label fits nowhere gets a number,
// and the chart lists those names underneath. Widths are estimated (charWidth per character at 10 px).
const OFFSETS = [[10, -8, 'start'], [-10, -8, 'end'], [10, 14, 'start'], [-10, 14, 'end'], [0, -12, 'middle'],
  [0, 20, 'middle'], [12, 4, 'start'], [-12, 4, 'end']]
const overlaps = (a, b) => a.x1 < b.x2 && b.x1 < a.x2 && a.y1 < b.y2 && b.y1 < a.y2

export function labelBox(x, y, anchor, width, height = 12) {
  const x1 = anchor === 'start' ? x : anchor === 'end' ? x - width : x - width / 2
  return { x1, x2: x1 + width, y1: y - height + 3, y2: y + 3 }
}

export function placeLabels(points, bounds, charWidth = 6.3) {
  const circles = points.map(p => ({ x1: p.cx - p.r, x2: p.cx + p.r, y1: p.cy - p.r, y2: p.cy + p.r }))
  const placed = []
  const order = points.map((p, i) => i).sort((a, b) => points[a].cy - points[b].cy || points[a].cx - points[b].cx)
  const out = new Array(points.length)
  let number = 0
  for (const i of order) {
    const p = points[i]
    const width = p.text.length * charWidth
    let spot = null
    for (const [dx, dy, anchor] of OFFSETS) {
      const box = labelBox(p.cx + dx, p.cy + dy, anchor, width)
      const inside = box.x1 >= bounds.x1 && box.x2 <= bounds.x2 && box.y1 >= bounds.y1 && box.y2 <= bounds.y2
      if (inside && !placed.some(b => overlaps(b, box)) && !circles.some(c => overlaps(c, box))) {
        spot = { x: p.cx + dx, y: p.cy + dy, anchor, box }
        break
      }
    }
    if (spot) { placed.push(spot.box); out[i] = spot }
    else out[i] = { number: ++number }
  }
  return out
}
