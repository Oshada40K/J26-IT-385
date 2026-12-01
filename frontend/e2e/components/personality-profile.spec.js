// Component 02: personality analysis (questionnaire, writing, scenarios, fused profile).
import { expect, test } from '@playwright/test'

const TRAITS = ['Openness', 'Conscientiousness', 'Extraversion', 'Agreeableness', 'Neuroticism']
// The first text analysis loads a language model on the backend (about a minute when cold).
const TEXT_MODEL_TIMEOUT = 150_000

// Each answer needs at least 80 words (backend config/writing.json).
const ANSWERS = {
  problem: 'I break a difficult problem into smaller parts, research each part carefully, try a simple version first and then test my ideas step by step until the solution works. '
    + 'Before I start I make sure I understand exactly what is being asked, so I read the brief twice and write down the main goal in one sentence. '
    + 'If I get stuck for a long time I explain the problem to a friend, because saying it out loud often shows me the step I missed.',
  team: 'In a team I usually organise the tasks, keep everyone informed about progress, and help teammates who are stuck so that we finish the project together on time. '
    + 'At the first meeting I like to agree on who does what and when we will check in again. '
    + 'I listen to different opinions before we decide, and when two people disagree I try to find the part they both agree on so we can move forward without hurt feelings. I also thank people for their work.',
  challenge: 'When our demo failed the day before the deadline I stayed calm, found the bug with my teammate, and we wrote down what went wrong so it would not happen again. '
    + 'At first I felt worried, but I reminded myself that panicking would only waste time. '
    + 'We split the remaining work, tested every feature again that evening and presented a working version the next day. Afterwards we added a checklist to our process, and since then we always run a full test two days before any deadline.',
  learning: 'I like to learn something new by reading the official documentation, watching a short tutorial and then building a small hands-on project to practise what I learned. '
    + 'I take short notes in my own words and come back to them a few days later to check that I still remember the main ideas. '
    + 'When something does not make sense I look for a second explanation from a different source, or I ask someone who already uses the tool every day.',
}

const stage = (page, name) => page.getByRole('navigation', { name: 'Assessment stages' }).getByRole('button', { name: new RegExp(name) })

// Varied answers: the backend flags identical answers to every statement as unreliable.
const CYCLE = ['Agree', 'Neutral', 'Disagree', 'Strongly agree']

// Answers every statement on the visible page. Attention checks ask for a specific
// answer; failing one picks a different option on purpose.
async function answerQuestionnairePage(page, { passAttentionChecks = true } = {}) {
  const groups = page.locator('form').getByRole('group')
  await expect(groups.first()).toBeVisible() // the questionnaire loads from the API
  for (const [index, item] of (await groups.all()).entries()) {
    const instruction = /please select "([^"]+)"/.exec(await item.innerText())?.[1]
    const answer = !instruction ? CYCLE[index % CYCLE.length]
      : passAttentionChecks ? instruction : (instruction === 'Neutral' ? 'Agree' : 'Neutral')
    await item.getByRole('radio', { name: answer, exact: true }).check()
  }
}

async function completeQuestionnaire(page, options) {
  await page.goto('/component02')
  await expect(page.getByRole('heading', { name: 'Big Five questionnaire' })).toBeVisible()
  for (;;) {
    await answerQuestionnairePage(page, options)
    const next = page.getByRole('button', { name: 'Next page' })
    if (!await next.isVisible()) break
    await next.click()
  }
  await page.getByRole('button', { name: 'Score my answers' }).click()
}

async function completeScenarios(page) {
  await stage(page, 'Situational judgement').click()
  const scenarios = page.locator('form').getByRole('group')
  await expect(scenarios.first()).toBeVisible()
  for (const scenario of await scenarios.all()) await scenario.getByRole('radio').first().check()
  await page.getByRole('button', { name: 'Score my choices' }).click()
}

async function completeWriting(page) {
  await stage(page, 'Behavioural answers').click()
  await page.getByRole('textbox', { name: /Problem solving/ }).fill(ANSWERS.problem)
  await page.getByRole('textbox', { name: /Teamwork/ }).fill(ANSWERS.team)
  await page.getByRole('textbox', { name: /Handling challenges/ }).fill(ANSWERS.challenge)
  await page.getByRole('textbox', { name: /Learning style/ }).fill(ANSWERS.learning)
  await page.getByRole('button', { name: 'Analyse my answers' }).click()
}

// Distance in px between an element's centre and the middle of the viewport (auto-scroll centres the next item).
const offCentre = locator => locator.evaluate(el => {
  const box = el.getBoundingClientRect()
  return Math.abs(box.top + box.height / 2 - window.innerHeight / 2)
})

// scrollY once any smooth scroll has finished (unchanged across 300 ms).
async function settledScrollY(page) {
  let last = await page.evaluate(() => window.scrollY)
  for (;;) {
    await page.waitForTimeout(300)
    const now = await page.evaluate(() => window.scrollY)
    if (now === last) return now
    last = now
  }
}

async function expectMeters(page, source) {
  for (const trait of TRAITS) {
    await expect(page.getByRole('meter', { name: new RegExp(`^${trait} from ${source}`) })).toBeVisible()
  }
}

test.describe('Component 02 - Personality analysis', () => {
  test('keeps the final profile locked until a part is complete', async ({ page }) => {
    await page.goto('/component02')
    await expect(page.getByRole('heading', { name: 'Discover your work personality' })).toBeVisible()
    await expect(stage(page, 'Your profile')).toBeDisabled()
    await expect(page.getByText('Complete any of the three parts')).toBeVisible()
  })

  test('requires every statement on a questionnaire page before moving on', async ({ page }) => {
    await page.goto('/component02')
    await expect(page.getByText('Page 1 of 7 · 0 of 52 answered')).toBeVisible()
    await expect(page.getByRole('button', { name: 'Next page' })).toBeDisabled()
    await answerQuestionnairePage(page)
    await expect(page.getByText('Page 1 of 7 · 7 of 52 answered')).toBeVisible()
    await page.getByRole('button', { name: 'Next page' }).click()
    await expect(page.getByText('Page 2 of 7')).toBeVisible()
  })

  test('states the length, including the attention checks, and keeps pages short', async ({ page }) => {
    await page.goto('/component02')
    await expect(stage(page, 'Big Five questionnaire')).toContainText('52 statements (2 attention checks) · about 6 minutes')
    await expect(page.getByText('About 6 minutes · 52 statements')).toBeVisible()
    await expect(page.getByText(/Two statements are attention checks/)).toBeVisible()

    const groups = page.locator('form').getByRole('group')
    let total = 0
    for (let n = 1; ; n++) {
      await expect(page.getByText(`Page ${n} of 7`)).toBeVisible()
      const count = await groups.count()
      expect(count, `statements on page ${n}`).toBeGreaterThanOrEqual(7)
      expect(count, `statements on page ${n}`).toBeLessThanOrEqual(8)
      total += count
      await answerQuestionnairePage(page)
      const next = page.getByRole('button', { name: 'Next page' })
      if (!await next.isVisible()) break
      await next.click()
    }
    expect(total).toBe(52)
  })

  test('moves to the next statement after an answer', async ({ page }) => {
    await page.goto('/component02')
    const groups = page.locator('form').getByRole('group')
    await groups.nth(0).getByRole('radio', { name: 'Agree', exact: true }).check()
    await expect.poll(() => offCentre(groups.nth(1))).toBeLessThan(40)
    await groups.nth(1).getByRole('radio', { name: 'Neutral', exact: true }).check()
    await expect.poll(() => offCentre(groups.nth(2))).toBeLessThan(40)
  })

  test('moves to the next scenario after an answer, but not when an answer is changed', async ({ page }) => {
    await page.goto('/component02')
    await stage(page, 'Situational judgement').click()
    const scenarios = page.locator('form').getByRole('group')
    await expect(scenarios.first()).toBeVisible()
    const count = await scenarios.count()

    await scenarios.nth(0).getByRole('radio').first().check()
    await expect.poll(() => offCentre(scenarios.nth(1))).toBeLessThan(40)

    // Changing an answer already given leaves the page where it is.
    const changed = scenarios.nth(0).getByRole('radio').nth(1)
    await changed.scrollIntoViewIfNeeded()
    const before = await settledScrollY(page)
    await changed.check()
    expect(await settledScrollY(page)).toBe(before)

    for (let i = 1; i < count - 1; i++) {
      await scenarios.nth(i).getByRole('radio').first().check()
      await expect.poll(() => offCentre(scenarios.nth(i + 1))).toBeLessThan(40)
    }
    // After the last scenario, the button row comes fully into view (it sits too near the
    // end of the page to be centred).
    await scenarios.nth(count - 1).getByRole('radio').first().check()
    await expect(page.getByRole('button', { name: 'Score my choices' })).toBeInViewport({ ratio: 1 })
  })

  test('keeps "Your profile so far" in view on wide screens and above the form on narrow ones', async ({ page }) => {
    const profile = page.getByRole('heading', { name: 'Your profile so far' })
    await page.goto('/component02')
    await expect(page.getByText('Page 1 of 7')).toBeVisible()
    await page.evaluate(() => window.scrollTo(0, document.body.scrollHeight))
    await expect(page.getByRole('button', { name: 'Next page' })).toBeInViewport()
    await expect(profile).toBeInViewport()

    await page.setViewportSize({ width: 1024, height: 800 })
    await page.evaluate(() => window.scrollTo(0, 0))
    await expect(profile).toBeInViewport()
    const profileTop = (await profile.boundingBox()).y
    expect(profileTop).toBeLessThan((await page.getByRole('heading', { name: 'Big Five questionnaire' }).boundingBox()).y)
  })

  test('scores the completed questionnaire into Big Five traits', async ({ page }) => {
    await completeQuestionnaire(page)
    await expectMeters(page, 'questionnaire')
    await expect(page.getByText('1 of 3 parts complete.')).toBeVisible()
    await expect(stage(page, 'Big Five questionnaire')).toContainText('Done')
    await expect(page.getByRole('alert')).toHaveCount(0)
  })

  test('warns when an attention check is answered incorrectly', async ({ page }) => {
    await completeQuestionnaire(page, { passAttentionChecks: false })
    await expectMeters(page, 'questionnaire')
    await expect(page.getByRole('alert')).toHaveText('An attention check was not answered as instructed, so these answers may be careless.')
  })

  test('keeps questionnaire answers after a page reload', async ({ page }) => {
    await page.goto('/component02')
    await answerQuestionnairePage(page)
    await page.reload()
    await expect(page.getByText('7 of 52 answered')).toBeVisible()
  })

  test('resets the questionnaire after confirmation, including the saved draft', async ({ page }) => {
    await page.goto('/component02')
    const reset = page.getByRole('button', { name: 'Reset Big Five questionnaire' })
    await expect(page.getByText('Page 1 of 7 · 0 of 52 answered')).toBeVisible()
    await expect(reset).toBeDisabled() // nothing to clear yet

    await answerQuestionnairePage(page)
    await page.getByRole('button', { name: 'Next page' }).click()
    await page.locator('form').getByRole('group').first().getByRole('radio', { name: 'Agree', exact: true }).check()
    await expect(page.getByText('Page 2 of 7 · 8 of 52 answered')).toBeVisible()

    // Cancel keeps everything.
    await reset.click()
    const dialog = page.getByRole('alertdialog', { name: 'Reset Big Five questionnaire?' })
    await expect(dialog).toContainText('Are you sure? Your answers for this part will be cleared.')
    await expect(dialog.getByRole('button', { name: 'Cancel' })).toBeFocused()
    await dialog.getByRole('button', { name: 'Cancel' }).click()
    await expect(dialog).toBeHidden()
    await expect(page.getByText('Page 2 of 7 · 8 of 52 answered')).toBeVisible()

    await reset.click()
    await dialog.getByRole('button', { name: 'Reset' }).click()
    await expect(dialog).toBeHidden()
    await expect(page.getByText('Page 1 of 7 · 0 of 52 answered')).toBeVisible()
    await expect(page.locator('form').getByRole('radio', { checked: true })).toHaveCount(0)
    await expect(page.getByRole('heading', { name: 'Big Five questionnaire' })).toBeFocused()

    await page.reload()
    await expect(page.getByText('Page 1 of 7 · 0 of 52 answered')).toBeVisible()
  })

  test('resets scored scenarios and removes them from the profile so far', async ({ page }) => {
    await page.goto('/component02')
    await completeScenarios(page)
    await expectMeters(page, 'scenario choices')

    await page.getByRole('button', { name: 'Reset Situational judgement' }).click()
    await page.getByRole('alertdialog').getByRole('button', { name: 'Reset' }).click()
    await expect(page.getByRole('meter')).toHaveCount(0)
    await expect(page.getByText('Complete any of the three parts')).toBeVisible()
    await expect(stage(page, 'Situational judgement')).toContainText('To do')
    await expect(stage(page, 'Your profile')).toBeDisabled()
    await expect(page.locator('form').getByRole('radio', { checked: true })).toHaveCount(0)

    await page.reload()
    await expect(page.getByText(/^0 of \d+ scenarios answered$/)).toBeVisible()
    await expect(page.getByText('Complete any of the three parts')).toBeVisible()
  })

  test('resets the written answers', async ({ page }) => {
    await page.goto('/component02')
    await stage(page, 'Behavioural answers').click()
    await page.getByRole('textbox', { name: /Problem solving/ }).fill(ANSWERS.problem)
    await page.getByRole('textbox', { name: /Teamwork/ }).fill(ANSWERS.team)

    await page.getByRole('button', { name: 'Reset Behavioural answers' }).click()
    await page.getByRole('alertdialog').getByRole('button', { name: 'Reset' }).click()
    for (const box of await page.getByRole('textbox').all()) await expect(box).toHaveValue('')
    await expect(page.getByText('0 of 4 answers have at least 80 words')).toBeVisible()

    await page.reload()
    await expect(page.getByRole('textbox', { name: /Problem solving/ })).toHaveValue('')
  })

  test('scores the situational judgement scenarios', async ({ page }) => {
    await page.goto('/component02')
    await completeScenarios(page)
    await expectMeters(page, 'scenario choices')
    await expect(stage(page, 'Situational judgement')).toContainText('Done')
  })

  test('research participation is optional and needs consent plus the background questions', async ({ page }) => {
    await page.goto('/component02')
    const card = page.getByRole('region', { name: /Take part in the research study/ })
    await expect(card).toBeVisible()
    await card.getByText('Read the full information').click()
    await expect(card.getByText(/We do not save your name, email address or account/)).toBeVisible()
    const takePart = card.getByRole('button', { name: 'Take part' })
    await expect(takePart).toBeDisabled()
    await card.getByRole('checkbox').check()
    await expect(takePart).toBeDisabled()                                  // background questions still missing
    await card.getByRole('combobox', { name: 'Year of study' }).selectOption('Year 3')
    await card.getByRole('combobox', { name: 'Degree programme' }).selectOption('Information Technology')
    await card.getByRole('combobox', { name: 'Previous work or internship experience' }).selectOption('Internship')
    await card.screenshot({ path: 'test-results/personality-consent.png' })
    await takePart.click()
    await expect(page.getByText(/You are taking part in the research study/)).toBeVisible()
    await page.reload()                                                    // the choice is kept for this session
    await expect(page.getByText(/You are taking part in the research study/)).toBeVisible()
  })

  test('saves a participant anonymously and lets them withdraw', async ({ page }) => {
    await page.goto('/component02')
    const card = page.getByRole('region', { name: /Take part in the research study/ })
    await card.getByRole('checkbox').check()
    await card.getByRole('combobox', { name: 'Year of study' }).selectOption('Year 4')
    await card.getByRole('combobox', { name: 'Degree programme' }).selectOption('Software Engineering')
    await card.getByRole('combobox', { name: 'Previous work or internship experience' }).selectOption('None')
    await card.getByRole('button', { name: 'Take part' }).click()
    await completeQuestionnaire(page)
    await stage(page, 'Your profile').click()
    const saved = page.getByRole('status').filter({ hasText: 'saved anonymously for the research study' })
    await expect(saved).toBeVisible({ timeout: TEXT_MODEL_TIMEOUT })
    const studyId = (await saved.locator('code').textContent()).trim()
    expect(studyId).toMatch(/^S-[0-9A-F]{12}$/)
    const participation = page.getByRole('region', { name: 'Research participation' })
    await expect(participation.getByText(studyId)).toBeVisible()
    await expect(participation.getByRole('button', { name: 'Change' })).toHaveCount(0)   // only withdrawal once saved
    await participation.getByRole('button', { name: 'Withdraw from the study' }).click()
    await expect(page.getByText(/You are not taking part in the research study/)).toBeVisible()
  })

  test('explains difficult words without changing the statement', async ({ page }) => {
    await page.goto('/component02')
    const item = page.locator('#likert-E1')                    // "I am the life of the party."
    await expect(item.locator('legend')).toContainText('I am the life of the party.')
    await expect(item.locator('.personality-likert-hint')).toHaveText(/life of the party = /)
    await expect(item).toHaveAttribute('aria-describedby', 'likert-hint-E1')
    await expect(page.locator('#likert-E3 .personality-likert-hint')).toHaveCount(0)   // plain statement: no hint
    await page.locator('form').screenshot({ path: 'test-results/personality-hints.png' })
  })

  test('requires at least 80 words in every answer before analysing writing', async ({ page }) => {
    await page.goto('/component02')
    await stage(page, 'Behavioural answers').click()
    await page.getByRole('textbox', { name: /Problem solving/ }).fill('I plan carefully.')
    await expect(page.getByText('3 words · 77 more needed')).toBeVisible()
    await page.getByRole('textbox', { name: /Teamwork/ }).fill(ANSWERS.team)
    await page.getByRole('textbox', { name: /Handling challenges/ }).fill(ANSWERS.challenge)
    await page.getByRole('textbox', { name: /Learning style/ }).fill(ANSWERS.learning)
    await expect(page.getByText('3 of 4 answers have at least 80 words')).toBeVisible()
    await expect(page.getByRole('button', { name: 'Analyse my answers' })).toBeDisabled()
    await page.getByRole('textbox', { name: /Problem solving/ }).fill(ANSWERS.problem)
    await expect(page.getByText('4 of 4 answers have at least 80 words')).toBeVisible()
    await expect(page.getByRole('button', { name: 'Analyse my answers' })).toBeEnabled()
    // ...and at most 400 (protects the server; backend config/writing.json).
    await page.getByRole('textbox', { name: /Problem solving/ }).fill('word '.repeat(410))
    await expect(page.getByText('410 words · 10 over the 400-word limit, please shorten')).toBeVisible()
    await expect(page.getByText('1 answer is longer than 400 words')).toBeVisible()
    await expect(page.getByRole('button', { name: 'Analyse my answers' })).toBeDisabled()
    await page.getByRole('textbox', { name: /Problem solving/ }).fill(ANSWERS.problem)
    await expect(page.getByRole('button', { name: 'Analyse my answers' })).toBeEnabled()
  })

  // The text model is CPU-heavy: on a 4-core laptop, two browsers plus two analyses at once starved the
  // model load (213 s instead of ~40 s). These two tests run one after another; the rest stay parallel.
  test.describe('writing model', () => {
    test.describe.configure({ mode: 'serial' })

    test('analyses written answers', async ({ page }) => {
      test.setTimeout(TEXT_MODEL_TIMEOUT + 60_000)
      await page.goto('/component02')
      await completeWriting(page)
      await expect(page.getByRole('meter', { name: /^Openness from writing/ })).toBeVisible({ timeout: TEXT_MODEL_TIMEOUT })
      await expectMeters(page, 'writing')
    })

    test('combines all three parts into a profile with a consistency score', async ({ page }) => {
      test.setTimeout(2 * TEXT_MODEL_TIMEOUT + 60_000)
      await completeQuestionnaire(page)
      await expectMeters(page, 'questionnaire')
      await completeScenarios(page)
      await expectMeters(page, 'scenario choices')
      await completeWriting(page)
      await expect(page.getByRole('meter', { name: /^Openness from writing/ })).toBeVisible({ timeout: TEXT_MODEL_TIMEOUT })

      await expect(page.getByText('All three parts are complete.')).toBeVisible()
      await page.getByRole('button', { name: 'See my combined profile' }).click()

      await expect(page.getByText('PERSONALITY CONSISTENCY SCORE')).toBeVisible({ timeout: TEXT_MODEL_TIMEOUT })
      await expect(page.locator('.personality-pcs-score strong')).toHaveText(/^\d{1,3}$/)
      await expect(page.locator('.personality-band')).toHaveText(/^(High|Moderate|Low)$/)
      await expect(page.getByText('Based on')).toBeVisible()
      for (const trait of TRAITS) {
        await expect(page.getByRole('meter', { name: new RegExp(`^${trait} combined: \\d+ out of 100$`) })).toBeVisible()
      }

      // SHAP evidence: every trait explains itself with at least three of the student's own answers.
      const why = page.locator('.personality-why')
      await expect(why).toHaveCount(TRAITS.length)
      for (let i = 0; i < TRAITS.length; i++) {
        await why.nth(i).getByText('Why this score?').click()
        expect(await why.nth(i).locator('li').count()).toBeGreaterThanOrEqual(3)
      }
      await expect(why.first().locator('li').first()).toContainText(/Questionnaire|Scenario|Writing/)
      await page.locator('.personality-final-trait').first().screenshot({ path: 'test-results/personality-why.png' })
    })
  })
})
