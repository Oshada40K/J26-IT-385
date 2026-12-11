// The student's choice after a CV upload: fill in Personality analysis (Component 2) or skip it.
// "fill"  -> Career prediction uses their own saved personality result once it exists.
// "skip"  -> Career prediction uses the CV only (soft skills from the standard sample profile, as before).
// Stored per CV candidate in this browser.
const key = candidateId => `careernova-personality-choice:${candidateId}`

export function personalityChoice(candidateId) {
  if (!candidateId) return null
  try { return localStorage.getItem(key(candidateId)) } catch { return null }
}

export function setPersonalityChoice(candidateId, choice) {
  if (!candidateId) return
  try { localStorage.setItem(key(candidateId), choice) } catch { /* not remembered */ }
}
