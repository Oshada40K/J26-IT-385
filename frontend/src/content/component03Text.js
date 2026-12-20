// Component 03 (Career prediction): the words shown on the page, kept in one file so they are
// easy to edit. Owner: Oshada.
//
// How to edit
// - Change the words inside the quotes. Keep the parts inside ${...}: they are filled in with your
//   results (job names and numbers).
// - Words listed in TERMS get a small ⓘ tooltip wherever they appear in a method tag, in a
//   "What this shows" or "How to read it" line, or in a note. Edit TERMS to change a meaning.
// - TOOL_NAMES gives short display names for long O*NET tool names. Only the text on screen
//   changes; your data keeps the full name.
// - Numbers are shown with one decimal (32.3). That is done in c3Model.js (dec1), not here.

// ---------- Shared ----------
export const LABELS = {
  shows: 'What this shows:',
  read: 'How to read it:',
  about: n => `about ${n}`,          // a score range whose two ends round to the same number
  retry: 'Try again',
  points: n => `${n} points`,
  searchAll: n => `Or search all ${n} jobs…`,
  loadingJobs: 'Loading jobs…',
}

// One plain sentence for each technical word.
export const TERMS = {
  'match score': 'A number from 0 to 100 that shows how well your skills fit a job. It is not a test mark or a chance of getting hired.',
  SHAP: 'A method that shows how many points each skill or factor added to your score or took away from it.',
  LIME: 'A second method that copies the AI with a simple model around your answers. We use it to double-check SHAP.',
  'O*NET': 'A free US government job database that lists the tools, skills and knowledge each job needs.',
  XGBoost: 'The type of AI model that works out your match scores.',
  'Contrastive explanation': 'An explanation that puts two jobs side by side and shows what makes one score higher.',
  'Monte Carlo': 'A test that runs the AI many times on slightly changed copies of your CV to see if the answer stays the same.',
  'what-if': 'We change one thing in your profile and ask the AI to score the jobs again.',
  'Big Five': 'Five personality traits used by psychologists: Openness, Conscientiousness, Extraversion, Agreeableness and Neuroticism.',
  'soft skills': 'People and thinking skills, such as speaking, writing and solving problems.',
  'in-demand': 'Tools that O*NET marks as wanted by many employers for this job.',
  Spearman: 'A number that shows if two lists are in the same order. 1 = exactly the same order.',
  'R²': "How closely LIME's simple copy matches the real AI. 100% = a perfect copy.",
  RIASEC: 'Six interest types: Realistic, Investigative, Artistic, Social, Enterprising and Conventional.',
  'Holland code': 'Your three strongest interest types, as letters (for example I = Investigative, S = Social).',
  median: 'The middle value: half are higher and half are lower.',
  'middle 50%': 'Half of the salaries in the job ads fall inside this range.',
  surrogate: 'A simple model that copies the real AI near your answers, so it is easier to explain.',
  percentile: 'The value that a given share of results fall below. The 95th percentile is higher than 95% of results.',
  baseline: 'The average score the AI starts from before it looks at your skills.',
}

// Skill levels (the 0-5 scale from Skill assessment) in words.
export const LEVELS = { 1: 'a beginner level', 2: 'a basic level', 3: 'a good level', 4: 'a strong level', 5: 'an expert level' }

// Short display names for long O*NET tool names. Names not listed here are shortened by two rules
// in c3Model.js (toolName): "3+ words ending in an acronym -> the acronym" and "drop the company
// name in front of a one-word product".
export const TOOL_NAMES = {
  'Hypertext markup language HTML': 'HTML',
  'Cascading style sheets CSS': 'CSS',
  'Structured query language SQL': 'SQL',
  'Amazon Web Services AWS software': 'AWS',
  'Amazon Web Services AWS CloudFormation': 'AWS CloudFormation',
  'Amazon Elastic Compute Cloud EC2': 'Amazon EC2',
  'Oracle Java': 'Java',
  'Oracle Java Enterprise Edition EE': 'Java EE',
  'Oracle Java 2 Platform Enterprise Edition J2EE': 'J2EE',
  'Atlassian JIRA': 'Jira',
  'Google Angular': 'Angular',
  'IBM Terraform': 'Terraform',
  'Apache Kafka': 'Kafka',
  'Jenkins CI': 'Jenkins',
  'Ansible software': 'Ansible',
  'Red Hat Ansible Engine': 'Ansible Engine',
  'Secure shell SSH software': 'SSH',
  'JetBrains IntelliJ IDEA': 'IntelliJ IDEA',
  'Microsoft Business Intelligence BI': 'Microsoft BI',
  'Microsoft Azure DevOps Services': 'Azure DevOps',
  'Salesforce.com Salesforce CRM': 'Salesforce',
  'Hypertext preprocessor PHP': 'PHP',
  'Google Android': 'Android',
}
// Company names dropped in front of a one-word product ("Apache Kafka" -> "Kafka").
export const TOOL_VENDORS = ['The MathWorks', 'Dassault Systemes', 'Atlassian', 'Apache', 'JetBrains']
// These are dropped only before a product-style word: "Oracle PeopleSoft" -> "PeopleSoft" and
// "IBM DB2" -> "DB2", but "Google Docs" and "Oracle Database" stay as they are.
export const TOOL_VENDORS_CAREFUL = ['Oracle', 'IBM', 'Google']

// Friendlier names for some of the AI's factor names (only the text on screen changes).
export const FACTOR_NAMES = {
  'Tool category coverage': 'Covering all types of tools this job needs',
  'In-demand tool coverage': 'Having the in-demand tools for this job',
}

// ---------- Page tabs (the five chapters) ----------
export const CHAPTERS = [
  { id: 'c3-ch-match', number: 1, title: 'Your best job', icon: 'career',
    text: 'The job that fits your skills best, its match score, and the reasons for it.' },
  { id: 'c3-ch-personality', number: 2, title: 'Your personality', icon: 'personality',
    text: 'How your personality quiz results changed your job scores.' },
  { id: 'c3-ch-compare', number: 3, title: 'Compare jobs', icon: 'grid',
    text: 'Your top 5 jobs, why #1 is ahead of the others, and how many jobs are open.' },
  { id: 'c3-ch-plan', number: 4, title: 'What to do next', icon: 'roadmap',
    text: 'Pick the job you want, see which skills raise your score most, and try changes yourself.' },
  { id: 'c3-ch-trust', number: 5, title: 'Can you trust this?', icon: 'check',
    text: 'We test the result and its reasons, so you can see how much to rely on them.' },
]
export const CHAPTER_STEP = n => `Step ${n}: `

// ---------- 1. Your best job ----------
export const HERO = {
  label: 'YOUR RESULT',
  rankOf: n => `of ${n}`,
  lead: 'Your best job:',
  intro: n => `We compared the skills in your CV and your soft skills with what ${n} jobs need (job data from O*NET). This job fits you best.`,
  scoreUnit: 'Match / 100',
  scoreNote: (score, n) => `Match score, not a test mark. ${score} is your highest of all ${n} jobs.`,
  preview: (from, to, learn, tool) => `Preview: ${from} → ${to} if you ${learn ? 'learn' : 'improve'} ${tool}`,
  chipSkills: n => `Uses ${n} of your skills`,
  chipSkillsTip: n => `${n} tools from your CV are on this job's tool list in O*NET.`,
  chipTests: (k, n) => (k === n ? 'Stays #1 in every test' : `#1 in ${k} of ${n} tests`),
  chipTestsTip: (k, n) => `We scored ${n} slightly changed versions of your CV. This job was #1 in ${k} of them.`,
  chipRange: range => `Likely score: ${range}`,
  chipRangeTip: n => `In most of the ${n} tests (9 in 10), your score stayed inside this range.`,
  chipShap: 'Reasons shown with SHAP',
  why: "See why it's #1",
}

export const BUILD = {
  title: 'How your score was built',
  method: 'Method: SHAP',
  shows: 'How your skills added points (or took some away) to make your match score.',
  read: 'Each bar adds or removes points. Green = added points, red = took points away. Point at a row for details.',
  rows: { start: 'Starting point', tech: 'Your tech skills', title: 'Job titles in your CV', knowledge: 'Your knowledge',
    soft: 'Your soft skills', lowered: 'Things that lowered it', total: 'Your final score' },
  tips: {
    start: 'Every job starts from the same average score before your skills are counted. Very small effects are added here too.',
    total: 'Your match score for this job, out of 100.',
  },
  key: { up: 'Added points', down: 'Took points away', total: 'Your final score' },
  shortAnswer: 'The short answer',
}

export const FACTORS = {
  title: "Which skills helped and which didn't",
  method: 'Method: SHAP',
  shows: 'How many points each skill or factor added to your score or took away.',
  read: 'Green = helped you, red = lowered your score. Tap a bar to see the reason it belongs to.',
  tip: (up, points) => `This ${up ? 'added' : 'took away'} ${points} points`,
  spoken: (up, points) => `${up ? 'raised' : 'lowered'} the score by ${points} points`,
  helped: 'Helped you',
  lowered: 'Lowered your score',
  technical: 'Technical details (SHAP)',
}

export const STORY = {
  title: 'The full story',
  method: 'Method: SHAP + automatic fact-check',
  shows: 'Your result explained in a few plain sentences.',
  read: "Each sentence was checked against the AI's own numbers. Tap “See how we checked” to see every check.",
  badge: (verified, total) => (verified === total
    ? `All ${total} sentences double-checked against the AI`
    : `${verified} of ${total} sentences match the AI`),
  show: 'See how we checked',
  hide: 'Hide the checks',
  loading: 'Writing and checking the explanation…',
}

export const SKILLS = {
  haveTitle: 'Skills you already have for this job',
  haveMethod: "Data: this job's tool list in O*NET",
  haveShows: 'Skills from your CV that this job uses.',
  haveRead: 'Green = skills you have, yellow = skills to learn.',
  balance: (have, learn) => `${have} skills you already have for this job, ${learn} in-demand tools to learn`,
  have: 'you have',
  learn: 'to learn',
  none: 'None found.',
  learnTitle: 'Skills to learn next',
  learnMethod: 'Data: in-demand tools in O*NET',
  learnShows: "Tools this job often needs that your CV doesn't show yet.",
  learnRead: 'Tap one to see how much it would raise your score.',
  gainTip: (level, gain, job) => `Learn it to ${level}: +${gain} points for ${job} (AI estimate)`,
  noGain: 'No score change was worked out for this skill.',
  ctaTitle: 'Turn these into a step-by-step plan',
  ctaText: 'Your Learning roadmap orders them by priority',
}

// ---------- 2. Your personality ----------
export const PERSONALITY = {
  title: 'Does your personality fit this job?',
  method: 'Method: SHAP + LIME',
  shows: "Two different methods (SHAP and LIME) measure how your personality changes each job's score. If both agree, you can trust it more.",
  read: 'Longer bar = more points from that trait. Pick a job to see its numbers.',
  badge: 'SHAP + LIME',
  teaser: 'Your five traits and the points they add will appear here',
  skipped: 'Do the personality quiz to see this.',
  sample: 'Your matches use a sample personality, not yours. Do the personality quiz to see this.',
  quiz: 'Do the personality quiz',
  loading: 'Working out how your personality changes each score…',
  jobs: 'Job to explain',
  // "Your personality changed the score of <job> by <+1.2> points. Total score: <32.3>."
  headline: ['Your personality changed the score of', 'by', 'points. Total score:'],
  reference: 'Starting point',
  segmentTip: (trait, points) => `${trait}: ${points} points (SHAP)`,
  barsTitle: 'Points from each trait: SHAP vs LIME',
  shapTip: points => `SHAP (exact): ${points} points`,
  limeTip: (points, spread) => `LIME: ${points} points, give or take ${spread} between runs`,
  keyShap: 'SHAP (exact)',
  keyLime: 'LIME (estimate)',
  agreeTitle: 'Do the two methods agree?',
  agree: {
    order: ['Same order', 'Do both methods put the traits in the same order? 1 = exactly the same order (Spearman).'],
    direction: ['Same direction', 'Traits where SHAP and LIME agree on + or −.'],
    gap: ['Average gap', 'How far apart the two methods are for each trait, on average.'],
    fit: ['LIME fit', "How well LIME's simple copy matches the real AI near you (R²). Higher is better."],
  },
  agreeNote: 'SHAP is exact and adds up to the score. LIME uses a simpler copy of the AI, so it can miss traits that work together. If both put the traits in the same order, they tell the same story.',
  heatTitle: 'Which of your top jobs suit your personality most',
  heatRead: 'Darker = more points. Tap a # column to explain that job.',
  heatAria: 'SHAP points per trait and job',
  heatTip: (job, trait, points) => `${job} · ${trait}: ${points} points`,
  total: 'Total',
  flowTitle: job => `How your traits build your soft skills (${job})`,
  flowTip: (trait, points, skill, total) => `${trait}: ${points} of ${skill}'s ${total} SHAP points`,
  flowNote: "The AI's SHAP points for each soft skill, split between the traits that build that skill.",
  whatIf: 'What if my personality were different?',
  whatIfNote: "Move a trait to see how each job's score would change. Your CV skills stay the same.",
  reset: 'Reset to my results',
  rescoring: 'Scoring again…',
  howTitle: 'How this is calculated',
  how: { shap: 'SHAP:', lime: 'LIME:', reference: 'Starting point:', flow: 'Trait → soft skill flow:' },
}

// ---------- 3. Compare jobs ----------
export const TOP5 = {
  title: 'Your top 5 jobs',
  method: 'Method: XGBoost match score',
  shows: 'The 5 jobs that fit your skills best, ranked by match score.',
  read: 'Longer bar = better fit. The gold row is your #1.',
  zoom: 'Show the gaps bigger',
  zoomNote: (lo, hi) => `Zoomed in to ${lo}–${hi} so small gaps are easier to see. The bars don't start at 0.`,
  best: 'Your #1',
  tied: 'Tied for #1',
  behind: gap => `${gap} points behind #1`,
  rank: n => `Rank ${n}`,
}

export const AHEAD = {
  title: 'Why is #1 ahead of the others?',
  method: 'Method: Contrastive explanation',
  shows: best => `Pick any job to see why ${best} scores higher than it, and what would change that.`,
  read: 'Tap one of your top jobs, or search any job. The gap is how many points #1 is ahead.',
  badge: 'Compare two jobs',
  picks: 'Compare with one of your top jobs',
  search: 'Search any job to compare',
  listError: 'Job list unavailable:',
  loading: (target, best) => `Comparing ${target} with ${best}…`,
  bestTag: '★ Your #1',
  targetTag: rank => `#${rank} of all jobs`,
  gapAria: gap => `Gap ${gap} points`,
  gap: 'points gap',
  diffTitle: 'What makes the difference',
  diffRead: 'Yellow = helps #1, blue = helps the other job.',
  helpsTarget: job => `← helps ${job}`,
  helpsBest: job => `helps ${job} →`,
  pointsTip: (best, bp, target, tp) => `${best}: ${bp} points · ${target}: ${tp} points`,
  inFavour: job => ` points in favour of ${job}`,
  more: n => `Show ${n} smaller differences`,
  fewer: 'Show fewer',
  diffNote: gap => `Each bar is one reason's share of the gap. Together they add up to the full gap of ${gap} points.`,
  flipTitle: 'Could the other job become #1?',
  flipCount: n => (n === 1 ? 'One change' : `${n} changes`),
  flipYes: (target, best) => ` would put ${target} above ${best}:`,
  flipEnd: (target, best) => `${target} passes ${best}`,
  flipNo: (target, best) => `No single skill, or up to 3 skills, would make ${target} pass ${best}.`,
  flipClosest: ' These come closest:',
  flipMove: (gain, gap) => `+${gain} points · gap now ${gap}`,
  learn: tool => `Learn ${tool}`,
  raise: (tool, level) => `Get ${tool} to ${level}`,
  both: 'Skills both jobs use',
  onlyTarget: job => `Your skills only ${job} uses`,
  missing: job => `${job} needs these, but your CV doesn't show them`,
  clipped: " One score was cut to fit the 0–100 range, so the gap shown can differ slightly from the AI's gap.",
  // The three summary sentences at the top of the comparison.
  same: (best, target) => `${best} and ${target} show the same score; ${best} is ahead before rounding.`,
  ahead: (best, gap, target, rank) => `${best} scores ${gap} points higher than ${target} (#${rank}).`,
  biggest: (reason, best, gap) => `The biggest reason: ${reason} gives ${best} ${gap} more points.`,
  behind: (target, reason, gap) => `${target} is ahead on ${reason} (+${gap} points), but not by enough.`,
}

export const MARKET = {
  title: 'Fit vs jobs available',
  method: 'Data: live job ads (Market Pulse)',
  shows: 'How well each job fits you, next to how many jobs are open for it right now. The two are never mixed.',
  read: 'Further right = fits you better. Higher = more jobs open. Top right is best.',
  tabs: 'Job market',
  loading: 'Reading live job-market data…',
  error: 'Market data unavailable:',
  collecting: 'Job-market data is being collected for the first time. This takes a few minutes; try again shortly.',
  notYet: 'Job-market data is not available yet for this market.',
  mapTitle: 'Your top jobs on one map',
  mapRead: market => `Right = fits you better · Up = more jobs open (${market}) · Best spot: top right`,
  mapAria: (rank, job, fit, open) => `#${rank} ${job}: fit ${fit}, ${open} open jobs`,
  zone: 'Good fit, many jobs',
  xAxis: 'How well it fits you →',
  yAxis: 'Jobs open now →',
  demand: { high: 'High demand', medium: 'Medium demand', low: 'Low demand', none: 'No jobs seen' },
  columns: ['Job', 'How well it fits you', 'Jobs open now', 'Salary (middle 50%)'],
  boards: family => `Job boards: ${family}`,
  notTracked: 'Not tracked on job boards',
  noData: 'No job data',
  demandTip: (rank, of, share, fresh, growth) => `#${rank} of ${of} tracked jobs · ${share}% of all tracked ads · ${fresh} new in the last 7 days${growth}`,
  growth: pct => ` · ${pct > 0 ? '+' : ''}${pct}% since last week`,
  noSalary: 'No salary info in the job ads',
  fewSalaries: 'Not enough salary data yet',
  salaryTip: (low, mid, high, n) => `Middle 50% of salaries: ${low} – ${high} · middle salary (median) ${mid} · from ${n} job ads`,
  salaryRupees: (low, high, rate) => ` · In rupees: ${low} – ${high} a year (1 USD = Rs ${rate})`,
  perYear: '/yr',
  perMonth: '/mo',
  sampleSize: n => ` n=${n}`,
  noteTracked: (market, n, date) => `${market}: ${n} tracked tech job families${date ? `, snapshot ${date}` : ''}.`,
  noteOutside: n => ` ${n} of your matches are outside the tracked tech families, so they have no job data.`,
  noteSriLanka: ' Sri Lanka means remote jobs open to people in Sri Lanka; no source lists on-site Sri Lankan vacancies.',
  noteRate: (rate, source, date) => ` Rupee amounts use today's rate, 1 USD = Rs ${rate} (${source}${date ? `, ${date}` : ''}); they convert foreign remote-job pay and are not Sri Lankan local salaries.`,
  noteNoRate: ' Rupee amounts are hidden because the current exchange rate could not be loaded.',
  open: 'Open Market Pulse',
}

// ---------- 4. What to do next ----------
export const GOAL = {
  title: 'Pick the job you want',
  method: 'Method: what-if re-scoring',
  shows: "We'll show how far it is from your #1 and what to learn to reach it.",
  read: 'Solid line = the job you picked, dashed line = your current #1. When the lines meet, your pick becomes #1.',
  badge: 'Goal mode',
  search: 'Search the job you want',
  ideas: 'Or start from one of your top jobs',
  listError: 'Job list unavailable:',
  empty: best => `Search any job, for example one you have always wanted. ${best} stays your #1 until a plan changes that.`,
  loading: job => `Planning a route to ${job}…`,
  today: 'Today',
  after: n => `After ${n} ${n === 1 ? 'step' : 'steps'}`,
  of: n => ` of ${n}`,
  score: score => `${score} points`,
  behind: (gap, leader) => ` · ${gap} points behind ${leader}`,
  reaches: 'Reaches #1',
  climbs: rank => `Climbs to #${rank}`,
  learn: tool => `Learn ${tool}`,
  raise: (tool, level) => `Get ${tool} to ${level}`,
  inDemand: 'In demand',
  stepTip: (job, gain) => `Score for ${job} after this step (+${gain})`,
  behindTop: gap => `${gap} points behind #1`,
  chartTitle: 'Closing the gap',
  chartSub: 'The score of the job you picked after each step, next to your current #1',
  chartAria: (step, score, rank) => `${step}: ${score} points, rank ${rank}`,
  step: n => `Step ${n}`,
  keyLeader: 'Your current #1',
  keyRank: '#number = rank among all jobs',
  // The summary sentence under the plan.
  already: job => `${job} is already your #1.`,
  noMove: job => `No single skill change moves ${job} closer to #1 right now.`,
  makesTop: (n, job, from) => `${n} skill ${n === 1 ? 'change' : 'changes'} would make ${job} your #1 (from #${from}).`,
  moves: (n, job, from, to, gap, leader) => `${n} skill ${n === 1 ? 'change' : 'changes'} would move ${job} from #${from} to #${to}; it would still be ${gap} points behind ${leader}.`,
}

export const WHAT_IF = {
  title: 'What if you learn one new skill?',
  method: 'Method: what-if re-scoring',
  shows: job => `Each row adds one skill to your CV and asks the AI to score ${job} again.`,
  read: 'Longer green bar = bigger jump. Point at or tap a row to preview it on your score at the top.',
  badge: 'One skill at a time',
  learn: 'Learn',
  improve: 'Improve',
  result: (from, to, gain) => `→ your score goes from ${from} to ${to} (+${gain})`,
  learnHow: level => `learn it to ${level}`,
  improveHow: (from, to) => (from === to ? 'improve it a little more' : `improve it from ${from} to ${to}`),
  empty: job => `No single new skill raises your score for ${job} much. Your CV already covers what the AI looks for. The jobs below show where one new skill matters more.`,
}

export const PATHS = {
  title: 'Want a different job? Your best next step for each',
  method: 'Method: what-if re-scoring',
  shows: 'For each of your other top jobs, the one skill that moves it closest to #1.',
  read: 'The bar shows how close each job is to your #1. Learn the skill shown to move that job up.',
  behind: gap => `${gap} points behind #1`,
  meter: (score, top) => `Score ${score} of the top score ${top}`,
  learn: 'Learn',
  gain: gain => ` +${gain} points`,
  becomesBest: ', it becomes your #1',
  moves: rank => `, it moves to #${rank}`,
  none: 'No in-demand tool is missing for this job.',
  pathBest: job => `Steps that make ${job} your #1`,
  pathToward: job => `Three steps towards ${job}`,
  stepScore: (score, rank) => `${score} · #${rank}`,
  noOvertake: job => `These steps close the gap, but ${job} stays #1.`,
}

export const EXPLORE = {
  title: 'Explore your options',
  shows: 'Try changes yourself, find a path to another job, and see two other kinds of fit.',
  read: 'Pick a tab. Each tab says what it shows at the top.',
  tabsAria: 'Explore tools',
  tabs: { sandbox: 'Play with your skills', map: 'Path to another job', effort: 'How much work each step takes',
    interests: 'Does it match what you enjoy?', knowledge: 'Does it match what you know?' },
  help: {
    sandbox: { method: 'Method: live re-scoring', shows: 'Change your skill levels and watch your top 10 jobs update.',
      read: 'Move the sliders. 0 = remove the skill. See how your top 10 changes.' },
    map: { method: 'Method: shared tools (O*NET)', shows: 'Stepping-stone jobs between your #1 and a job you choose.',
      read: 'Each link shows how many tools the two jobs share. Green tools = you already have them.' },
    effort: { method: 'Method: points per 10 hours of learning', shows: 'How many points each skill adds for every 10 hours of learning.',
      read: 'Longer bar = more points for your time. The quick win is the fastest gain.' },
    interests: { method: 'Method: Holland code (RIASEC) from your personality', shows: 'Which kinds of work you may enjoy, based on your personality.',
      read: 'This is separate from your skills score. Longer bar = better match with your interests.' },
    knowledge: { method: 'Method: O*NET knowledge areas', shows: 'Which jobs need the subjects you know.',
      read: 'Pick the subjects you studied. Longer bar = the job needs more of what you know.' },
  },
  sandbox: {
    loading: 'Scoring every job…',
    skills: 'Your skills (0 = remove)',
    reset: n => `Reset ${n} change${n > 1 ? 's' : ''}`,
    was: n => ` (was ${n})`,
    add: 'Add a tool, e.g. Docker',
    addAria: 'Add a tool at level 3',
    addButton: 'Add at level 3',
    unused: list => `Not in our job database, so not used: ${list}`,
    top: 'Your top 10 jobs',
  },
  map: {
    search: 'Search a job for the path',
    empty: best => `Pick a job to see stepping-stone jobs from ${best} to it.`,
    loading: 'Finding a path…',
    today: 'Today',
    goal: 'Goal',
    step: n => `Step ${n}`,
    score: (rank, score) => `#${rank} · ${score} points`,
    shared: pct => `${pct}% of tools shared`,
    more: n => `+${n} more`,
    nearby: 'Nearby jobs worth a look',
    nearbyTip: (near, rank) => `Close to ${near} · #${rank} for you`,
    none: 'No path through shared tools was found to this job.',
  },
  effort: {
    loading: 'Working out the hours for each skill…',
    quick: 'Quick win',
    big: 'Biggest gain',
    learn: tool => `Learn ${tool}`,
    win: (gain, hours) => `+${gain} points for about ${hours} h`,
    title: job => `Points per 10 hours for ${job}`,
    verb: { learn: 'Learn', improve: 'Improve' },
    stage: (stage, skill) => ` · ${stage} in your Learning roadmap (${skill})`,
    row: (gain, hours) => `+${gain} points · ${hours} h`,
    noHours: list => `No hour estimate in the Learning roadmap for: ${list}.`,
  },
  interests: {
    intro: 'This shows which kinds of work you may enjoy, using your personality. It is separate from the skills score above.',
    saved: 'Using your Personality analysis results.',
    browser: 'Using your Personality analysis answers from this browser.',
    manual: 'You have not done the personality quiz for this CV. Move the sliders to describe yourself (a quick guess), or do the quiz for a measured result.',
    moveOne: 'Move at least one slider to see your interest match.',
    loading: 'Matching interests…',
    type: 'Your interest type (estimated)',
    letters: 'The three letters are your strongest interest types: R Realistic (hands-on), I Investigative (analysing), A Artistic (creating), S Social (helping), E Enterprising (leading), C Conventional (organising).',
    recommended: 'Your recommended jobs',
    best: 'Jobs that best match your interests',
    fit: 'Interest match',
  },
  knowledge: {
    title: 'What did you study? Choose your subjects',
    empty: 'The skills AI only sees software tools, so it cannot tell, for example, a doctor from a nurse. Your subjects add that.',
    loading: 'Matching knowledge…',
    recommended: 'Your recommended jobs',
    best: 'Jobs that need your knowledge most',
    both: 'Need your knowledge and fit your skills best',
    fit: 'Knowledge match',
  },
  table: { job: 'Job', model: 'Skills score' },
}

// ---------- 5. Can you trust this? ----------
export const CONFIDENCE = {
  title: 'Would the answer change?',
  method: 'Method: Monte Carlo test',
  shows: (n, job, k) => `We tested ${n} slightly different versions of your CV. ${job} was #1 in ${k} of ${n}.`,
  read: 'Shaded bar = where the score could be. The line is your real score. A dot means the score barely moves.',
  firstIn: (k, n) => `#1 in ${k} of ${n} tests`,
  firstTip: 'How many of the tests put this job at #1',
  dot: 'barely moves',
  legend: { band: 'Where the score could be', point: 'Your score', dot: n => `Score barely moves (less than ${n} points)` },
  evidence: 'How clearly your CV shows your skills',
  evidenceAria: (high, medium, low) => `${high} clear, ${medium} partly clear, ${low} unclear skills`,
  levels: { high: 'clear', medium: 'partly clear', low: 'unclear' },
  reasonsTitle: 'Do the reasons stay the same?',
  reasonsShows: 'We also checked if the reasons behind your score stay the same in those tests.',
  stability: { high: 'Stays the same', moderate: 'Mostly the same', medium: 'Mostly the same', low: 'Changes a lot' },
  tiles: {
    label: { label: 'Reasons overall', tip: 'How steady the reasons stay when your CV is changed slightly.' },
    top: { label: 'Same main reason in', sub: 'of tests', tip: 'How often the biggest reason stays the same in the tests.' },
    top3: { label: 'Same top-3 reasons in', sub: 'of tests', tip: 'How often the three biggest reasons stay the same, on average.' },
    shift: { label: 'Average change per reason', suffix: ' points', sub: 'smaller = steadier', tip: 'How many points a reason moves on average between tests.' },
  },
}

export const QUALITY = {
  title: 'Are the reasons real?',
  method: 'Method: SHAP quality checks',
  shows: job => `Four automatic tests check that the reasons we show for ${job} really explain the score.`,
  yourJob: 'your best job',
  read: 'Point at or tap a box for details.',
  loading: 'Testing the explanation…',
  error: 'Quality checks unavailable:',
  addsUp: { label: 'The points add up to your score', yes: 'Yes ✓', off: gap => `Off by ${gap}`, sub: 'starting point + all reasons = your score',
    tip: 'We added the starting point and the points of every reason. The total equals your score. This was measured, not assumed.' },
  short: { label: 'Short and clear', sub: n => `reasons (of ${n}) explain most (80%) of your score`,
    tip: share => `Your top 3 reasons carry ${share}% of the explanation, so a short list is enough.` },
  real: { label: 'Our reasons matter', sub: 'more than random ones',
    tip: (shap, k, random, wins, orders) => `Removing the reasons we show drops the score by ${shap} points on average over ${k} removals; removing random ones drops it ${random} points. Ours beat ${wins}% of ${orders} random orders.` },
  removal: { label: 'Removal test', sub: '0 = no match, 1 = perfect match',
    tip: 'We remove one reason at a time and see how much the score drops. This number shows whether the biggest drops come from the biggest reasons.' },
  chartRead: barely => `When we remove the reasons we show (yellow), the score drops fast. Removing random reasons (grey) ${barely ? 'barely changes it' : 'changes it less'}. So our reasons are the real ones.`,
  chartAria: (from, to, random) => `Removal test: removing our reasons drops the score from ${from} to ${to}; removing random ones ends at ${random}.`,
  removed: n => `${n} removed`,
  ours: 'Removing our reasons (yellow)',
  random: n => `Removing random reasons (grey, average of ${n})`,
  reference: value => ` Reference value for a removed reason: ${value}.`,
}

export const UNUSED = {
  line: list => `Skills in your CV we couldn't use (not in our job database): ${list}`,
}

export const METHOD = {
  title: 'How this recommendation works',
  first: 'This score compares your skills with what jobs need. It is not a chance of getting hired.',
  method: 'Method: XGBoost + SHAP',
  shows: 'How the AI turns your CV into a match score, step by step.',
  read: 'Follow the steps from left to right. Point at a step to learn more.',
  tiles: { model: 'Model', data: 'Job data', jobs: 'Jobs compared', features: 'Things compared per job' },
  steps: [
    ['Your CV skills', 'Your tools and skill levels, read from your CV on the Skill assessment page.'],
    ['Your soft skills', 'Soft-skill levels from your personality quiz on the Personality page.'],
    [(n, jobs) => `${n} checks × ${jobs} jobs`, 'Your profile is compared with every job on the same 21 checks.'],
    ['XGBoost score', 'The AI turns those checks into a match score from 0 to 100.'],
    ['SHAP explanation', 'SHAP shows how many points each check added or took away.'],
    ['What-if + tests', 'Skill changes and slightly changed CVs are scored again to test the result.'],
  ],
}
