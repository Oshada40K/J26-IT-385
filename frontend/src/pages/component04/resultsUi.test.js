// Run with: node --test src/pages/component04/resultsUi.test.js
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'
import { test } from 'node:test'
import { eventChip, eventLine, evidenceSourceText, labelBox, lessonTone, lowerFirst, placeLabels, priorityReason, readinessDrivers, splitEventMessage,
  statusTone } from './resultsUi.js'

const fixture = JSON.parse(readFileSync(new URL('./resultsUi.fixture.json', import.meta.url), 'utf8'))

// The backend summary's two sentences, rebuilt from the helper's output with the backend's own wording.
function summaryParts({ helped, held }) {
  return [helped.length ? ` It is mainly supported by ${helped.map(lowerFirst).join(' and ')}.` : '',
    held.length ? ` It is reduced by ${held.map(lowerFirst).join(' and ')}.` : '']
}

test('readinessDrivers matches the backend summary (helped and held back)', () => {
  const drivers = readinessDrivers(fixture.strong)
  assert.deepEqual(drivers, {
    helped: ['Importance-weighted proficiency in required skills', 'Relevant projects'],
    held: ['Skills with a large importance-weighted gap'],
  })
  const [helped, held] = summaryParts(drivers)
  assert.ok(fixture.strong.summary.includes(helped), fixture.strong.summary)
  assert.ok(fixture.strong.summary.includes(held), fixture.strong.summary)
})

test('readinessDrivers matches the backend summary when nothing helps', () => {
  const drivers = readinessDrivers(fixture.weak)
  assert.deepEqual(drivers.helped, [])
  assert.ok(!fixture.weak.summary.includes('mainly supported'))
  assert.ok(fixture.weak.summary.includes(summaryParts(drivers)[1]), fixture.weak.summary)
})

test('readinessDrivers: thresholds, top 2 and academic year excluded', () => {
  const t = (feature, points) => ({ feature, label: feature, points })
  const readiness = { groups: [{ terms: [t('a', 3), t('b', 0.5), t('c', 2), t('d', 1), t('e', -0.5), t('f', -4), t('g', -1), t('h', -2)] },
    { terms: [t('academic_year', 9), t('i', 0.51)] }] }
  assert.deepEqual(readinessDrivers(readiness), { helped: ['a', 'c'], held: ['f', 'h'] })
  assert.deepEqual(readinessDrivers({ groups: [{ terms: [t('academic_year', -9)] }] }), { helped: [], held: [] })
  assert.deepEqual(readinessDrivers(undefined), { helped: [], held: [] })
})

test('eventChip shows a value only when the message contains it', () => {
  assert.equal(eventChip('Python: 2/3 correct. You have now demonstrated Python up to level 2/5 in C4 lessons. ' +
    'Your readiness score changed from 35 to 39.'), 'Readiness 35 → 39')               // the key change wins
  assert.equal(eventChip('The roadmap now starts SQL at Intermediate instead of Beginner, so you continue.'), 'Beginner → Intermediate')
  assert.equal(eventChip('You have now demonstrated Git up to level 3/5 in C4 lessons.'), 'Level 3/5')
  assert.equal(eventChip("Networking Fundamentals: 0/3 correct. Let's go through 'How networks work' again."), '0/3 correct')
})

test('eventChip returns null when no value is in the message (never guessed)', () => {
  for (const message of ['Your roadmap stays the same: no new evidence of a higher level yet.',
    'Python has left your roadmap because your evidence now meets this career\'s level.',
    'AI lessons were created for Docker.', 'Your readiness score changed.', '', undefined]) {
    assert.equal(eventChip(message), null, String(message))
  }
})

test('splitEventMessage separates the skill, the first sentence and the rest', () => {
  assert.deepEqual(splitEventMessage("Networking Fundamentals: 0/3 correct. Let's go through 'How networks work: layers' again.",
    ['Networking Fundamentals']), { skill: 'Networking Fundamentals', first: '0/3 correct.', rest: "Let's go through 'How networks work: layers' again." })
  assert.deepEqual(splitEventMessage('One sentence only.', []), { skill: '', first: 'One sentence only.', rest: '' })
})

test('eventLine: the detail line never just repeats the chip', () => {
  const reteach = "Networking Fundamentals: 0/3 correct. Let's go through 'How networks work' again. Starting with the ideas you missed."
  assert.deepEqual(eventLine(reteach, ['Networking Fundamentals']), { skill: 'Networking Fundamentals', chip: '0/3 correct',
    detail: "Let's go through 'How networks work' again.", more: true })
  assert.deepEqual(eventLine('Python: 3/3 correct: you have shown you understand loops. Moving on.', ['Python']),
    { skill: 'Python', chip: '3/3 correct', detail: '3/3 correct: you have shown you understand loops.', more: true })
  assert.deepEqual(eventLine('Your roadmap stays the same: no new evidence of a higher level yet.'),
    { skill: '', chip: null, detail: 'Your roadmap stays the same: no new evidence of a higher level yet.', more: false })
})

test('statusTone and lessonTone: one tone per meaning', () => {
  assert.equal(statusTone('gap', 'critical'), 'critical')
  assert.equal(statusTone('gap', 'moderate'), 'moderate')
  assert.equal(statusTone('unverified', 'critical'), 'claimed')
  assert.equal(statusTone('review'), 'moderate')
  assert.equal(statusTone('met'), 'met')
  assert.equal(statusTone('prerequisite'), 'prereq')
  assert.equal(lessonTone('self_study'), 'soon')
  assert.equal(lessonTone('completed'), 'met')
  assert.equal(lessonTone('active'), 'active')
})

test('priorityReason names the factor that added the most points', () => {
  const p = { factors: [{ key: 'proficiency_gap', label: 'Proficiency gap', points: 0.1 },
    { key: 'career_relevance', label: 'Career relevance (O*NET)', points: 0.3 }] }
  assert.equal(priorityReason(p), 'Key for this career')
  assert.equal(priorityReason({ factors: [{ key: 'new_factor', label: 'New factor', points: 1 }] }), 'New factor')
  assert.equal(priorityReason({ factors: [] }), '')
})

test('placeLabels keeps labels apart, inside the plot, and numbers the ones that cannot fit', () => {
  const bounds = { x1: 40, x2: 420, y1: 0, y2: 260 }
  // Two nearby points with long names (the "HTML and CSS" / "JavaScript" case).
  const points = [{ cx: 200, cy: 100, r: 6, text: 'HTML and CSS' }, { cx: 215, cy: 108, r: 6, text: 'JavaScript +1' },
    { cx: 410, cy: 10, r: 6, text: 'Edge of the chart' }]
  const spots = placeLabels(points, bounds)
  const boxes = spots.filter(s => s.box).map(s => s.box)
  assert.equal(boxes.length, 3)
  for (let i = 0; i < boxes.length; i++) {
    assert.ok(boxes[i].x1 >= bounds.x1 && boxes[i].x2 <= bounds.x2 && boxes[i].y1 >= bounds.y1 && boxes[i].y2 <= bounds.y2)
    for (let j = i + 1; j < boxes.length; j++) {
      const [a, b] = [boxes[i], boxes[j]]
      assert.ok(!(a.x1 < b.x2 && b.x1 < a.x2 && a.y1 < b.y2 && b.y1 < a.y2), `labels ${i} and ${j} overlap`)
    }
  }
  // A crowded plot: whatever cannot be placed is numbered 1, 2, … instead of overlapping.
  const crowded = Array.from({ length: 12 }, (_, i) => ({ cx: 60 + i, cy: 130, r: 6, text: 'A rather long skill name' }))
  const out = placeLabels(crowded, { x1: 40, x2: 260, y1: 90, y2: 170 })
  const numbers = out.filter(s => s.number).map(s => s.number)
  assert.ok(numbers.length > 0)
  assert.deepEqual(numbers, numbers.map((_, i) => i + 1))
  assert.deepEqual(labelBox(100, 50, 'end', 40), { x1: 60, x2: 100, y1: 41, y2: 53 })
})

test('evidenceSourceText names the mapped CV skill only when the CV is the source', () => {
  const cv = { evidence_source: 'CV', evidence_strength: 'medium' }
  assert.equal(evidenceSourceText({ ...cv, matched_from: [] }), 'CV (medium)')
  assert.equal(evidenceSourceText(cv), 'CV (medium)')                          // older results have no matched_from
  assert.equal(evidenceSourceText({ ...cv, matched_from: ['Express.js'] }), 'CV (medium) · from Express.js')
  assert.equal(evidenceSourceText({ evidence_source: 'none', matched_from: [] }), 'Not found in CV')
  assert.equal(evidenceSourceText({ evidence_source: 'derived from your programming languages', evidence_strength: 'low' }),
    'derived from your programming languages (low)')
  assert.equal(evidenceSourceText({ evidence_source: 'GitHub (provisional)', matched_from: ['Express.js'] }), 'GitHub (provisional)')
})
