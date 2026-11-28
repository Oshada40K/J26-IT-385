export const ENDPOINTS = {
  bestJob: '/api/career/best-job',
  topJobs: '/api/career/top-jobs',
  explanation: '/api/career/explanation',
}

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

// Every eligible occupation ({ code, title }) for the "Why not X?" picker. Not candidate-specific.
export async function getOccupations(baseUrl) {
  const response = await fetch(`${baseUrl}/api/career/occupations`)
  if (!response.ok) throw new Error(`API error ${response.status}: ${await response.text()}`)
  return (await response.json()).occupations
}

async function fetchCareer(path, baseUrl, session, extra = {}) {
  const live = Boolean(session?.candidate_id && session?.access_token)
  const params = new URLSearchParams({ ...extra, ...(live ? { candidate_id: session.candidate_id } : {}) }).toString()
  const query = params ? `?${params}` : ''
  const headers = live ? { Authorization: `Bearer ${session.access_token}` } : {}
  const response = await fetch(`${baseUrl}${path}${query}`, { headers })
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
