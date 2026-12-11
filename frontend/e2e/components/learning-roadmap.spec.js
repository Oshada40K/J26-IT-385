// Component 04: career readiness assessment, skill gap analysis and learning roadmap.
// The target career is decided by the system from Component 03's recommendation for the uploaded CV and shown
// read-only (career, C03 rank, match score and C03's top 5); the student cannot choose another career.
import { expect, test } from '@playwright/test'
import { ANALYSIS_TIMEOUT, uploadCv } from '../helpers.js'

const careerCard = page => page.getByRole('region', { name: 'Your target career' })
const topJobs = scope => scope.getByRole('list', { name: /Component 03's top 5 careers/ })
const skillGroups = page => page.locator('#c4-skills').getByRole('group')
const escape = text => text.replace(/[.*+?^${}()|[\]\\/]/g, '\\$&')
const TARGET_LINE = /^Your target career \(recommended by Component 03\): (.+) — rank (\d), match score (\d+\.\d)$/

// Opens the form for the uploaded CV and returns the career Component 03 decided, as shown on the card.
async function openForm(page) {
  await page.goto('/component04')
  await expect(page.getByRole('heading', { name: 'Career Readiness Assessment' })).toBeVisible()
  const line = careerCard(page).getByText(/^Your target career \(recommended by Component 03\):/)
  await expect(line).toBeVisible({ timeout: ANALYSIS_TIMEOUT })
  const [, name, rank, score] = (await line.innerText()).match(TARGET_LINE)
  await expect(page.getByRole('heading', { name: 'Skill Confidence Assessment' })).toBeVisible({ timeout: ANALYSIS_TIMEOUT })
  return { name, rank: Number(rank), score }
}

async function fillForm(page, methods = ['Online courses', 'Hands-on projects']) {
  const skills = await skillGroups(page).all()
  expect(skills.length).toBeGreaterThan(0)
  for (const [index, skill] of skills.entries()) {
    // Mix real ratings with "Not studied" so both paths are submitted.
    await skill.getByRole('radio', index % 3 === 2 ? { name: 'Not studied' } : { name: /Moderately confident/ }).check()
  }
  for (const method of methods) await page.getByRole('checkbox', { name: method }).check()
  await page.getByRole('radio', { name: '4–6 hours' }).check()
  await page.getByLabel(/relevant projects/).fill('2')
  await page.getByLabel(/professional certifications/).fill('0')
  await page.getByLabel(/relevant internships/).fill('1')
  await expect(page.getByText('100% complete')).toBeVisible()
}

// C03's five ranked careers, read-only, with exactly the target career highlighted.
async function expectTopFive(list, career) {
  const items = list.getByRole('listitem')
  await expect(items).toHaveCount(5)
  for (const [index, item] of (await items.all()).entries()) {
    await expect(item.locator('.rank-badge')).toHaveText(String(index + 1))
    await expect(item).toContainText(/Match score \d+\.\d/)
  }
  const selected = list.locator('[aria-current="true"]')
  await expect(selected).toHaveCount(1)
  await expect(selected.locator('strong')).toHaveText(career.name)
  await expect(selected.locator('.rank-badge')).toHaveText(String(career.rank))
  await expect(selected).toContainText(`Match score ${career.score}`)
  await expect(selected).toContainText('Your roadmap')
  await expect(list.getByRole('radio')).toHaveCount(0)
}

// The analysis either renders for the career or shows an error card; fail fast with its text.
async function expectAnalysis(page, careerName) {
  const career = page.getByRole('heading', { name: careerName, exact: true })
  await expect(career.or(page.getByRole('alert')).first()).toBeVisible({ timeout: ANALYSIS_TIMEOUT })
  expect(await page.getByRole('alert').allInnerTexts(), 'roadmap analysis errors').toEqual([])
  await expect(career).toBeVisible()
}

async function submitAndExpectRoadmap(page, careerName) {
  await page.getByRole('button', { name: 'Submit Assessment' }).click()
  await expect(page.getByRole('heading', { name: 'Your learning roadmap' })).toBeVisible({ timeout: ANALYSIS_TIMEOUT })
  await expectAnalysis(page, careerName)
  await expect(page.getByRole('img', { name: /^Readiness score \d+ out of 100$/ })).toBeVisible()
  await expect(page.getByRole('heading', { name: 'Career readiness score' })).toBeVisible()
  // The results are arranged in tabs with these exact names, in this order.
  await expect(page.getByRole('tab')).toHaveText(TAB_NAMES)
  for (const tab of await page.getByRole('tab').all()) {
    expect(Math.round((await tab.boundingBox()).height), 'tab touch target (whole px)').toBeGreaterThanOrEqual(44)
  }
  // Open each main section as a student would.
  for (const [tab, heading] of [['Skill Gap Overview', 'Skill gap analysis'], ['Priority Engine', 'Skill priorities'],
    ['Adaptive Roadmap', 'Adaptive learning roadmap'], ['Roadmap Dashboard', 'Career readiness score']]) {
    await page.getByRole('tab', { name: tab, exact: true }).click()
    await expect(page.getByRole('heading', { name: heading })).toBeVisible()
  }
  // Long explanations are on demand: the method section starts closed.
  expect(await page.locator('details.c4r-method').evaluate(el => el.open)).toBe(false)
  await expect(page.getByRole('alert')).toHaveCount(0)
}

const TAB_NAMES = ['Roadmap Dashboard', 'Skill Gap Overview', 'Confidence Analysis', 'Learning Style', 'Priority Engine',
  'Adaptive Roadmap', 'Resources', 'Roadmap Updates']

// Stages and skills of the Adaptive Roadmap are collapsible: open them all, as a student clicking through would.
const openRoadmapDetails = page =>
  page.locator('details.c4r-stage, details.c4r-step').evaluateAll(items => items.forEach(item => { item.open = true }))

test.describe('Component 04 - Learning roadmap', () => {
  // Every test except the first uploads a CV, and each upload runs Component 03's model, which serves one request
  // at a time. Run this file's tests one after another (each still independent) so uploads do not queue past the
  // analysis timeout.
  test.describe.configure({ mode: 'default' })

  test('without a CV there is no career to choose, only a link to Component 01', async ({ page }) => {
    await page.goto('/component04')
    await expect(page.getByRole('heading', { name: 'We could not set your target career' })).toBeVisible({ timeout: ANALYSIS_TIMEOUT })
    await expect(page.getByText(/Upload your CV in Component 01 first/)).toBeVisible()
    await expect(page.getByRole('link', { name: /Go to Component 01/ })).toBeVisible()
    await expect(page.getByRole('combobox')).toHaveCount(0)
    await expect(page.getByRole('heading', { name: 'Skill Confidence Assessment' })).toHaveCount(0)
  })

  test('shows the Component 03 career read-only and loads its skills', async ({ page }) => {
    await uploadCv(page)
    const career = await openForm(page)
    const card = careerCard(page)
    // No way to choose: no dropdown and no radio buttons for careers.
    await expect(page.getByRole('combobox')).toHaveCount(0)
    await expect(card.getByRole('radio')).toHaveCount(0)
    await expectTopFive(topJobs(card), career)
    // C03's #1 is used when C4 covers it; otherwise the card explains the fallback to the highest supported job.
    const fallback = card.getByText(/^Component 03's #1 is .+, which is outside the IT roadmap, so your roadmap uses #\d .+\.$/)
    if (career.rank === 1) await expect(fallback).toHaveCount(0)
    else {
      await expect(fallback).toContainText(`so your roadmap uses #${career.rank} ${career.name}.`)
      const above = topJobs(card).getByRole('listitem').filter({ hasNot: page.locator('[aria-current="true"]') })
      for (let rank = 1; rank < career.rank; rank++) {
        await expect(above.nth(rank - 1)).toContainText('Not covered by the IT roadmap')
      }
    }
    await expect(card.getByText(/skills found in your CV\./)).toBeVisible()
    await expect(page.getByText(new RegExp(`\\d+ key skills for ${escape(career.name)}`))).toBeVisible()
    await expect(page.locator('#c4-skills').getByText('In your CV').first()).toBeVisible()
    await expect(page.getByText('0% complete')).toBeVisible()
  })

  test('highlights every unanswered field on an empty submission', async ({ page }) => {
    await uploadCv(page)
    await openForm(page)
    await page.getByRole('button', { name: 'Submit Assessment' }).click()
    await expect(page.getByText(/Please complete \d+ required fields before submitting\./)).toBeVisible()
    await expect(page.getByText('Select at least one learning method.')).toBeVisible()
    await expect(page.getByText('Select how many hours per week you can dedicate to learning.')).toBeVisible()
    await expect(page.getByText('Enter a number. Use 0 if you have none.')).toHaveCount(3)
    await expect(page.getByRole('heading', { name: 'Your learning roadmap' })).toHaveCount(0)
  })

  test('asks for a description when "Other" learning method is chosen', async ({ page }) => {
    await uploadCv(page)
    await openForm(page)
    await fillForm(page)
    await page.getByRole('checkbox', { name: 'Other' }).check()
    await page.getByRole('button', { name: 'Submit Assessment' }).click()
    await expect(page.getByText('Describe your other learning method.')).toBeVisible()
    await page.getByLabel('Please describe your other learning method').fill('Mentoring')
    await expect(page.getByText('Describe your other learning method.')).toHaveCount(0)
  })

  test('rejects experience counts above 1000', async ({ page }) => {
    await uploadCv(page)
    await openForm(page)
    await fillForm(page)
    await page.getByLabel(/relevant projects/).fill('1001')
    await page.getByRole('button', { name: 'Submit Assessment' }).click()
    await expect(page.getByText('Enter a number of 1000 or less.')).toBeVisible()
  })

  test('builds a roadmap for the Component 03 career and shows it on return', async ({ page }) => {
    await uploadCv(page)
    const career = await openForm(page)
    await fillForm(page)
    await submitAndExpectRoadmap(page, career.name)

    // The results header shows where the career came from (the same rank and score as the form); there is no way to
    // choose another one. Component 03's top 5 is behind one toggle, closed at first.
    const header = page.locator('.c4r-overview')
    await expect(header.getByText(`Recommended by Component 03 · rank ${career.rank} · match ${career.score}`, { exact: true })).toBeVisible()
    await expect(topJobs(header)).toHaveCount(0)                                   // closed: not shown
    await header.getByText("See Component 03's top 5 and unused CV skills", { exact: true }).click()
    await expectTopFive(topJobs(header), career)
    await expect(header.getByText(/^Assessment submitted .+ · CV assessed .+$/)).toBeVisible()
    // The sample CV's "REST APIs" is mapped to REST API Design (cv_skill_map), so no CV skill is left "not covered"
    // and nothing is "related, not counted".
    await expect(header.getByText(/^CV skills not covered/)).toHaveCount(0)
    await expect(header.getByText(/^Related, not counted:/)).toHaveCount(0)
    await expect(page.getByRole('button', { name: 'Choose another career' })).toHaveCount(0)
    await expect(page.getByText(/Component 03 now recommends/)).toHaveCount(0)    // same CV: the career has not changed

    // Learning Style: one true sentence; the old preference-first rules are gone; the chosen methods are chips.
    await page.getByRole('tab', { name: 'Learning Style', exact: true }).click()
    await expect(page.getByText('The system decides how each lesson is taught. Your choices are one input.', { exact: true })).toBeVisible()
    await expect(page.getByText(/Practical first|ranked by your learning methods first/)).toHaveCount(0)
    for (const method of ['Online courses', 'Hands-on projects']) {
      await expect(page.locator('.c4r-methods').getByText(method, { exact: true })).toBeVisible()
    }

    // Skill Gap Overview: one row per skill with a status chip; the other chips are in the row's Details, closed at first.
    await page.getByRole('tab', { name: 'Skill Gap Overview', exact: true }).click()
    const rows = page.locator('article.c4r-skill')
    expect(await rows.count()).toBeGreaterThan(0)
    await expect(rows.locator('.c4r-skill-row .c4r-status')).toHaveCount(await rows.count())
    expect(await rows.locator('details.c4r-row-more').evaluateAll(items => items.every(item => !item.open))).toBe(true)
    // A mapped CV skill is named in the row's Details ("from REST APIs") when the career needs REST API Design.
    const restApi = rows.filter({ has: page.getByRole('heading', { name: 'REST API Design', exact: true }) })
    if (await restApi.count()) {
      await restApi.locator('summary.c4r-skill-row').click()
      await expect(restApi.getByText(/^CV( \(\w+\))? · from REST APIs$/)).toBeVisible()
      await restApi.locator('summary.c4r-skill-row').click()
    } else console.log(`Mapping e2e: ${career.name} does not require REST API Design; the "from" note is covered by the unit tests`)

    // Confidence Analysis: the chart labels never overlap; "No large mismatch" starts closed.
    await page.getByRole('tab', { name: 'Confidence Analysis', exact: true }).click()
    expect(await page.locator('.c4r-confidence-chart .point').count()).toBeGreaterThan(0)
    const boxes = await page.locator('.c4r-confidence-chart .c4r-point-label').evaluateAll(labels =>
      labels.map(label => { const b = label.getBBox(); return [b.x, b.y, b.x + b.width, b.y + b.height] }))
    for (const [i, a] of boxes.entries()) {
      for (const b of boxes.slice(i + 1)) expect(a[0] < b[2] && b[0] < a[2] && a[1] < b[3] && b[1] < a[3], 'chart labels overlap').toBe(false)
    }
    const aligned = page.locator('details.c4r-confidence-group.is-aligned')
    if (await aligned.count()) expect(await aligned.evaluate(el => el.open)).toBe(false)

    // Resources: one line per resource with a 44 px "Open" link.
    await page.getByRole('tab', { name: 'Resources', exact: true }).click()
    const open = page.locator('.c4r-res-row a.c4r-open').first()
    if (await open.count()) expect(Math.round((await open.boundingBox()).height), 'Open link touch target (whole px)').toBeGreaterThanOrEqual(44)

    await page.reload()
    await expect(page.getByRole('heading', { name: 'Your learning roadmap' })).toBeVisible({ timeout: ANALYSIS_TIMEOUT })
    await expectAnalysis(page, career.name)

    // Updating starts from the previous answers, for the same Component 03 career.
    await page.getByRole('button', { name: 'Update my assessment' }).click()
    await expect(page.getByText('100% complete')).toBeVisible({ timeout: ANALYSIS_TIMEOUT })
    await expect(careerCard(page).getByText(`${career.name} — rank ${career.rank}, match score ${career.score}`)).toBeVisible()
    await expect(page.getByRole('combobox')).toHaveCount(0)
    await expect(page.getByRole('button', { name: 'Back to my results' })).toBeVisible()
  })

  // System-decided delivery: the page shows the formats in the order the server chose (the preference is one input),
  // explains why, and marks where to start; answers stay on the server until an attempt; a wrong check shows only
  // "Not quite" until "Show answer".
  test('lessons follow the delivery the system chose, and exercises are checked on the server', async ({ page }) => {
    await uploadCv(page)
    const career = await openForm(page)
    await fillForm(page, ['Interactive coding exercises'])
    await submitAndExpectRoadmap(page, career.name)
    await page.getByRole('tab', { name: 'Adaptive Roadmap', exact: true }).click()
    await expect(page.getByText('Loading your lessons…')).toHaveCount(0, { timeout: ANALYSIS_TIMEOUT })
    await openRoadmapDetails(page)
    const openLesson = page.getByRole('button', { name: 'Open lesson' })
    if (await openLesson.count() === 0) {
      const reason = `No curated lesson is open in the roadmap Component 03 decided for this CV (${career.name}); ` +
        'the exercise UI could not be reached, so this test was skipped (not passed).'
      console.log(`SKIPPED: ${reason}`)
      test.skip(true, reason)
    }
    const activity = page.waitForResponse(r => r.url().includes('/activity?') && r.request().method() === 'GET')
    await openLesson.first().click()
    const lesson = await (await activity).json()

    // The lesson JSON never carries the exercise answers, explanations or fixed lines.
    const exercisesSection = lesson.sections.find(s => s.kind === 'exercises')
    expect(exercisesSection, 'curated lessons have an exercises section').toBeTruthy()
    for (const exercise of exercisesSection.exercises) {
      expect(Object.keys(exercise).filter(k => ['answer', 'answers', 'explanation', 'fix'].includes(k))).toEqual([])
    }

    // Why this lesson is delivered this way: the server's reasons, starting with the version and where it starts.
    const why = page.locator('.c4l-arranged')
    await expect(why.getByText('Why this lesson is delivered this way')).toBeVisible()
    await expect(why.getByText(lesson.delivery.lead_text, { exact: true })).toBeVisible()
    await expect(why.getByText(lesson.delivery.reasons[0], { exact: true })).toBeVisible()   // the topic reason comes first
    expect(lesson.delivery.reasons[0]).toMatch(/^Topic: /)
    await expect(why.getByText(/you prefer/)).toHaveCount(0)                                 // old preference-led notes are gone

    // The formats appear in the server's order, all after "How it works", and the lead is marked "Start here".
    const kindOf = { video: ['video', 'watch_first'], worked_example: ['worked_example'], interactive: ['exercises'],
      reading: ['read_more'], hands_on: ['practical'], course: ['course'], guided_walkthrough: ['walkthrough'],
      study_with_others: ['study'] }
    const shown = await page.locator('.c4l-lesson > .c4l-part').evaluateAll(parts =>   // parts without a kind (extra resources) are skipped
      parts.map(p => [...p.classList].find(c => c.startsWith('c4l-part-'))?.replace('c4l-part-', '')).filter(Boolean))
    const formatsShown = shown.map(k => Object.keys(kindOf).find(f => kindOf[f].includes(k))).filter(Boolean)
    expect(formatsShown).toEqual(lesson.delivery.order)
    const firstFormat = Math.min(...lesson.delivery.order.map(f => shown.findIndex(k => kindOf[f].includes(k))))
    expect(firstFormat).toBeGreaterThan(shown.indexOf('explanation'))
    const lead = page.locator(`.c4l-lesson > .c4l-part-${shown[firstFormat]}`)
    await expect(lead.getByText('Start here', { exact: true })).toBeVisible()
    await expect(page.locator('.c4l-start-here')).toHaveCount(1)
    // Lesson length: the system's top 3 formats are open, the others are folded (still in the page, closed).
    for (const [i, format] of lesson.delivery.order.entries()) {
      const part = page.locator(`.c4l-lesson > .c4l-part-${kindOf[format].find(k => shown.includes(k))}`)
      if (i < 3) expect(await part.evaluate(el => el.tagName)).toBe('SECTION')          // open, not foldable
      if (i >= 3) {
        expect(await part.evaluate(el => el.tagName)).toBe('DETAILS')
        expect(await part.evaluate(el => el.open)).toBe(false)
      }
    }
    if (lesson.delivery.length_note) await expect(why.getByText(lesson.delivery.length_note, { exact: true })).toBeVisible()
    const section = page.locator('.c4l-part-exercises')
    if (await section.evaluate(el => el.tagName === 'DETAILS' && !el.open)) await section.locator('summary').click()   // folded: open it, as a student would
    await expect(section.getByRole('heading', { name: /Practice: interactive exercises/ })).toBeVisible()
    await expect(section.locator('li.c4x')).toHaveCount(exercisesSection.exercises.length)

    // One exercise end to end: a deliberately wrong answer -> "Not quite" only -> hint -> show answer -> try again.
    const first = section.locator('li.c4x').first()
    const type = exercisesSection.exercises[0].type
    if (type === 'fill_blank') await first.getByLabel('Your answer for ____').fill('certainly not the answer')
    else if (type !== 'order_steps') await first.getByRole('radio').last().check()   // order_steps starts shuffled (never correct)
    const check = page.waitForResponse(r => r.url().includes('/exercises/check'))
    await first.getByRole('button', { name: 'Check' }).click()
    const checked = await (await check).json()
    console.log(`Exercises checked in lesson ${lesson.topic_id} (${exercisesSection.exercises.map(e => e.type).join(', ')}); ` +
      `first check correct=${checked.correct}, attempt ${checked.attempt_number}`)
    await expect(first.getByRole('status')).toContainText(checked.correct ? 'Correct!' : 'Not quite.')
    if (!checked.correct) {
      expect(checked.explanation).toBeUndefined()
      await expect(first.locator('.c4x-solution')).toHaveCount(0)
      await first.getByRole('button', { name: 'Show hint' }).click()
      await expect(first.locator('.c4x-hint')).toHaveText(`💡 ${exercisesSection.exercises[0].hint}`)
      await first.getByRole('button', { name: 'Show answer' }).click()
      await expect(first.getByRole('status')).toContainText('Here is the answer.')
    }
    await expect(first.locator('.c4x-solution')).toBeVisible()
    await first.getByRole('button', { name: 'Try again' }).click()
    await expect(first.getByRole('button', { name: 'Check' })).toBeVisible()

    // Keyboard: an order_steps line moves with the arrow buttons (Enter on a focused button).
    const order = section.locator('li.c4x').filter({ has: page.locator('.c4x-order') }).first()
    if (await order.count()) {
      const before = await order.locator('.c4x-order code').allInnerTexts()
      await order.getByRole('button', { name: 'Move line 2 up' }).focus()
      await page.keyboard.press('Enter')
      const after = await order.locator('.c4x-order code').allInnerTexts()
      expect(after.slice(0, 2)).toEqual([before[1], before[0]])
    }

    // 390 px wide, light and dark: no horizontal page scroll, and the exercise card follows the theme tokens.
    await page.setViewportSize({ width: 390, height: 844 })
    const backgrounds = []
    for (const theme of ['light', 'dark']) {
      await page.evaluate(t => { document.documentElement.dataset.theme = t }, theme)
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth)
      expect(overflow, `horizontal scroll in ${theme} theme at 390 px`).toBeLessThanOrEqual(0)
      backgrounds.push(await first.evaluate(el => getComputedStyle(el).backgroundColor))
    }
    expect(backgrounds[0]).not.toBe(backgrounds[1])
  })

  // After a failed quiz, "Open this lesson again" asks the server for the lesson again, so the student gets the
  // version the system decided (step-by-step, with the ideas they missed first), not a redraw of the old lesson.
  test('"Open this lesson again" after a failed quiz loads the new version from the server', async ({ page }) => {
    await uploadCv(page)
    const career = await openForm(page)
    await fillForm(page, ['Reading documentation and books'])
    await submitAndExpectRoadmap(page, career.name)
    await page.getByRole('tab', { name: 'Adaptive Roadmap', exact: true }).click()
    await expect(page.getByText('Loading your lessons…')).toHaveCount(0, { timeout: ANALYSIS_TIMEOUT })
    await openRoadmapDetails(page)
    const openLesson = page.getByRole('button', { name: 'Open lesson' })
    if (await openLesson.count() === 0) {
      const reason = `No curated lesson is open in the roadmap Component 03 decided for this CV (${career.name}); ` +
        'the reopen flow could not be reached, so this test was skipped (not passed).'
      console.log(`SKIPPED: ${reason}`)
      test.skip(true, reason)
    }
    const first = page.waitForResponse(r => r.url().includes('/activity?') && r.request().method() === 'GET')
    await openLesson.first().click()
    const before = await (await first).json()
    expect(before.sections.map(s => s.kind)).not.toContain('focus')

    // Submit the quiz with nothing answered: 0% -> re-teach.
    const attempt = page.waitForResponse(r => r.url().includes('/attempts') && r.request().method() === 'POST')
    await page.getByRole('button', { name: 'Submit quiz' }).click()
    const result = await (await attempt).json()
    expect(result.decision.case).toBe('reteach')
    expect(result.decision.next_mode).toBe('foundation')
    await expect(page.getByRole('heading', { name: 'Let’s learn this again, step by step' })).toBeVisible()

    const again = page.waitForResponse(r => r.url().includes('/activity?') && r.request().method() === 'GET')
    await page.getByRole('button', { name: 'Open this lesson again' }).click()
    const after = await (await again).json()                       // a new request: the lesson is not redrawn
    expect(new URL((await again).url()).searchParams.has('mode')).toBe(false)
    expect(after.topic_id).toBe(before.topic_id)
    expect(after.mode).toBe('foundation')
    expect(after.sections.map(s => s.kind).slice(0, 2)).toEqual(['objective', 'focus'])
    await expect(page.locator('.c4l-part-focus')).toBeVisible()
    await expect(page.locator('.c4r-tag').filter({ hasText: /^Step-by-step version/ })).toBeVisible()
  })

  // Commit 4: a certificate is "Uploaded, not verified" and counts nothing until the system's certificate check; the
  // check's questions never carry answers, and the result says what changed and what did not. The answers here are
  // not known to the test, so it accepts either outcome and checks what the page shows for that outcome.
  test('a certificate counts nothing until the system\'s certificate check', async ({ page }) => {
    await uploadCv(page)
    const career = await openForm(page)
    for (const skill of await skillGroups(page).all()) await skill.getByRole('radio', { name: /Very confident/ }).check()
    await page.getByRole('checkbox', { name: 'Online courses' }).check()
    await page.getByRole('radio', { name: '4–6 hours' }).check()
    await page.getByLabel(/relevant projects/).fill('0')
    await page.getByLabel(/professional certifications/).fill('1')
    await page.getByLabel(/relevant internships/).fill('0')
    await submitAndExpectRoadmap(page, career.name)
    await page.getByRole('tab', { name: 'Skill Gap Overview', exact: true }).click()

    const BANKS = ['Programming Fundamentals', 'Python', 'SQL', 'Git', 'Object-Oriented Programming',
      'Data Structures and Algorithms', 'HTML and CSS', 'JavaScript', 'Java', 'Linux', 'Networking Fundamentals',
      'Cloud Computing Fundamentals', 'Docker', 'REST API Design', 'AWS', 'React', 'CI/CD', 'ETL and Data Pipelines',
      'TypeScript', 'Kubernetes', 'Spring Boot', 'Terraform']
    const claimed = page.locator('article.c4r-skill').filter({ has: page.getByRole('button', { name: '+ Add proof' }) })
    const names = await claimed.locator('h3').allInnerTexts()
    if (!names.length) {
      const reason = `No claimed (unverified) skill in the roadmap Component 03 decided for this CV (${career.name}); ` +
        'the proof form could not be reached, so this test was skipped (not passed).'
      console.log(`SKIPPED: ${reason}`)
      test.skip(true, reason)
    }
    const name = names.find(n => BANKS.includes(n)) || names[0]
    await claimed.filter({ has: page.getByRole('heading', { name, exact: true }) }).getByRole('button', { name: '+ Add proof' }).click()
    const dialog = page.getByRole('dialog', { name: `Add proof for ${name}` })
    await dialog.getByRole('radio', { name: /Certificate file/ }).check()
    await dialog.getByLabel('Certificate file', { exact: true }).setInputFiles({ name: 'certificate.pdf', mimeType: 'application/pdf',
      buffer: Buffer.from('%PDF-1.4\n% e2e certificate\n') })
    await dialog.getByRole('button', { name: 'Submit' }).click()
    await expect(dialog).toHaveCount(0, { timeout: ANALYSIS_TIMEOUT })

    const item = page.locator('.c4r-evidence-item').filter({ hasText: name }).first()
    console.log(`Certificate check e2e: claimed skills [${names.join(', ')}], tested ${name} (${BANKS.includes(name) ? 'has a question bank' : 'no question bank'})`)
    if (!BANKS.includes(name)) {
      await expect(item.getByText('No check available yet for this skill (counts 0)')).toBeVisible()
      await expect(item.getByText(new RegExp(`There is no check for ${escape(name)} in C4 yet`))).toBeVisible()
      await expect(item.getByRole('button', { name: 'Take the certificate check' })).toHaveCount(0)
      return
    }
    await expect(item.getByText('Uploaded, not verified (counts 0)')).toBeVisible()
    const opened = page.waitForResponse(r => r.url().includes('/certificate-check') && r.request().method() === 'GET')
    await item.getByRole('button', { name: 'Take the certificate check' }).click()
    const check = await (await opened).json()
    expect(check.questions.length).toBeGreaterThan(0)
    for (const q of check.questions) expect(Object.keys(q).filter(k => ['answer', 'explanation'].includes(k))).toEqual([])
    const checkDialog = page.getByRole('dialog', { name: `Certificate check: ${name}` })
    for (const group of await checkDialog.locator('fieldset.c4l-question').all()) await group.getByRole('radio').first().check()
    const submitted = page.waitForResponse(r => r.url().includes('/certificate-check') && r.request().method() === 'POST')
    await checkDialog.getByRole('button', { name: 'Submit the certificate check' }).click()
    const result = await (await submitted).json()
    for (const r of result.check_result.results) expect(Object.keys(r)).not.toContain('correct_answer')
    await expect(checkDialog.getByText(/What did not change/)).toBeVisible()
    await checkDialog.getByRole('button', { name: 'Close' }).click()
    console.log(`Certificate check e2e: ${result.check_result.correct}/${result.check_result.total} correct, passed=${result.check_result.passed}`)
    if (result.check_result.passed) {
      await expect(item.getByText(/Uploaded, not verified · check passed \(counts [23]\/5\)/)).toBeVisible()
    } else {
      await expect(item.getByText('Uploaded, not verified (counts 0)')).toBeVisible()
      await expect(item.getByText(/^Lessons to finish first:/)).toBeVisible()
      await expect(item.getByRole('button', { name: /Take the certificate check/ })).toHaveCount(0)
    }
  })
})
