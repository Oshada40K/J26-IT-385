import test from 'node:test'
import assert from 'node:assert/strict'
import { confidenceShares, contrastSummary, money, rupees, salaryAxis, goalSummary, linePath, contrastWidths, searchOccupations, gainsByTechnology, gapToTop, isNarrow, isTechnicalFactor, rangeLabel, reasonMatches, zoomAxis } from './c3Model.js'

const REASONS = [
  'The main reason for this match: how many of your technical skills this job actually uses.',
  'Your soft skills also fit what this job needs, especially Speaking, Writing and Critical Thinking.',
  "What lowered your score: you cover only some of this job's tool categories and less evidence of Reading Comprehension than this job expects.",
]

test('a range that rounds to one number reads as stable', () => {
  assert.equal(rangeLabel(42.32, 42.35), 'Stable at ~42')
  assert.equal(rangeLabel(40.2, 44.9), '40–45')
  assert.equal(isNarrow(42.32, 42.35), true)
  assert.equal(isNarrow(40, 44), false)
})

test('factors link to the reasons that mention them', () => {
  assert.deepEqual(reasonMatches('Technical skills used in this job', REASONS), [0])
  assert.deepEqual(reasonMatches('Speaking', REASONS), [1])
  assert.deepEqual(reasonMatches('Tool category coverage', REASONS), [2])
  assert.deepEqual(reasonMatches('Reading Comprehension', REASONS), [2])
  assert.deepEqual(reasonMatches('Monitoring', REASONS), [])
  assert.equal(isTechnicalFactor('Technical skills used in this job'), true)
  assert.equal(isTechnicalFactor('Speaking'), false)
})

test('gap to the top score uses the reported precision', () => {
  assert.deepEqual(gapToTop(42.33, 42.33), { gap: 0, tied: true, label: 'Tied for #1' })
  assert.equal(gapToTop(42.29, 42.33).label, '−0.04 pts')
})

test('zoomed axis spans the scores with padding', () => {
  const axis = zoomAxis([42.0, 42.33])
  assert.ok(axis.lo < 42 && axis.hi > 42.33)
  assert.ok(axis.position(42.33) > axis.position(42.0))
})

test('confidence shares and what-if gains', () => {
  assert.deepEqual(confidenceShares({ high: 2, medium: 1, low: 1 }).map(s => s.share), [0.5, 0.25, 0.25])
  assert.deepEqual(confidenceShares({}), [])
  const gains = gainsByTechnology([{ action: 'learn', technology: 'Jenkins CI', score_gain: 1.16 }, { action: 'improve', technology: 'Python', score_gain: 0.4 }, { action: 'learn', technology: 'C#', score_gain: 0 }])
  assert.deepEqual(Object.keys(gains), ['Jenkins CI'])
})

test('why-not summary and widths come from the contrast numbers', () => {
  const c = { best_job: 'Software Developers', target_job: 'Data Scientists', target_rank: 7, score_gap: 3.1,
    factors: [{ label: 'Tool category coverage', difference: 2.5, favours: 'best' }, { label: 'Mathematics', difference: -0.8, favours: 'target' }] }
  const lines = contrastSummary(c)
  assert.match(lines[0], /3\.10 pts higher than Data Scientists \(rank #7\)/)
  assert.match(lines[1], /Tool category coverage gives Software Developers 2\.50 pts more/)
  assert.match(lines[2], /Data Scientists is ahead on Mathematics \(\+0\.80 pts\)/)
  assert.deepEqual(contrastWidths(c.factors), [1, 0.32])
})

test('occupation search ranks prefix matches first and skips excluded codes', () => {
  const list = [{ code: '1', title: 'Web Developers' }, { code: '2', title: 'Data Scientists' }, { code: '3', title: 'Database Architects' }, { code: '4', title: 'Big Data Engineers' }]
  assert.deepEqual(searchOccupations(list, 'data').map(o => o.code), ['2', '3', '4'])
  assert.deepEqual(searchOccupations(list, 'data', ['3']).map(o => o.code), ['2', '4'])
  assert.deepEqual(searchOccupations(list, 'd'), [])
})

test('goal summary and line path', () => {
  const base = { target_job: 'Civil Engineers', is_best: false, start: { rank: 335 }, final: { rank: 7 } }
  assert.match(goalSummary({ ...base, reaches_rank_1: false, steps: [{ gap_to_top: 0.7, leader: 'Software Developers' }] }), /from #335 to #7; it would still be 0\.70 pts behind Software Developers/)
  assert.match(goalSummary({ ...base, reaches_rank_1: true, final: { rank: 1 }, steps: [{}, {}] }), /2 skill changes would make Civil Engineers your #1 match/)
  assert.equal(goalSummary({ ...base, is_best: true, steps: [] }), 'Civil Engineers is already your best match.')
  assert.equal(linePath([0, 10], 100, 50, 0, 10), 'M0.0,50.0 L100.0,0.0')
})

test('money format and shared salary axis', () => {
  assert.equal(money(180000), '$180K')
  assert.equal(money(218700), '$218.7K')
  assert.equal(money(null), '—')
  const axis = salaryAxis([{ median: 180000, p25: 160000, p75: 210000 }, null, { median: 134525, p25: 64500, p75: 218012 }])
  assert.ok(axis.position(64500) > 0 && axis.position(218012) < 100)
  assert.equal(salaryAxis([null, { median: null }]), null)
})

test('rupee conversion uses the given rate and never guesses one', () => {
  assert.equal(rupees(180000, 332.5), 'Rs 59.9M')
  assert.equal(rupees(15000, 332.5), 'Rs 4.99M')
  assert.equal(rupees(2000, 332.5), 'Rs 665K')
  assert.equal(rupees(180000, null), '\u2014')
})
