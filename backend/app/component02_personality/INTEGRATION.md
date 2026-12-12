# Component 02 → Component 03: personality profile contract

`GET /api/personality/profile/{candidate_id}` with the candidate's Component 1 access token
(`Authorization: Bearer <token>`). It returns 404 until the student has saved a personality
assessment for their current CV.

```json
{
  "schema_version": "1.0",
  "candidate_id": "cand-123",
  "source": "component02_assessment",
  "soft_skills": [{"name": "Speaking", "level": 3.4, "evidence": "Estimated from Big Five traits (EXT, STA)"}],
  "traits": {"OPN": 0.62, "CON": 0.71, "EXT": 0.40, "AGR": 0.55, "NEU": 0.33},
  "assessment_sources": ["questionnaire", "situational_judgement", "text"],
  "generated_at": "2026-11-30T12:00:00+00:00",
  "mapping_version": "big5_to_onet_soft_skills_v1",
  "fusion_version": "0.2-draft",
  "scale": "Percentile vs a reference sample for the questionnaire and text ...",

  "consistency": {
    "score": 0.78,
    "band": "High",
    "meaning": "Your answers, choices and writing mostly agree.",
    "flagged_traits": ["CON"],
    "flag_threshold": 0.35,
    "per_trait": {
      "CON": {"questionnaire": 0.85, "behavioural": 0.42, "divergence": 0.43,
              "flagged": true, "direction": "self-report higher"}
    }
  }
}
```

## What the new fields mean

| Field | Meaning |
|---|---|
| `consistency.score` | Personality Consistency Score, 0–1. How closely the student's self-report (questionnaire) agrees with their behaviour (scenarios and writing). 1 = full agreement. |
| `consistency.band` | `High` (≥ 0.75), `Moderate` (≥ 0.55) or `Low`. Thresholds are in `config/fusion.json`. |
| `consistency.flagged_traits` | Traits where self-report and behaviour differ by at least `flag_threshold`. |
| `consistency.per_trait` | Per trait: both estimates, their difference, and which one is higher. |
| `consistency` = `null` | No behavioural source (questionnaire only), so there is no consistency check. Treat the profile as unverified self-report. |

All trait numbers are 0–1. Questionnaire and writing are percentiles against a reference sample,
so they can be compared; see `scale`.

## Suggested use in Component 03 (proposal §4.1)

The proposal says a low-consistency profile should not count as much as a high-consistency one.
One simple option, for Component 03 to decide:

```
personality_weight = consistency.score      if consistency is not null
                   = 0.5 (or another agreed default)   if consistency is null
```

For example, blend the student's own soft-skill levels towards a neutral level by
`personality_weight`, and mention flagged traits in the explanation
("your self-description and your scenario answers differ on Conscientiousness").

Adding these fields does not change any existing field, so current Component 03 code keeps working.
