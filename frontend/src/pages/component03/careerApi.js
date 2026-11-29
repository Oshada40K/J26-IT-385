import { personalityChoice } from '../home/personalityChoice.js'

export const ENDPOINTS = {
  bestJob: '/api/career/best-job',
  topJobs: '/api/career/top-jobs',
  explanation: '/api/career/explanation',
}

// Tools the student added by hand (not found in the CV), kept in this browser per candidate.
const manualKey = candidateId => `careernova-c3-manual:${candidateId}`
export function manualSkills(candidateId) {
  if (!candidateId) return []
  try { return JSON.parse(localStorage.getItem(manualKey(candidateId)) || '[]') } catch { return [] }
}
export function saveManualSkills(candidateId, skills) {
  try { localStorage.setItem(manualKey(candidateId), JSON.stringify(skills)) } catch { /* not saved */ }
}
export async function searchTools(baseUrl, query) {
  const response = await fetch(`${baseUrl}/api/career/tools?${new URLSearchParams({ q: query })}`)
  if (!response.ok) return []
  return (await response.json()).tools
}
export const NO_SKILLS_CODE = 'NO_RECOGNISED_SKILLS'

export function describeCareerError(error, baseUrl) {
  if (error instanceof TypeError) return `Unable to connect to backend at ${baseUrl}.`
  const match = /^API error (\d+): ([\s\S]*)$/.exec(error?.message || '')
  if (match) {
    try {
      const detail = JSON.parse(match[2]).detail
      if (detail) return `HTTP ${match[1]}: ${typeof detail === 'string' ? detail : JSON.stringify(detail)}`
    } catch { /* Show the original response if it is not JSON. */ }
  }
  return error?.message || 'Unknown error'
}

// Research insights (what-if actions, confidence-aware ranges, explanation stability).
// Kept out of ENDPOINTS: it is slower than the core three and is loaded after them, so the
// CV upload flow and Component 04's reuse of top-jobs are unaffected.
export const INSIGHTS_ENDPOINT = '/api/career/insights'

export function getCareerInsights(baseUrl, session) {
  return fetchCareer(INSIGHTS_ENDPOINT, baseUrl, session)
}

export function getCareerResult(key, baseUrl, session) {
  return fetchCareer(ENDPOINTS[key], baseUrl, session)
}

// "Why not X?": the best match compared with any occupation (O*NET-SOC code).
export function getCareerContrast(baseUrl, session, code) {
  return fetchCareer('/api/career/contrast', baseUrl, session, { job: code })
}

// Dream-career goal mode: skill plan that would make the chosen occupation the best match.
export function getCareerGoal(baseUrl, session, code) {
  return fetchCareer('/api/career/goal', baseUrl, session, { job: code })
}

// Quantitative quality of the SHAP explanation (exactness, sparsity, faithfulness).
export function getExplanationQuality(baseUrl, session) {
  return fetchCareer('/api/career/explanation-quality', baseUrl, session)
}

// Fit vs market demand for the five recommended careers (Market Pulse data, read-only).
export function getMarketFit(baseUrl, session) {
  return fetchCareer('/api/career/market-fit', baseUrl, session)
}

// Explore tools (all re-run the saved model; see the backend modules of the same names).
// Personality XAI: exact SHAP + LIME over the student's Big Five traits; optional what-if traits.
export const getPersonalityXai = (baseUrl, session, traits) => fetchCareer('/api/career/personality-xai', baseUrl, session, {}, traits ? { traits } : {})
export const getNarrative = (baseUrl, session) => fetchCareer('/api/career/narrative', baseUrl, session)
export const getEffort = (baseUrl, session, code) => fetchCareer('/api/career/effort', baseUrl, session, code ? { job: code } : {})
export const getTransition = (baseUrl, session, code) => fetchCareer('/api/career/transition', baseUrl, session, { job: code })
export const runSandbox = (baseUrl, session, changes) => fetchCareer('/api/career/sandbox', baseUrl, session, {}, { changes })
export const getInterestFit = (baseUrl, session, traits) => fetchCareer('/api/career/interest-fit', baseUrl, session, {}, { traits })
export const getKnowledgeFit = (baseUrl, session, areas) => fetchCareer('/api/career/knowledge-fit', baseUrl, session, {}, { areas })
export async function getKnowledgeAreas(baseUrl) {
  const response = await fetch(`${baseUrl}/api/career/knowledge-areas`)
  if (!response.ok) throw new Error(`API error ${response.status}: ${await response.text()}`)
  return (await response.json()).areas
}

// Component 02's own scoring API, called with the answers Component 02 keeps in this browser tab
// (sessionStorage "careernova-personality-draft"). Read-only use; returns null when there are none.
export async function personalityTraits(baseUrl) {
  let draft
  try { draft = JSON.parse(sessionStorage.getItem('careernova-personality-draft') || 'null') } catch { draft = null }
  if (!draft) return null
  const texts = Object.values(draft.text || {}).filter(text => typeof text === 'string' && text.trim())
  const payload = { questionnaire: draft.questionnaire ? draft.likert : null, sjt: draft.sjt ? draft.choices : null,
    answers: draft.writing && texts.length ? texts : null }
  if (!payload.questionnaire && !payload.sjt && !payload.answers) return null
  const response = await fetch(`${baseUrl}/api/personality/assess`, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(payload) })
  if (!response.ok) return null
  return (await response.json()).traits || null
}

// Every eligible occupation ({ code, title }) for the "Why not X?" picker. Not candidate-specific.
export async function getOccupations(baseUrl) {
  const response = await fetch(`${baseUrl}/api/career/occupations`)
  if (!response.ok) throw new Error(`API error ${response.status}: ${await response.text()}`)
  return (await response.json()).occupations
}

async function fetchCareer(path, baseUrl, session, extra = {}, body) {
  const live = Boolean(session?.candidate_id && session?.access_token)
  const params = new URLSearchParams({ ...extra, ...(live ? { candidate_id: session.candidate_id } : {}) }).toString()
  const query = params ? `?${params}` : ''
  const headers = live ? { Authorization: `Bearer ${session.access_token}` } : {}
  if (body !== undefined) headers['Content-Type'] = 'application/json'
  const manual = live ? manualSkills(session.candidate_id) : []
  if (live && personalityChoice(session.candidate_id) === 'skip') headers['X-Career-Personality'] = 'skip'
  if (manual.length) headers['X-Career-Manual-Skills'] = encodeURIComponent(JSON.stringify(manual))
  const response = await fetch(`${baseUrl}${path}${query}`, body === undefined ? { headers } : { method: 'POST', headers, body: JSON.stringify(body) })
  if (!response.ok) throw new Error(`API error ${response.status}: ${await response.text()}`)
  const data = await response.json()
  if (live && data.candidate_id !== session.candidate_id) {
    if (data.candidate_id === 'sample_candidate_001') {
      throw new Error(`The backend at ${baseUrl} returned a sample recommendation instead of your CV result. Deploy the updated Component 3 backend with candidate_id support, then reload recommendations.`)
    }
    throw new Error('The backend returned a recommendation for another candidate. Your results were not displayed. Check that the backend uses the uploaded CV candidate ID.')
  }
  return data
}

export async function getAllCareerResults(baseUrl, session) {
  const entries = await Promise.all(Object.keys(ENDPOINTS).map(async key => {
    try {
      return [key, { loading: false, data: await getCareerResult(key, baseUrl, session), error: null }]
    } catch (error) {
      return [key, { loading: false, data: null, error: describeCareerError(error, baseUrl) }]
    }
  }))
  return Object.fromEntries(entries)
}

export async function uploadAndPredictCV(file, { uploadCV, savedSession, baseUrl, onAssessed }) {
  const assessment = await uploadCV(file)
  const session = savedSession()
  if (assessment.status !== 'completed' || !session?.access_token ||
      !session?.candidate_id || assessment.candidate_id !== session.candidate_id) {
    throw new Error('A completed CV assessment and matching candidate session are required.')
  }
  onAssessed?.()
  const careerResults = await getAllCareerResults(baseUrl, session)
  return { candidateId: assessment.candidate_id, assessmentId: assessment.assessment_id, careerResults }
}
