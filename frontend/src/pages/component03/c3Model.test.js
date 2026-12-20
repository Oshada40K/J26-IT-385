import test from 'node:test'
import assert from 'node:assert/strict'
import { confidenceShares, contrastSummary, scoreBuild, fitDemandChart, goalSeries, money, rupees, salaryAxis, goalSummary, linePath, contrastWidths, searchOccupations, gainsByTechnology, gapToTop, isNarrow, isTechnicalFactor, rangeLabel, reasonMatches, zoomAxis,
  dec1, signed1, toolName, shortenTools, factorName, plainFactors, levelPhrase, linkTerms, usableUnknownSkills } from './c3Model.js'

const REASONS = [
  'The main reason for this match: how many of your technical skills this job actually uses.',
  'Your soft skills also fit what this job needs, especially Speaking, Writing and Critical Thinking.',
  "What lowered your score: you cover only some of this job's tool categories and less evidence of Reading Comprehension than this job expects.",
]

test('a range that rounds to one number reads as stable', () => {
  assert.equal(rangeLabel(42.32, 42.35), 'about 42')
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

test('gap to the top score: ties at the reported precision, label with one decimal', () => {
  assert.deepEqual(gapToTop(42.33, 42.33), { gap: 0, tied: true, label: 'Tied for #1' })
  assert.equal(gapToTop(39.81, 42.33).label, '2.5 points behind #1')
  assert.equal(gapToTop(42.29, 42.33).label, '<0.1 points behind #1')
})

test('numbers use one decimal everywhere', () => {
  assert.equal(dec1(32.27), '32.3')
  assert.equal(dec1(0), '0.0')
  assert.equal(dec1(0.04), '<0.1')
  assert.equal(dec1(-1.26), '−1.3')
  assert.equal(dec1(null), '—')
  assert.equal(signed1(2.56), '+2.6')
  assert.equal(signed1(-0.3), '−0.3')
  assert.equal(signed1(0.02), '+<0.1')
})

test('long O*NET tool names get short display names', () => {
  const pairs = {
    'Hypertext markup language HTML': 'HTML', 'Cascading style sheets CSS': 'CSS', 'Structured query language SQL': 'SQL',
    'Amazon Web Services AWS software': 'AWS', 'Oracle Java': 'Java', 'Atlassian JIRA': 'Jira', 'Google Angular': 'Angular',
    'IBM Terraform': 'Terraform', 'Apache Kafka': 'Kafka', 'Extensible markup language XML': 'XML', 'JavaScript Object Notation JSON': 'JSON',
    'Apache Subversion SVN': 'SVN', 'The MathWorks MATLAB': 'MATLAB', 'Oracle PeopleSoft': 'PeopleSoft', 'IBM DB2': 'DB2',
    'Microsoft Azure software': 'Microsoft Azure',
  }
  for (const [name, short] of Object.entries(pairs)) assert.equal(toolName(name), short, name)
  // Not spelled out, too general, or already short: unchanged.
  for (const name of ['Microsoft Power BI', 'Microsoft Dynamics AX', 'Sun Microsystems Java Persistence API', 'Google Docs', 'Oracle Database',
    'Spreadsheet software', 'Apache HTTP Server', 'Git', 'C++']) assert.equal(toolName(name), name, name)
  assert.equal(shortenTools('Your skills in Oracle Java and Structured query language SQL are used.', ['Oracle Java', 'Structured query language SQL', 'Git']),
    'Your skills in Java and SQL are used.')
  assert.equal(factorName('Tool category coverage'), 'Covering all types of tools this job needs')
  assert.equal(factorName('Speaking'), 'Speaking')
  assert.equal(plainFactors('Tool category coverage lowered your score by 1.7 points. Speaking raised it.'),
    'Covering all types of tools this job needs lowered your score by 1.7 points. Speaking raised it.')
  assert.equal(levelPhrase(3), 'a good level')
  assert.equal(levelPhrase(4.6), 'an expert level')
})

test('technical words are found once per text block', () => {
  const parts = linkTerms('Two methods (SHAP and LIME) explain the match score. SHAP is exact.', ['SHAP', 'LIME', 'match score', 'O*NET'])
  assert.deepEqual(parts.filter(p => p.term).map(p => p.term), ['SHAP', 'LIME', 'match score'])
  assert.equal(parts.map(p => p.text).join(''), 'Two methods (SHAP and LIME) explain the match score. SHAP is exact.')
  assert.deepEqual(linkTerms('Job data from O*NET.', ['O*NET']).map(p => p.text), ['Job data from ', 'O*NET', '.'])
  assert.deepEqual(linkTerms('SHAPE and limes', ['SHAP', 'LIME']).filter(p => p.term), [])
})

test('CV headings and page numbers are not listed as unused skills', () => {
  assert.deepEqual(usableUnknownSkills(['NON-RELATED REFERENCES', 'Page 2', 'Figma', 'figma', 'MS SQL', '2019', 'References', 'AWS EC2']),
    ['Figma', 'MS SQL', 'AWS EC2'])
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
  assert.match(lines[0], /3\.1 points higher than Data Scientists \(#7\)/)
  assert.match(lines[1], /Covering all types of tools this job needs gives Software Developers 2\.5 more points/)
  assert.match(lines[2], /Data Scientists is ahead on Mathematics \(\+0\.8 points\)/)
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
  assert.match(goalSummary({ ...base, reaches_rank_1: false, steps: [{ gap_to_top: 0.7, leader: 'Software Developers' }] }), /from #335 to #7; it would still be 0\.7 points behind Software Developers/)
  assert.match(goalSummary({ ...base, reaches_rank_1: true, final: { rank: 1 }, steps: [{}, {}] }), /2 skill changes would make Civil Engineers your #1/)
  assert.equal(goalSummary({ ...base, is_best: true, steps: [] }), 'Civil Engineers is already your #1.')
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

test('score build-up waterfall adds up to the match score', () => {
  const factors = [{ label: 'Technical skills used in this job', points: 43.6 }, { label: 'Speaking', points: 0.9 },
    { label: 'Writing', points: 0.8 }, { label: 'Tool category coverage', points: -1.6 }, { label: 'Reading Comprehension', points: -0.9 }]
  const rows = scoreBuild(factors, 42.3)
  assert.deepEqual(rows.map(r => r.key), ['start', 'tech', 'soft', 'lowered', 'total'])
  const last = rows[rows.length - 2]
  assert.ok(Math.abs(last.end - 42.3) < 1e-9)                       // the steps end at the score
  assert.ok(Math.abs(rows.find(r => r.key === 'soft').value - 1.7) < 1e-9)
  assert.ok(rows.every(r => r.left >= 0 && r.left + r.width <= 1 + 1e-9))
  const doctor = scoreBuild([{ label: 'Job title in your CV: “obstetrician”', points: 60 }, { label: 'Knowledge: Medicine and Dentistry', points: 28.3 }], 88.3)
  assert.deepEqual(doctor.map(r => r.key), ['title', 'knowledge', 'total'])
})

test('fit vs demand points and goal series', () => {
  const jobs = [{ ranking: 1, job: 'A', fit_score: 42.3, demand: { remote: { active_listings: 400, demand_level: 'high' } } },
    { ranking: 2, job: 'B', fit_score: 41.7, demand: { remote: { active_listings: 0, demand_level: 'none' } } },
    { ranking: 3, job: 'C', fit_score: 41.0, demand: { remote: null } }]
  const chart = fitDemandChart(jobs, 'remote')
  assert.equal(chart.points.length, 2)
  assert.equal(chart.points[0].y, 1)
  assert.equal(chart.points[1].y, 0)
  assert.ok(chart.points[0].x > chart.points[1].x)
  assert.equal(fitDemandChart(jobs, 'global'), null)
  const series = goalSeries({ start: { score: 30, gap_to_top: 12, rank: 40 }, steps: [{ new_score: 38, gap_to_top: 4, new_rank: 6 }, { new_score: 43, gap_to_top: 0, new_rank: 1 }] })
  assert.deepEqual(series.map(p => [p.score, p.leader, p.rank]), [[30, 42, 40], [38, 42, 6], [43, 43, 1]])
})
