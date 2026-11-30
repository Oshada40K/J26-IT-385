import { API_BASE_URL } from '../../api/client.js'
import { invalidate } from '../../api/resourceCache.js'
import { savedSession } from '../component01/skillApi.js'

async function request(path, options = {}) {
  let response
  try { response = await fetch(`${API_BASE_URL}/api/personality${path}`, options) }
  catch { throw new Error('Cannot reach the personality service. Check that the backend is running.') }
  const data = await response.json().catch(() => ({}))
  if (!response.ok) {
    const detail = typeof data.detail === 'string' ? data.detail : 'The personality analysis request failed.'
    const error = new Error(detail)
    error.status = response.status
    throw error
  }
  return data
}

// IPIP-50 Big Five questionnaire: statements in display order (attention checks included).
export function getQuestionnaire() {
  return request('/questionnaire')
}

// Questionnaire answers {itemId: 1..5} -> normalised trait levels (0-1) and validity warnings.
export function scoreQuestionnaire(responses) {
  return request('/questionnaire/score', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ responses }),
  })
}

// Situational judgement scenarios (the scoring key stays on the server).
export function getScenarios() {
  return request('/sjt')
}

// Chosen options {scenarioId: optionId} -> trait tendencies (0-1).
export function scoreScenarios(responses) {
  return request('/sjt/score', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ responses }),
  })
}

// Research participation: consent information, background questions, and whether collection is open.
export function getStudy() {
  return request('/study')
}

// Withdraw from the study: deletes everything saved under this study ID.
export function withdrawStudy(studyId) {
  return request(`/study/${encodeURIComponent(studyId)}`, { method: 'DELETE' })
}

// All completed parts -> fused profile + Personality Consistency Score (versioned JSON for Component 3).
// With `study` (only after consent), the backend also saves the answers anonymously for the research.
export async function assessProfile({ questionnaire, sjt, answers, study }) {
  // With a CV session (Skill assessment), the backend saves the result so Career prediction
  // (Component 03) uses this student's own soft skills instead of the sample profile.
  const token = savedSession()?.access_token
  const result = await request('/assess', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', ...(token ? { Authorization: `Bearer ${token}` } : {}) },
    body: JSON.stringify({ questionnaire, sjt, answers, study }),
  })
  if (result.saved_for_candidate) invalidate('c03')     // career results must be recalculated
  return result
}

// Behavioural text model: free-text answers -> P(high trait) for each Big Five trait.
export function analyseTextAnswers(answers) {
  return request('/text-traits', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ answers }),
  })
}