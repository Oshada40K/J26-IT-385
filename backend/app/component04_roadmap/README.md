# Component 04 – Learning Roadmap & Skill Gap Analyzer

Owner: Dewmi. Frontend: `frontend/src/pages/component04/`. Route: `/component04`.

## Flow

1. **C1** extracts skills and evidence levels (0–5) from the student's CV.
2. **C3** recommends careers. **The target career is decided by the system on the server from C3's recommendation for the signed-in student** (see [Target career from Component 03](#target-career-from-component-03)); the student sees it read-only with C3's top five and cannot choose another career.
3. **C4 assessment form** collects confidence ratings for 10–15 career skills, learning methods, weekly hours, projects, certifications and internships.
4. **C4 analysis** (`GET /api/roadmap/analysis/{assessment_id}`) is recomputed on every request from the **latest** C1 CV assessment and the stored form, so the roadmap changes when the CV is re-uploaded or the assessment is updated.
5. **C4 learning coach** (`/api/roadmap/learning/...`) teaches the roadmap skills: placement per skill (with a diagnostic when evidence lets the student skip basics or a skill is only claimed), adapted lessons, quizzes, feedback and an adaptive decision. Mastered stages feed back into step 4 as capped C4 evidence, so the roadmap and readiness regenerate.

## Files

| File | Purpose |
|---|---|
| `c4_engine.py` | Engine shared with the training notebook. Feature code unchanged; severity, status/message and verify steps added. |
| `analysis.py` | Student-facing analysis built on the engine and trained models (the five features below). |
| `cv_skill_map.py` | Reviewed decisions for Component 01 skills that are not C4 catalogue names (see [CV skills that are not catalogue names](#cv-skills-that-are-not-catalogue-names)). |
| `c3_link.py` | Read-only link to Component 03: calls C03's public `service.recommend` for the signed-in candidate and stores a `c3_snapshot`. |
| `service.py` | Skill selection for the form, C1 integration (read-only), saving assessments. |
| `repository.py` | Component-local SQLite store (`backend/.data/component04.sqlite3`, override with `C4_DATABASE_PATH`). |
| `router.py` | API under `/api/roadmap`. |
| `tutor.py` | Adaptive tutor rules (pure functions): placement, topic states, next activity, grading, decisions, lesson composition. |
| `learning.py` | Tutor service: ownership checks, plan, activities, attempts, roadmap regeneration and history. |
| `curriculum/` | Curated lessons for 22 skills (SK001 Programming Fundamentals, SK002 Python, SK008 OOP, SK009 DSA, SK010 SQL, SK014 Git, SK017 HTML and CSS, SK004 JavaScript, SK003 Java; batch 2: SK015 Linux, SK026 Networking Fundamentals, SK027 Cloud Computing Fundamentals; batch 3: SK030 Docker, SK021 REST API Design, SK028 AWS; batch 4: SK018 React, SK032 CI/CD, SK047 ETL and Data Pipelines; batch 5: SK005 TypeScript, SK031 Kubernetes, SK022 Spring Boot, SK033 Terraform): 120 topics, 600 questions, 360 exercises, validated at load. |
| `evidence_check.py` | Simple checks for optional proof right after upload (GitHub REST API; certificate link format and file type). |
| `certificate_check.py` | The system's certificate check: how a certificate counts (applied on read), the questions, grading, assigned lessons and the retry lock. |
| `lesson_provider.py` | Optional AI lesson generation (server-side key only); output must pass the same validation. |
| `trained_models/` | `A_gap.joblib`, `A_severity.joblib`, `C_readiness.joblib`, `D_forecast.joblib`, `c4_config.json`. |
| `inputs/` | O*NET requirements, skills catalogue, prerequisites, learning resources. |

## Target career from Component 03

The target career is **not** chosen by the student. On every career-dependent request the server calls Component 03 for the signed-in CV candidate and applies one rule. The learning path for that career still adapts to the student (CV level, quick checks, quiz results, learning style); that logic is unchanged.

- **How C03 is called.** `c3_link._call_c03` awaits C03's public `app.component03_career.service.recommend(request, candidate_id)` (read-only; C03 is not changed). `candidate_id` is always the owner of the Bearer token (`router._candidate`), and C03 forwards the same token to C01 `/api/component01/skills/{candidate_id}/details`. C04 refuses before calling C03 when there is no token (401) or no completed C01 CV assessment (409), so C03's sample-data path (`candidate_id=None`) is never used. The whole call is limited to `C3_TIMEOUT_SECONDS = 30` (C03's own upstream fetches time out after 10 s). The C04 handlers are `async` and await C03 on the event loop, so C03's loopback HTTP calls work with a single uvicorn worker.
- **Rule** (`c4_engine.C3_CAREER_RULE`, one pure function `select_career_from_c3`, also used by `student_from_json`):
  - `top5_supported` (default): the highest-ranked C3 job whose O*NET code C4 supports. If C3's #1 is outside C4, the next supported job is used and the fallback is recorded.
  - `strict_top1`: only C3's #1; if C4 does not support it there is no roadmap.
  Jobs are matched by `onet_soc_code`, then `onet_code`, then the normalised title (the training notebook's `c3_json` has titles only and gives the same result as before).
- **Errors** (clear messages, never a fallback to a manual choice): 401 not signed in, 409 no CV assessment yet, 422 no supported career under the rule, 503 C03 unavailable, 504 C03 timed out. A `career_id`/`career_name` in a request body that differs from C03's career is rejected with 409, never silently switched; an unknown one is 404.
- **Snapshot.** Each new assessment stores `career_source = "c3"` and `c3_snapshot` (column `c3_snapshot_json`): `onet_version, model_type, retrieved_at, rule, jobs` (all five: `rank, onet_soc_code, job_title, score`), `selected_rank, selected_career_id, top1_supported, fallback_used, fallback_reason`. The analysis converts it to the engine's `c3_json` shape only when calling `student_from_json`, so C3's warnings (e.g. C3's #1 is outside C4) reach the results, plus the new fields `career_source` and `c3_recommendation`. The analysis uses the stored snapshot and never calls C03, so a roadmap does not change on its own.
- **Legacy assessments** (saved before this change) have no snapshot and are reported as `career_source = "student_selected_legacy"`. They still load and analyse; they are never rewritten. The UI asks the student to generate a roadmap for their recommended career.
- **Endpoints:** `GET /api/roadmap/assessment/recommended-career` (the selected career, its C3 rank and score, C3's #1, the five jobs with `supported`/`selected`, fallback and rule) and `GET /api/roadmap/assessment/{id}/career-check` (`{changed, legacy, saved, current, message}`; read-only, so the UI can offer to regenerate after a new CV).

**Limits of the C3 link.** C3 ranks 889 O*NET 30.0 occupations and C4 covers 32 IT careers; 27 overlap by code (identical titles). C3 can recommend careers C4 cannot build (anything outside those 27). Five C4 careers can never be recommended by C3 because they are not in C3's catalogue: 15-1255.00 Web and Digital Interface Designers, 15-1299.04 Penetration Testers, 15-1299.06 Digital Forensics Analysts, 15-1299.07 Blockchain Engineers, 15-2051.00 Data Scientists. C3's soft-skill input is Component 02's fixed sample profile (`/api/personality/profile`), so C3's ranking (and therefore the C4 career) reflects the student's CV only. C3's scores are prototype match scores, not suitability probabilities. C3 calls the backend over HTTP at `CAREER_UPSTREAM_BASE_URL` (default `http://127.0.0.1:$PORT`, port 8000), which must point at the running server.

## CV skills that are not catalogue names

Component 01 outputs names from its own vocabulary (`component01_skill/data/technical_skills.json`, 67 names). 42 match the C4 catalogue by name or by `c4_engine.ALIASES`; the other 25 have one reviewed decision each in `cv_skill_map.py`. **Key principle: a mapping never hides a real skill gap.** All rules live in `C4Analyzer` (`map_skill`, `student_from_json`, `cv_skill_levels`); `c4_engine.py` is unchanged, so the training notebook's code and the models' inputs are the same (no retraining).

| CV skill (C1) | Decision | Catalogue skill | Reason |
|---|---|---|---|
| Express.js | full | SK020 Node.js | Express code is server-side Node.js code. |
| REST APIs | full | SK021 REST API Design | Implementing REST endpoints is the skill (plural of the existing `rest api` alias). |
| Responsive design | full | SK017 HTML and CSS | Responsive layouts are built with CSS (media queries, flexbox, grid). |
| Next.js | full | SK018 React | Next.js is a React framework: every page is a React component. |
| Pytest, Jest | full | SK051 Test Automation | Unit-test automation frameworks, like JUnit (O*NET Test Automation example). |
| Cypress, Playwright | full | SK051 Test Automation | Browser test automation, the same category as Selenium (not Selenium itself). |
| Manual testing, Regression testing, Test case design | full | SK050 Software Testing Fundamentals | Core parts of software testing fundamentals. |
| Go, Ruby, Swift, Rust, Dart | language | SK001 Programming Fundamentals | Programming languages; they feed the existing language rule (O*NET lists Go, Ruby, Swift under SK001). |
| Postman | partial | SK021 REST API Design | Calls and tests APIs; does not show you can design them. |
| GraphQL | partial | SK021 REST API Design | API design, but a different style from REST. |
| Vue | partial | SK004 JavaScript | A framework level does not prove the language level. |
| Flask, FastAPI | partial | SK002 Python | A framework level does not prove the language level. |
| VS Code, Redis, Firebase, Flutter | none | – | No honest catalogue skill; listed as "not covered". |

Rule of thumb: a framework built on a catalogue runtime or library is **full**; a framework mapped back to a general language, or a tool that only touches the skill, is **partial**.

- **Matching.** Exact name, then `ALIASES`, then this table, then fuzzy matching. The table ignores case, spaces, dots, hyphens and underscores (`Express.js` = `ExpressJS` = `express js`). No table spelling matched anything before, so existing results do not change.
- **Rule 1 – direct evidence wins (full).** A mapped level counts only when the CV has **no direct entry** for that catalogue skill (exact name, alias or fuzzy match). With a direct entry, its level is used even if a mapped skill is higher; with several mapped skills and no direct entry, the highest counts. Examples: HTML 2 + CSS 2 + Responsive design 3 → HTML and CSS 2; Responsive design 3 only → 3; React 2 + Next.js 4 → React 2; Manual testing 2 + Regression testing 3 → SK050 3. A counted full match behaves like a CV entry everywhere: level, gap, severity, Confidence Analysis ("Claimed – not verified" clears only at CV level 2+), priority, readiness, the form's "In your CV" and the proof check (`service.cv_levels`, through `C4Analyzer.cv_skill_levels`).
- **Language.** SK001 = highest programming-language level (catalogue languages and these), low evidence strength, only when the CV does not list Programming Fundamentals itself (the existing rule).
- **Partial = supporting only.** It never sets a level, never closes a gap or a claim, is not "In your CV" and never verifies a proof; every number is identical to the same CV without it. A capped level was not used: any cap would be an untested number, a cap of 2/5 would clear "Claimed – not verified", and even 1/5 changes model A's inputs.
- **Output (additive).** `skill_gaps.skills[].matched_from` (counted full matches), `skill_gaps.skills[].related_in_cv`, `inputs.cv_skills_related`; `skill_mapping[].method` can be `mapped` (with `counted`), `language` or `related` (with `related_skill_id`).
- **UI.** Skill Gap Overview Details: "Evidence source: CV (medium) · from Express.js" and "Related in CV: Postman (not counted)". The results header's unused-skills toggle: "Related, not counted: Postman (REST API Design)." next to the "not covered" line.
- **Guard test.** `test_cv_skill_map.test_c1_vocabulary_has_a_decision` reads C1's vocabulary (read-only). It passes when every C1 skill is matched or has a decision, and **skips** (never fails) naming any new C1 skill without one.

## Methods

**1. Confidence-aware gap analysis.** CV proficiency = C1 level / 5. `distance = max(required − proficiency, 0)`; severity uses CV evidence only (`c4_engine.cv_severity`): `none` if distance ≤ 0.05, `critical` if distance × (0.5 + 0.5 × importance) ≥ 0.25, otherwise `moderate`. A distance > 0.05 is always a gap, whatever the model or the self-rating says. A skill rated 4–5/5 with CV level 0–1/5 is **unverified** ("Claimed – not verified"); its roadmap step is "verify claimed skill" (10 hours, project and certification resources first). When evidence meets the level but the trained gap model (`A_gap`) still flags the skill, it is marked **review**. Each skill has a `status` and a plain-English `message` (the engine's `skill_gap_report` uses `unverified | gap | ok`). The readiness model's coverage inputs keep their trained 90% rule, so they are labelled "within 90% of the needed level".

**2. Prioritisation.** `priority = Σ weight × factor`, weights learned in the notebook (`c4_config.json` "B", sum to 1):

| Factor | Definition | Weight |
|---|---|---|
| Proficiency gap | (required − proficiency) / required, capped at 1 | 0.0712 |
| Labour-market demand | mean of O*NET 31.0 Hot Technology and In Demand flags for the career/skill | 0.0985 |
| Prerequisite dependency | share of the other gap skills that need this skill | 0.3159 |
| Career relevance | O*NET-derived importance | 0.1689 |
| Low self-confidence | 1 − normalised rating (1 = not studied, 0.5 = not rated) | 0.3455 |

**3. Level-matched resources.** `learning_resources.csv` (roadmap.sh and the Coursera Kaggle dataset). Resources **below the student's entry stage are excluded** (an Intermediate student never gets Beginner resources). The rest are ranked in this order: verify types first for claimed skills (project, certification) → entry stage, then the next stage up → the student's learning methods → learner-profile type order → free → rating (4.0 if missing); at most two of one type, three in total. If nothing exists at or above the entry stage, no lower-level resource is returned; the step gets `resource_note` = "No <level> resource in the dataset for <skill>; use the practical project" (only 18 of 85 skills have Advanced resources).

**4. Adaptive roadmap.** `make_roadmap` (unchanged) chooses the skills (gap/review skills and missing prerequisites with proficiency < 0.5), their prerequisite order and hours = max(4, distance × 40/60/80 by the skill's catalogue level), or 10 h to verify a claimed skill. `C4Analyzer._roadmap` then places each step for **this student** (see 6) and groups the steps by entry stage, Beginner → Intermediate → Advanced, keeping `make_roadmap`'s order inside each group. A prerequisite is pulled forward into the earliest group of the skills that build on it, so prerequisites always come first (`placement_reason` says so). Steps are renumbered and weeks are recomputed from the student's weekly hours. Each step has level-matched activities (`STAGE_ACTIVITIES[entry_stage]`; the verify and review paths keep their own activities), a practical project, resources and measurable milestones (target C1 level, project, confidence ≥ 4).

**5. Readiness score.** `score = intercept + Σ coefficient × value` from the trained linear model (`C_readiness`), limited to 0–100 and shown term by term. Academic year is not collected, so its training mean is used.

**6. Adaptive learner model** (`analysis.py`; `c4_engine.py` is unchanged).

*Per-skill placement* (`C4Analyzer.entry_level`) uses the student's own evidence only: `E = round(current_proficiency × 5)`, where proficiency is the CV level or usable proof, as in 1.

| Evidence level E | Entry stage | Required level → target level `ceil((required − 0.05) × 5)` | Target stage |
|---|---|---|---|
| 0–1 | Beginner | ≤ 2 | Beginner |
| 2–3 | Intermediate | 3 | Intermediate |
| 4–5 | Advanced | ≥ 4 | Advanced |

If the target stage is below the entry stage, the entry stage is used. Stages below the entry stage are listed in `skipped_stages`. **Self-ratings are never read for placement**, so a 5/5 rating with CV level 0 still starts at Beginner; claimed (unverified) skills keep the "verify claimed skill" path. If E ≥ 2 and the self-rating is ≤ 2, a short refresher activity is added first (`refresher: true`); hours are unchanged.

New step fields: `entry_stage`, `target_stage`, `skipped_stages`, `placement_reason` (plain English, for example "You start at Intermediate because your CV shows level 3/5. Beginner lessons are skipped. Your target is Advanced (level 4/5)."), `skill_level` (catalogue level), `refresher`, `project_level` and `resource_note`. The existing `stage` field is now the roadmap group the step is shown in (its entry stage, or an earlier one if a prerequisite was pulled forward).

*Learner profile* (`C4Analyzer.learner_profile`, returned as `learner_profile` in the analysis and in `roadmap`). Points (maximum 7):

| Input | Points |
|---|---|
| `weighted_proficiency_ratio` (importance-weighted CV proficiency) | ≥ 0.6 → 2, ≥ 0.3 → 1, else 0 |
| `coverage_ratio` (required skills within 90% of the needed level) | ≥ 0.5 → 1 |
| `num_projects` | ≥ 3 → 2, 1–2 → 1 |
| `num_internships` | ≥ 1 → 1 |
| `num_certifications` | ≥ 1 → 1 |

Level: **Novice** 0–2, **Developing** 3–4, **Experienced** 5–7. `reasons` lists each input with its points. The profile is used for three things:
- (a) Resource-type order after the student's own learning methods: Novice course → video → documentation → project → certification; Developing course → project → video → documentation → certification; Experienced project → documentation → certification → course → video.
- (b) Project difficulty, set from the entry stage: Beginner = guided exercise, Intermediate = small end-to-end project, Advanced = realistic capstone. Experienced learners get one stage harder, never above the target stage. Novice learners get an extra "work in small steps, ask for review" line.
- (c) A `pace_note`.

It never changes a skill's entry stage.

## Claimed skills and optional proof

- The roadmap is always generated immediately from CV evidence + the C4 form; proof is optional and never awaited.
- Unverified (claimed) skills get `priority x 0.6` (`UNVERIFIED_PRIORITY_FACTOR`) and are re-ranked, so real gaps come first.
- `potential_score` re-runs the same readiness model with each claimed skill at `min(confidence, required level)`;
  it and `potential_skills` appear only when at least 1 point above `score`.

**Endpoints** (C4 is mounted at `/api/roadmap` in the shared `main.py`):

| Method | Path | Notes |
|---|---|---|
| POST | `/api/roadmap/evidence` | multipart/form-data (or JSON): `candidate_id`, `skill_id`, `proof_type` = github \| certificate_link \| certificate_file, `url` or `file` (PDF/PNG/JPG, max 5 MB), `description`, `resource_id` (optional, certificates only: the dataset course or certification it is from; a course for another skill, an excluded or unknown id: 400). Returns the evidence + regenerated `analysis`. |
| GET | `/api/roadmap/certificate-courses/{skill_id}` | The courses and certifications a certificate for this skill can be linked to, and whether the skill has a certificate check. |
| GET | `/api/roadmap/evidence/{evidence_id}/certificate-check` | The certificate check's questions (never the answers). Own certificate only (401/403/404); GitHub proof: 400; already decided, no check for the skill, or locked after a failed check: 409 with the reason. |
| POST | `/api/roadmap/evidence/{evidence_id}/certificate-check` | `{"answers": {question_id: option index}}`. Returns the certificate, `check_result` (passed, score, what changed and what did not, assigned lessons; never the answers) and the regenerated `analysis`. |
| GET | `/api/roadmap/evidence/{candidate_id}` | The student's evidence (own candidate only). |
| DELETE | `/api/roadmap/evidence/{evidence_id}` | Removes own evidence (and its file); returns the regenerated `analysis`. |
| POST | `/api/roadmap/evidence/{evidence_id}/recheck` | "Check again" for own GitHub links (e.g. GitHub was unreachable). Certificates (links and files): 400, they take the certificate check instead; already decided (verified or reviewed): 409. Returns the evidence + `analysis`. |
| POST | `/api/roadmap/evidence/{evidence_id}/review` | Reviewer decision `{"decision": "approve" \| "reject", "level": 1-3, "note": "..."}`. **403 unless `C4_ALLOW_REVIEW=1`.** There is no reviewer login yet, so keep it off outside local testing. Approve: `provisional` at `level` (default and max 3/5); reject: adds nothing. |

Invalid input returns **400** with a clear message (`errors.EvidenceError`). Files are stored in the private folder
`backend/.data/component04_evidence/` (override `C4_EVIDENCE_DIR`), named by evidence ID; the path is never returned.

Each evidence item has `status_reason` (one sentence: why it has this status), `check_details` (a list of
`{check, result: passed | failed | not_checked, detail}`), and `can_recheck`. Older rows whose `check_details` was a
plain string are returned as a one-item list.

**Simple checks** (`evidence_check.py`, run right after upload and on "Check again"):

| Proof | Check | Result |
|---|---|---|
| github | Link cleaned to `https://github.com/<owner>/<repo>` (removes `.git`, trailing `/`, `/tree/...`, `/blob/...`, query). GitHub REST API (`GITHUB_TOKEN` optional but recommended: 60 calls/hour without it; 5 s timeout, follows redirects for renamed repos): **1.** exists and not empty; **2.** ownership: the owner is one of the student's GitHub usernames from the latest C1 assessment (`external_profiles`), or one of them is in the contributors list (a fork alone does not count); **3.** skill usage (`SKILL_RULES`): languages, name/description/topics, README, file names (e.g. `serverless.yml`, `.aws/`), and up to 3 dependency files (e.g. `boto3`, `aws-sdk` in `requirements.txt` / `package.json`). | all pass: `provisional` 3/5; not found / empty / not the student's / no skill signs: `rejected` + reason; no GitHub username in C1: `pending` ("add your GitHub username in Component 01, then Check again"); network error / rate limit: `pending` ("Could not reach GitHub, try again.") |
| certificate_link | URL is never fetched. The domain is compared with `TRUSTED_CERTIFICATE_DOMAINS` as information only ("Known certificate site", `not_checked`): a site name does not prove a certificate | "Uploaded, not verified": counts nothing until the certificate check (below) |
| certificate_file | file type and size only; the file is never read | "Uploaded, not verified": counts nothing until the certificate check (below) |

**In the analysis:** proficiency = max(CV level, best usable proof level) / 5. Usable: provisional GitHub proof (capped at
`PROVISIONAL_LEVEL_LINK` = 3), a certificate that passed the certificate check or was approved by a reviewer (at most
3/5), verified (level from Component 01). Rejected proof, pending proof and unchecked certificates add nothing. Each
skill has `evidence_status`, `evidence_source` (`CV` / `GitHub (provisional)` / `Certificate (certificate check passed)` /
`Certificate (reviewer approved)` / `Component 01 (verified)`), `evidence_level` and `evidence_detail` (the evidence's
reason). Provisional proof therefore also raises the readiness score.

### Certificates: the system's certificate check

C4 cannot verify a certificate: no issuer adapters exist, links are never opened, files are never read, and no name on
a certificate is compared with the student. So **every certificate, link or file, is "Uploaded, not verified"** and
counts nothing on its own. It counts only when one of these happens (`certificate_check.py`):

| Path | Counts as | Notes |
|---|---|---|
| The student passes the **certificate check** | min(stage level, 3)/5: Beginner 2, Intermediate 3, Advanced 3 (capped like tutor evidence, `tutor_level_cap`) | The status stays "Uploaded, not verified": the check shows the student knows the topics, not that the certificate is real |
| A reviewer approves it (`C4_ALLOW_REVIEW=1`) | at most 3/5 | unchanged; also works without the check, and for skills with no check |
| Component 01 verifies it, or the updated CV shows the skill (`sync_evidence`) | the CV / Component 01 level | unchanged |

**The check.** The diagnostic questions of the curated lessons (`curriculum/`) for every topic from Beginner up to the
check's stage, never AI-generated questions. The stage is the linked course's stage (`resource_id`, chosen from the
skill's courses and certifications in `learning_resources.csv`), or Beginner when no course is linked, so a certificate
without a linked course counts at most 2/5. Pass mark: the tutor's `diagnostic_pass` (80%). The answers are never
returned, before or after the check; the result lists only which questions and ideas were missed. A passed check
also marks its fully correct topics as mastered (source `certificate`); a topic with a wrong answer gets a revision
lesson. Levels are combined by maximum, never added (certificate, lessons, CV).

**Retry rule (no unlimited guessing).** After a failed check the system assigns the lessons for every topic with a
wrong answer: topics not yet mastered become `needs_revision` (source `certificate`, step-by-step version), and topics
already mastered stay mastered (a failed check never lowers what lessons showed). The check unlocks again only when
each assigned topic's quiz has been passed after the failure (state mastered, source quiz, more quiz attempts than at
the failure). The lock is stored on the server per student and skill (`c4_certificate_locks`), so uploading another
certificate or deleting this one does not reset it. A second attempt before that is refused with 409 and a message
naming the lessons to finish.

**Skills without a check.** Only the 22 curated skills have question banks: Programming Fundamentals, Python, SQL, Git,
OOP, DSA, HTML and CSS, JavaScript, Java, Linux, Networking Fundamentals, Cloud Computing Fundamentals, Docker, REST API
Design, AWS, React, CI/CD, ETL and Data Pipelines, TypeScript, Kubernetes, Spring Boot and Terraform. For the other 63 of the 85 skills (Angular,
for example) the certificate is shown as "No check available yet for this skill", counts 0, and the reason says: "There is no check for Angular in C4 yet,
so this certificate does not count on its own. It still counts when a reviewer approves it, or when your updated CV in
Component 01 shows the skill." followed by a suggestion to add GitHub proof.

**Old certificate rows.** The rule is applied when evidence is read (`_usable_level`, `evidence_summary`,
`public_evidence`), so rows saved before it keep their stored `status`, `provisional_level` and `status_reason`
(returned as `stored_status`); nothing is rewritten or deleted, and the change is reversible. They are shown with a
reason explaining that they used to count (a file 2/5, a known-site link 3/5) and now need the check. A certificate
saved under the rule has `check_rule = certificate_check` and its `check_stage`.

**Behaviour changes (commit 4), for the documentation:**

| | Before | After |
|---|---|---|
| Certificate file | "pending", counts **2/5 immediately** | "Uploaded, not verified", counts **0** until the certificate check is passed |
| Link on a known (trusted) site | "provisional", counts **3/5 immediately**; the page was never opened | "Uploaded, not verified", counts **0** until the check is passed; the site match is shown as information only |
| Link on another site | "pending", counts 0 (waits for a reviewer) | the same as any link: "Uploaded, not verified", then the check |
| Check passed | – | counts min(stage level, 3)/5: 2/5 without a linked course, 3/5 with an Intermediate or Advanced course |
| Check failed | – | counts 0; the missed topics' lessons are assigned; the check is locked until their quizzes are passed |
| Skill without a question bank | as above | "No check available yet for this skill", counts 0, with the reason text above |
| Certificate linked to another skill's course | not possible (no course link) | refused with 400 ("This course is for X, not Y"), gives nothing |
| "Check again" on a certificate link | re-ran the domain check | not offered (400): certificates take the certificate check |
| Reviewer approval (`C4_ALLOW_REVIEW=1`) | provisional, at most 3/5 | unchanged |
| Component 01 verification / CV sync | verified at the CV level | unchanged |
| GitHub proof | – | unchanged |

**Limitations.** Each stage has only 2–4 questions (2 per topic, all single choice; for example Java Beginner has 4,
so passing needs 4/4; OOP Beginner has 2), so the check is a small sample of the topics, and the same questions come
back on a retry; the retry lock, the hidden answers and the assigned lessons reduce guessing but do not remove it.
Passing the check shows knowledge of the topics, not that the student earned the certificate. Assigned lessons can
only be opened while the skill is in the student's roadmap.

**Component 01 (main verifier):**
- `service.send_to_component01(evidence)` POSTs the evidence metadata to `C1_EVIDENCE_ENDPOINT` when that env var
  is set; a reply `{"level": 0-5}` marks it `verified` at that level. Not set: skipped silently. **TODO:** agree the
  contract with the Component 01 owner.
- **TODO:** Component 01 should call `service.on_c1_assessment_updated(candidate_id)` after
  `repository.save_assessment(...)` in `component01_skill/services/profile_service.py`. Until then the same check
  runs before every C4 analysis (pending/provisional proof becomes verified when the CV level rises).

## Adaptive learning coach

**Endpoints** (new; no existing endpoint or field was renamed). All need the C1 Bearer token and return 403 for another student's assessment.

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/roadmap/learning/{assessment_id}` | Plan: per-skill placement, topic states, progress, next activity, events, rules |
| GET | `/api/roadmap/learning/{assessment_id}/activity?skill_id=&kind=lesson\|diagnostic&topic_id=&scope=` | Lesson (version and delivery decided by the system; a `mode` parameter is refused with 422), or diagnostic questions (never with answers) |
| POST | `/api/roadmap/learning/{assessment_id}/attempts` | `{skill_id, kind: quiz\|diagnostic\|practical, topic_id, scope, answers}` → graded feedback, decision, roadmap update, new plan and analysis |
| POST | `/api/roadmap/learning/{assessment_id}/exercises/check` | `{skill_id, topic_id, exercise_id, answer, reveal}` → practice exercise checked on the server: "Correct!" with explanation and answer, or "Not quite" only; `reveal: true` shows the answer. Practice only |
| GET | `/api/roadmap/learning/{assessment_id}/history` | Saved attempts (quizzes, diagnostics, self-checks), practice exercise attempts with a summary, and roadmap-change events |
| POST | `/api/roadmap/learning/{assessment_id}/generate/{skill_id}` | Optional AI lessons for a skill without curated lessons (503 when not configured) |

**Decision rules** (`tutor.DEFAULT_RULES`, override with the `C4_TUTOR_RULES` JSON environment variable). These are starting settings, not validated values.

| Situation | Decision |
|---|---|
| Evidence places the student above Beginner | Checkpoint diagnostic on the skipped topics first; pass (≥ 80 %) → continue at that stage; fail → start from the weakest stage |
| Skill rated 4–5/5 with CV level 0–1 ("claimed") | Claim-check diagnostic before teaching (confidence is never proof) |
| Quiz ≥ 80 % | Topic mastered → advance |
| Quiz 50–79 % | Targeted practice: lesson re-opens in *focused* mode with the missed ideas first |
| Quiz < 50 % | Re-teach in *foundation* (step-by-step) mode |
| Same idea missed in 2 attempts | Repeated mistake → foundation mode |
| 2 low attempts on a topic with a prerequisite | Go back: prerequisite marked *needs revision*, opens in *foundation* mode |
| Checkpoint or claim check failed | Its weak topics are marked *needs revision* and open in *foundation* mode |
| "I know this – test me" passed | Topic skipped as mastered |
| All topics of a stage mastered | Demonstrated level (Beginner 2, Intermediate 3, Advanced 4) capped at 3/5 → merged as provisional evidence "C4 lessons and quizzes" only when higher than the CV/proof level → roadmap and readiness regenerate (existing analysis, weights unchanged) |

Each decision's lesson version (`next_mode`) is stored with the topic's progress and applied when the topic opens next, so the stored decision is the single source of truth (`tutor.lesson_mode`; rows saved before this column existed fall back to the same rule recomputed from the saved score). Without a pending decision, the learner profile chooses: Novice on a Beginner topic → foundation, Experienced → challenge, otherwise standard. The student cannot request a version.

What each version really changes (`tutor.compose_lesson`; no version deletes a section):

| Version | Changes |
|---|---|
| foundation | The ideas you missed come first (when a quiz recorded any); "Common mistakes" moves to just before the first practice part; exercises are ordered predict_output, find_bug, order_steps, fill_blank (choosing an answer before writing one) |
| focused | The ideas you missed come first |
| challenge | "Explain from zero", the visual and the common mistakes are folded (the mistakes stay open when a quiz recorded missed ideas); a harder challenge task is added |
| standard | The normal lecture-notes layout |

### How the system decides lesson delivery

The student adapts to the roadmap; the system decides how each lesson is delivered. `delivery.choose_delivery` is a **rule-based, explainable delivery policy**, not a learned model: every number below is an author-assigned teaching decision (reviewed by the C4 author; review by a lecturer is planned), and every decision is shown to the student with its reasons. For each lesson the system scores five delivery formats and orders them:

> score(format) = topic fit (0–3) + result signal (0–2) + level signal (0–1) + preference (0 or 1)

The first format (the lead, marked "Start here") is where the lesson starts after the core explanation. "How it works" always comes before every format, and nothing is hidden: every format that exists for the topic stays in the lesson; only the order changes.

**Topic fit.** Every curated topic has an author-assigned `delivery_type` (validated at load): 56 syntax, 19 procedure, 3 layout, 42 concept. AI-generated topics fall back on the worked example's language (python/javascript/jsx/typescript/java/sql → syntax, bash/shell → procedure, html/css → layout, other → concept).

| delivery_type | video | worked_example | interactive | reading | hands_on | course | guided_walkthrough | study_with_others | Teaching reason |
|---|---|---|---|---|---|---|---|---|---|
| syntax | 1 | 2 | **3** | 1 | 1 | 1 | 2 | 1 | Code rules are learned by trying code with instant feedback |
| procedure | 1 | **3** | 1 | 1 | 2 | 1 | 2 | 1 | A step-by-step walkthrough, then doing it for real |
| layout | **3** | 2 | 1 | 1 | 2 | 1 | 1 | 1 | The visual result has to be seen; building a page comes next |
| concept | **3** | 2 | 1 | 2 | 0 | 1 | 1 | 2 | An idea is understood by seeing it explained, then reading more |

The three newer columns: an online course covers far more than one topic, so it supports a lesson but never fits one topic best (1); the guided walkthrough suits code and procedures, where predicting each next step builds the model of what happens (2), less so layout and ideas (1); studying with others suits ideas, because explaining an idea to someone deepens understanding (2), and is useful but weaker for the rest (1).

**Result signal** (from the stored adaptive decision): a focused revision (quiz 50–80 %) gives +2 to interactive. A re-teach (quiz below 50 %, repeated mistakes, a prerequisite revisit or a failed check) leads with the best-scoring format that was *not* the lead when the topic was failed (`avoid_lead`, fixed at that moment, so reopening never flips it back).

**Level signal:** a Novice learner profile or a Beginner entry stage for the skill gives +1 to worked_example; an Experienced profile gives +1 to hands_on.

**Preference:** +1 to each format the student said they prefer, never more than +1 per format. Every learning method of the form maps to a format except "other":

| Learning method | Lesson format |
|---|---|
| Video tutorials | video (the curated video) |
| Reading documentation and books | reading (dataset documentation, when the extra-content rule adds it) |
| Interactive coding exercises | interactive (the topic's exercises) |
| Hands-on projects | hands_on (the practical task) |
| Online courses | course: one course from `learning_resources.csv` for the skill, at the topic's stage (at or below it on a re-teach); when none matches, a student who chose online courses is told "No course at this level in the dataset." |
| Instructor-led classes | guided_walkthrough: an *instructor-style* walkthrough generated from the topic's worked example (no instructor is involved), one step at a time with a "What happens next?" check before each step (the options are the steps not yet shown; checked on the server; practice only, never mastery or evidence) |
| Group learning | study_with_others: two discussion questions (the topic's last key idea, its first common mistake) and a pair task (one writes the practice task, the other reviews it with the common mistakes). The system does not connect students |
| Other | no format: the note is shown as "Your note '…' was recorded." and never parsed, so it cannot change the delivery |

**Ties** follow a fixed order: worked_example, video, interactive, guided_walkthrough, reading, study_with_others, course, hands_on (a complete example first, then seeing it, trying it, stepping through it, reading more, discussing it, a whole course, and building). When the walkthrough leads a re-teach, the reason text says it is the same worked example, taught step by step with checks.

**Lesson length:** the system opens its top 3 formats and folds the rest (folded, never removed); the reason text says which are folded.

**Preference guard:** the preference may change the lead only to a format whose topic fit is at most 1 below the lead the system would choose without it. So the preference can break a tie, but it never beats the topic or the quiz results. Example: on a layout topic after a focused quiz, interactive reaches 1 + 2 + 1 = 4 against the video's 3, but its topic fit is 2 lower, so the video still leads and the lesson says so.

**Extra content** (`delivery.extra_content_rule`; the checkbox never adds it): a re-teach gets a second explanation ("Read more") from a dataset document **at or below** the topic's stage; a concept topic gets a document at its stage, or, only when none exists there, the closest one above, and the reason says so. A dataset video is added only to topics without a curated video (today only AI-generated topics): on a re-teach (at or below the stage) or for layout and concept topics. Whatever is added is also listed in "More resources". The dataset has documents only at Beginner (Intermediate for SK009, none for SK001), so extra reading appears for few topics.

**Reason text**, in this order: topic, results, level, preference. Example (html-i2, an Experienced student who prefers hands-on projects): "Starts with: the practical task." / "Topic: this topic is about how a page looks (layout), so the video fits it best." / "Level: your learner profile is Experienced, so the practical task gets extra weight." / "Preference: your preference for hands-on projects tipped the balance: without it, the lesson would start with the video."

**Resources** (`analysis.recommend_resources`, also for the roadmap): after level fit, each resource type scores profile points (2 for the learner profile's first type, 1 for its second) + 1 if preferred; ties go to the profile order, so a preference never beats the profile's first type.

**Tests:** `DeliveryPolicy` in `tests/component04_roadmap/test_tutor.py` runs the policy over all 120 topics × all 256 combinations of the 8 learning methods × 100 student states (3,072,000 decisions): no format is missing, a re-teach never repeats the failed lead, and the preference never changes the lead when the topic fit differs by 2 or more.

**Course data:** 97 resources that the C4 author reviewed as unsuitable are removed when the resources load (`analysis.EXCLUDED_RESOURCES`), so neither lessons (courses, extra reading and videos) nor the roadmap's resources ever offer them. One rule decides it: a resource is excluded when it is not in English (Portuguese, French, Spanish, Indonesian, Ukrainian), when it is about another language or tool (Swift, Kotlin, C++), when it is tied to an unrelated framework or platform rather than the skill, when the skill is only one part of a broader course or certificate, when it is about something else, or when it is not a lesson (marketing, career, tracking or listing pages). **A tool used to teach the skill itself is acceptable (for example GitHub Actions or Azure DevOps for CI/CD). A resource tied to an unrelated framework or platform (for example ASP.NET Core or React Native) is excluded.** Framework or platform: AngularJS; React Native and mobile development (also under React, RS00630-632, and Android and iOS certificates, RS00627-628); an ASP.NET Core Web API tutorial under REST API Design (RS00181) and an ASP.NET Core CI/CD pipeline (RS00267); the Next.js TypeScript settings page under TypeScript (RS00039); Spring Boot microservices built mostly around Google Cloud services (RS00648-649). One part of something broader: the Google Cybersecurity certificate under Linux (RS00607); the IBM DevOps certificates RS00692-697, two network-automation courses RS00698 and RS00701 and a back-end capstone RS00704 under Docker; a cloud product-management specialization RS00678 and a project-management course RS00679 under AWS; full-stack and front-end certificates under React (RS00624-626); DevOps certificates and an introduction to DevOps under CI/CD (RS00717-723); Google Cloud and IBM DevOps certificates under Kubernetes (RS00705-710); a three-course microservices specialization in which Spring Boot is one course (RS00650). Something else: Ansible (RS00702), Google Cloud for AWS professionals (RS00672), prompt engineering under React (RS00156), operating and monitoring on AWS under CI/CD (RS00725), Docker Swarm (RS00258) and a Google Cloud database specialization (RS00716) under Kubernetes, the specification of the HCL language in general under Terraform (RS00269). Not a lesson: the Docker product home page twice (RS00243, RS00250), the TypeScript, Kubernetes and Terraform home pages and the Spring Boot project page twice (RS00040, RS00255, RS00270, RS00184, RS00188), the source code repository of Kubernetes itself (RS00256), an ad-tracking link to the AWS training page (RS00226), career descriptions of the network engineer role (RS00206-208) and of the data engineer role (RS00368), and a listing page of articles (RS00372). Not in English: also RS00629 (Spanish) under React. Kept on purpose: GitHub Actions (RS00263) and Azure DevOps (RS00726) teach CI/CD through one tool; the Google Kubernetes Engine courses (RS00712-715) teach Kubernetes through one managed platform; the Terraform labs on Google Cloud (RS00728, RS00731, RS00732) teach Terraform itself, which always manages some provider; the React capstone (RS00633) is a whole React project; react.dev (RS00151, RS00153) is the official documentation; GitLab's "What is CI/CD?" (RS00260) is an explanatory article. After that, a first visit finds a course at the topic's stage for 64 of the 120 topics: there is none above Beginner for Programming Fundamentals, Python, SQL, Git, HTML and CSS, JavaScript, OOP, Linux and Networking, none at Advanced for Java, Docker, AWS, React, CI/CD, ETL, TypeScript and Kubernetes, none at Beginner for DSA, CI/CD, ETL, TypeScript and Spring Boot (their courses start at Intermediate), none at Beginner or Advanced for REST API Design (its only courses are Intermediate), and none at all for Cloud (the dataset has no Cloud course or certification); Terraform has one at every stage. A re-teach (at or below the stage) finds one for 103 topics; dsa-b1, dsa-b2, rest-b1, rest-b2, cicd-b1, cicd-b2, etl-b1, etl-b2, ts-b1, ts-b2, spring-b1, spring-b2 and the 5 Cloud topics have none.

**Limitations:** the types and scores are design decisions, not validated with students; the policy orders formats but cannot create content a topic does not have (one worked example, one curated video); the guided walkthrough and study-with-others are generated from the topic's own content (no instructor, no group matching); and the dataset limits the extra reading and the courses.

**Lesson layout** (lecture-notes style): what you will learn, main idea, explain from zero (everyday analogy and steps), real-life career example, how it works, visual, then the delivery formats in the order the system chose (video, worked example, interactive exercises, extra reading, practical task; see [How the system decides lesson delivery](#how-the-system-decides-lesson-delivery)), key ideas, memory trick, interview and job hack, common mistakes, try it yourself, mini summary, memory test (answers revealed on click, not graded), practice questions Q1-Q3 (graded), what comes next. The extra parts live in `curriculum/enrichment.py`. Curated lessons embed one short YouTube video chosen by the lesson author (privacy-enhanced `youtube-nocookie.com` player, with an "Open on YouTube" link); AI-generated lessons never show one. Each video link was verified with YouTube oEmbed (HTTP 200), its title and channel were copied exactly from that response, and `checked_on` records the date. `validate_enrichment` checks the ID format and the required text when the bank loads. oEmbed confirms only the link, title and channel, not the content, so the author must watch each video. Each lesson shows *Why this lesson is delivered this way*: the lesson version and why, where the lesson starts, the delivery reasons (topic, results, level, then preference), any extra content the system added, and the career used for the examples.

**Interactive exercises** (`EXERCISES` in `curriculum/enrichment.py`): 3 per curated topic (360), in four types: *predict_output* (choose what the code prints), *fill_blank* (complete one line; a short list of accepted answers compared after normalising spaces, quote style and a trailing `;`, case-insensitive only for SQL keywords), *find_bug* (choose the wrong line) and *order_steps* (arrange shuffled lines with up/down buttons). Code is in the topic's language (Python, SQL, Git commands, HTML, CSS, JavaScript, Java, Linux shell commands, React's JSX, TypeScript), or plain text for Networking, Cloud, Docker, REST API Design, AWS, most of CI/CD, Kubernetes and Terraform, for the TypeScript exercises about what the compiler rejects and for the Spring Boot exercises about Spring itself (command output, address plans, policies, cost lines, Dockerfiles, Compose files, HTTP messages, workflow files, pipeline logs, Kubernetes manifests and kubectl output, Terraform configurations and plans, Spring mappings and properties; Docker commands are shown as `bash` and never run). `validate_enrichment` checks every exercise when the bank loads. Answers, explanations and fixed lines are never sent with the lesson; `POST .../exercises/check` grades on the server. A wrong answer shows only "Not quite" (with "Show hint" and "Try again"); the explanation and correct answer appear after a correct answer or "Show answer". Each check is stored in `c4_learning_attempts` with `kind = 'exercise'`, the attempt number for that exercise, whether the answer was revealed (before) and `solved_without_reveal`; `/history` returns them separately from quiz attempts with a summary (tried, checks, solved, solved without reveal, revealed). The exercises were drafted with an AI coding assistant for the author to review. The tests run every Python, SQL, JavaScript, Java, shell, JSX and TypeScript exercise (170): the marked output must equal the real output, every accepted blank must produce the expected output, the fixed line must repair the program while the original does not, and no other line order may give the expected output. Python runs in a separate interpreter; SQL runs on an in-memory sqlite3 database built from the exercise's setup script (one statement, as before, except for the three etl-i2 load exercises, whose correct program has several statements: those are split with `sqlite3.complete_statement`, so a `;` inside a string never splits them, run in order, and the last statement's rows are shown). React's JSX runs with `node`, compiled by the esbuild that ships with the frontend's Vite and rendered by the project's own React 18.3.1 (`react-dom/server`'s `renderToStaticMarkup`), all read from `frontend/node_modules`; nothing is installed for it, and without node, react, react-dom or esbuild the JSX checks are skipped as "not verified". **TypeScript runs with its types removed, not checked:** the same esbuild (loader `ts`) strips the types and `node` runs what is left; esbuild does not type-check and the `typescript` package (`tsc`) is not installed, so a program with a type error still runs (a test shows this). JavaScript runs with `node` (one process per program, CommonJS script; a setup starting with `// file: name.mjs` is an ES module imported by `main.mjs`), and Java with `java`: `tests/component04_roadmap/JavaExerciseRunner.java` compiles every program of a check in memory in one JVM, and snippets run inside `Main.main`. Without node or java those checks are skipped with "not verified: node/java not installed". The 13 Git and plain-text exercises and the 15 HTML/CSS exercises are checked by structure only in the tests. Batches 2 to 5 are described below. The HTML/CSS ones were also checked once in headless Chromium (Playwright): computed sizes and colours, landmarks, label links, form validation and media queries. html-b1-e3 (page skeleton order) cannot be checked by rendering. A CSS exercise's `setup` is the HTML it styles.

**Learning method mapping:** `interactive_exercises` maps to the `course` resource type only (it used to map to `project` and `course`, which made the tutor treat it as hands-on). The dataset has no interactive type, and its interactive lessons are typed `course`. For students who chose only interactive exercises, projects therefore no longer get the "your learning method" boost in resource ranking; they can still appear through the verify path and the learner-profile order. `service.RESOURCE_TYPE` (the `preferred_resource_type` stored with each submitted form and used only by the older `c4_engine.pick_resources` path, shared with the training notebook) is unchanged and still maps `interactive_exercises` to `project`.

**Batch 2 verification (Linux, Networking, Cloud; `tests/component04_roadmap/test_batch2_proofs.py`).** 17 topics, 51 exercises:

| Skill | Run for real | Proven by calculation | Structure only |
|---|---|---|---|
| Linux (SK015) | 14 | 2 | 2 |
| Networking Fundamentals (SK026) | 0 | 12 | 6 |
| Cloud Computing Fundamentals (SK027) | 0 | 7 | 8 |
| Total | 14 | 21 | 16 |

- *Run for real:* the Linux exercises in language `shell` run in GNU bash (`exercise_runner.run_shell`): each program in its own new temporary folder two levels deep, after the exercise's setup, with `HOME` inside it, no stdin, a time limit and `LC_ALL=C` / `LANG=C`, so sort, uniq and grep behave as on Linux. A safety check refuses absolute paths (except `/dev/null` and `#!/bin/sh`), more than one `..`, `~`, `sudo`, `rm`, admin and network commands, and the Windows WSL launcher. They were verified with GNU bash and coreutils from Git for Windows on the C4 author's PC, **not on a Linux machine**; the exercises avoid output that depends on the system (full `ls -l` lines, dates, user names, file sizes, colour). The linux-a2 PATH exercise behaved as on Linux (with the broken PATH, `ls` is not found), so it is run, not structure-only. The Linux worked examples of linux-b1, linux-b2, linux-i1 and linux-a2 and the quiz commands with a fixed output are run the same way.
- *Proven by calculation:* the two Linux permission exercises (and the permission questions) are **proven by calculation with Python's `stat.filemode`, not by running on Linux, because chmod has no effect on NTFS under Git Bash**. Networking and Cloud answers are computed with Python's `ipaddress` module (subnets, routes by longest prefix match, VPC ranges), arithmetic (packet loss, costs, autoscaling, availability), the local services file (port numbers, no network) or by parsing the fixed text shown (`ip addr`, `ss`, DNS records, traceroute). The IAM exercise uses a small model of the documented rule (explicit Deny wins, then Allow, else deny), not a cloud account. No exercise uses the live network or a real cloud account.
- *Structure only:* the answer is a definition, an order of steps or a judgement (for example `chmod 777 secrets.env`, the troubleshooting order, who manages what in IaaS), or needs systemd (the linux-a1 service order).
- The worked examples of linux-i2 (chmod) and linux-a1 (systemd, sudo) are not run. Prerequisites stay inside each skill; Cloud needs Networking through `skill_prerequisites.csv` and the roadmap order, and cloud-i1 repeats the CIDR minimum from net-b2.
- The 17 batch-2 videos passed YouTube oEmbed on 2026-11-29 (title and channel copied exactly) and are marked `author_must_watch`: the C4 author has not watched them yet, so no length is shown.

**Batch 3 verification (Docker, REST API Design, AWS; `tests/component04_roadmap/test_batch3_proofs.py`).** 18 topics, 54 exercises:

| Skill | Run for real | Proven by calculation | Structure only |
|---|---|---|---|
| Docker (SK030) | 0 | 11 | 7 |
| REST API Design (SK021) | 0 | 14 | 4 |
| AWS (SK028) | 0 | 13 | 5 |
| Total | 0 | 38 | 16 |

- *Run for real:* none. **Docker is never run**: no test needs the Docker engine, and Docker commands are shown as `bash` (not run, like the Git lessons), so the shell runner never sees them.
- *Proven by calculation, Docker:* parsing the fixed text in Python with small models of the documented rules: image names with Docker's defaults (`docker.io`, `library/`, `latest`), the STATUS column of `docker ps -a`, `-p host:container`, a named volume against the container's writable layer, the layer-cache rule (the first changed step and every later step are rebuilt), the Compose start order (`graphlib`, and the order is checked to be the only possible one), the last `FROM` of a multi-stage build, image sizes in decimal units, and `.dockerignore` patterns (with `fnmatch`, which agrees with Docker's matching for these simple patterns).
- *Proven by calculation, REST API Design:* the fixed HTTP text is parsed with the standard library (`http.HTTPStatus` for every code and phrase, `json`, `urllib.parse`, byte counts for Content-Length) or computed (offsets, page counts, a fixed-window rate limit, `max-age` seconds). Eight exercises (and the worked examples of rest-b1, rest-i1, rest-a1 and rest-a2) are **checked against a reference test app written to the lesson's rules**: a tiny WSGI app served on 127.0.0.1 inside the test and called with `http.client` (or a raw socket for the order of the request parts). This shows the answer matches a server that follows those rules; it is **weaker than running against a real API**, because the reference app was written for the test, so these count as calculation, not as run. No test uses the internet.
- *Proven by calculation, AWS:* fixed CLI and JSON output (ARNs, zone states, `aws s3 ls` keys, a CloudFormation template whose creation order follows `Ref` with `graphlib`), the cloud-i2 deny-wins model extended to wildcard actions (checked to agree with the batch-2 model), `ipaddress` for security-group sources, a model of CloudWatch's "M out of N datapoints", and arithmetic on made-up prices. **No test calls AWS or uses an account.**
- *Structure only:* the answer is a definition, an order of steps or a judgement (for example the container life cycle, the change-set workflow, which database fits joins, `localhost` between containers).
- A mutation check during authoring changed 23 marked answers, accepted blanks and fixed lines one at a time; every change made the proofs fail.
- Prerequisites stay inside each skill; Docker needs Linux, REST API Design needs Programming Fundamentals, and AWS needs Cloud and Linux through `skill_prerequisites.csv`. aws-b2 repeats the deny-wins rule from cloud-i2 and aws-i1 the CIDR minimum from cloud-i1.
- The 18 batch-3 videos passed YouTube oEmbed on 2026-12-03 (title and channel copied exactly) and are marked `author_must_watch`: the C4 author has not watched them yet, so no length is shown.

**Batch 4 verification (React, CI/CD, ETL and Data Pipelines; `tests/component04_roadmap/test_batch4_proofs.py`).** 18 topics, 54 exercises:

| Skill | Run for real | Proven by calculation | Structure only |
|---|---|---|---|
| React (SK018) | 14 | 2 | 2 |
| CI/CD (SK032) | 3 | 9 | 6 |
| ETL and Data Pipelines (SK047) | 17 | 0 | 1 |
| Total | 34 | 11 | 9 |

- *Run for real, React:* the 14 `jsx` exercises, the six worked examples and the quiz snippets with a fixed output run in `node` with the project's own React 18.3.1 and react-dom (`renderToStaticMarkup`), compiled by the esbuild 0.21.5 that ships with Vite, all from `frontend/node_modules` (nothing installed, `package.json` unchanged). The student's code itself calls `renderToStaticMarkup` and prints the HTML. Server rendering renders **once**: no clicks and no effects run, so the exercises are written so that one render proves the point (a capital component name, a fragment, a string prop joined as text, a mutated array, `{0 && ...}`, keys and `map`, the first render before an effect, the nearest context Provider). The lessons avoid React-19-only APIs.
- *Run for real, CI/CD:* cicd-b2's three shell exercises (exit codes, `set -e`, `&&`, `test -f`) and its worked example run in GNU bash through the shell sandbox (Git for Windows on the C4 author's PC, not a Linux machine).
- *Run for real, ETL:* 14 Python exercises (standard library only: csv, io, json, datetime, graphlib) and 3 SQL load scripts on in-memory SQLite; the Python worked examples run, and the etl-i2 worked example is run twice to show the load is idempotent. Exercise setups hold only data (tables and rows), never a stand-in for the behaviour being tested.
- *Proven by calculation, React:* clicks and effects cannot be run by server rendering, so the updater-function queue (two `setCount(c => c + 1)` give +2) and the effect / cleanup order for a dependency array are proven with small models of the documented rules.
- *Proven by calculation, CI/CD:* no CI service and no network. The fixed workflow files are read with a **small YAML-subset parser written for the tests** (mappings by indentation, block and flow lists, scalars; it refuses anything else; PyYAML is not used), then checked with models: GitHub-style globs (`*` does not match `/`, `**` does) for branch and path filters, a stage model (a failure skips the later stages), `graphlib` for the `needs` graph, skip propagation, `hashlib` for `hashFiles` cache keys, slicing of the commit SHA (cross-checked once in bash), `if:` conditions for pushes from main only, ceil arithmetic for rolling batches and fractions for the change failure rate.
- *Structure only:* definitions, an order of steps or a judgement (what happens after a click, where shared state should live, continuous delivery versus deployment, `workflow_dispatch`, the image job's order, a password in a workflow file, the canary definition, the backfill procedure).
- **SQL runner change:** script mode (several statements, the last one's rows) applies only when an exercise's correct program has more than one statement, which is true only for etl-i2-e1, -e2 and -e3. Before and after the change, every program the runner executes for the 15 earlier SQL exercises (756 programs, including every order permutation of the order_steps ones) gave byte-identical output.
- A mutation check during authoring changed 38 calculation-proven answers and quiz answers one at a time and every change made the proofs fail; changing the marked answer, accepted blank, fixed line or expected output of each of the 34 run exercises made the runner report a problem.
- Prerequisites stay inside each skill; React needs JavaScript and HTML and CSS, CI/CD needs Git and Docker, and ETL needs Python and SQL through `skill_prerequisites.csv`. The minimum is repeated and named: js-b2, html-b1, js-i1, js-i2 (React); git-b2, linux-a1, docker-i1, docker-b1 (CI/CD); py-b2, py-i2, sql-b1, sql-i2, py-a1 (ETL). Workflow syntax is shown in GitHub Actions form with a table of the GitLab CI and Jenkins equivalents (cicd-i1), so the lessons stay tool-neutral.
- The 18 batch-4 videos passed YouTube oEmbed on 2026-12-03 (title and channel copied exactly) and are marked `author_must_watch`. etl-i1's video uses pandas while the lesson uses plain Python (no plain-Python cleaning video from an original channel passed the check); its description says so.

**Batch 5 verification (TypeScript, Kubernetes, Spring Boot, Terraform; `tests/component04_roadmap/test_batch5_proofs.py`).** 24 topics, 72 exercises:

| Skill | Run for real | Proven by calculation | Structure only |
|---|---|---|---|
| TypeScript (SK005) | 14 (types removed, not checked) | 0 | 4 |
| Kubernetes (SK031) | 0 | 12 | 6 |
| Spring Boot (SK022) | 7 (plain Java, not Spring) | 8 | 3 |
| Terraform (SK033) | 0 | 12 | 6 |
| Total | 21 | 32 | 19 |

- *Run for real, TypeScript (types removed, not checked):* the 14 `typescript` exercises, the six worked examples and the quiz snippets with a fixed output run in `node` after the esbuild 0.21.5 that ships with Vite removes the types (`exercise_runner.run_typescript`, `frontend/node_modules`, nothing installed). **The types are not checked**: esbuild only removes them and the `typescript` package is not installed, so `test_types_are_removed_not_checked` shows a program with a type error running. Only what the program does is proven. The four exercises about what `tsc` rejects (an inferred type, a missing required property, `strict` in tsconfig, the order of adding TypeScript to a project) are `text` and structure only. node runs from the system temp folder, not the program's own folder: on Windows, esbuild's helper process can outlive node for a moment, and a folder that is a process's working directory cannot be deleted.
- *Proven by calculation, Kubernetes:* **no cluster, no kubectl and no network.** kubectl from Docker Desktop exists on the C4 author's PC but has no cluster, and its client-side dry run cannot validate a manifest without one, so it is not used. The fixed manifests are read with the batch-4 **YAML-subset parser written for the tests** (imported, unchanged; PyYAML is not used) and checked with small models of documented rules: desired minus running Pods, the READY column, the apiVersion of each kind, rolling-update limits (maxSurge rounds up, maxUnavailable rounds down), label selectors (every selector label must match; extra Pod labels do not matter), targetPort against containerPort, the NodePort range 30000-32767, CPU millicores and Mi/Gi, how many Pods fit a node by their requests, limits against requests, base64 Secret values, probe timing and the HPA formula `ceil(replicas x current / target)` kept between min and max (the real controller's 10% tolerance and scale-down delay are left out; the lesson's numbers are far outside them). The find_bug checks blame a line from the model's own finding and require the fixed line to satisfy the model.
- *Run for real, Spring Boot (plain Java, not the Spring framework):* **the 7 run exercises are plain Java, not Spring.** The Spring framework is not a project dependency, nothing was downloaded, and no Spring class is compiled or run (a test checks that no run exercise contains a Spring import or annotation). They run in the existing Java runner (`JavaExerciseRunner.java`, JDK 21) and teach the logic a Spring application contains: constructor injection with a fake, storing an injected dependency in a final field, Optional results from a repository-like class, a default for a missing setting (`Map.getOrDefault`, the same idea as `@Value("${key:default}")`), validation rules like `@NotBlank` / `@Min`, and mapping exceptions to status codes like an `@ExceptionHandler` class. spring-b2's worked example (constructor injection in plain Java) is run too; the other five worked examples contain Spring annotations and are not compiled or run.
- *Proven by calculation, Spring Boot:* Spring's own behaviour is checked with small models of its documented rules: component scanning by package (com.shopping is not under com.shop), conditional auto-configuration (the library is present and you have not defined the bean), the bean graph of constructor injection (graphlib finds the cycle), request-mapping matching (a known path with another method gives 405, an unknown path 404), property precedence with relaxed binding (`SERVER_PORT` sets `server.port`), `@Value` placeholders with and without a default, and derived query names (`findByCategoryAndPriceLessThanOrderByPriceAsc`) turned into SQL by a small model of the naming rules and run on in-memory SQLite. These models are written for the tests; they are not Spring.
- *Proven by calculation, Terraform:* **no terraform binary, no cloud account, no network, and no HCL engine.** Each check applies one documented rule to the fixed text shown: the plan symbols and summary line (`-/+` and `+/-` count as one add and one destroy), references between resource addresses (read with a regular expression; graphlib gives the creation order), references to undeclared resources or module outputs, the variable precedence order (default < `TF_VAR_` < terraform.tfvars < *.auto.tfvars < command line), declared locals, drift (plan returns reality to the code), addresses in state against the configuration (a rename without a `moved` block is a destroy and a create), count indexes against for_each keys, and the `~>` version constraint. Nothing evaluates HCL or claims to be Terraform.
- *Structure only:* the order of the steps after `kubectl apply`, the job of each control-plane part, the `kubectl apply` command, a rollout and rollback, what each Pod status means, the troubleshooting order; the four TypeScript compiler exercises above; what a starter and auto-configuration are, the order of handling a POST request and which Spring test slice fits a goal; and the Terraform workflow, what each command does, a sensitive output, moving state to a backend, a reviewed change and the lifecycle rules.
- **Wrong answers:** every one of the 72 exercises has a reference answer that passes and a deliberately wrong answer (`WRONG` / `SWAPPED` in the test file). For the 21 run exercises the runner reports a problem when the wrong answer is used as the key; for the 32 calculation exercises the model's check rejects it; for the 19 structure-only exercises only the server's grader rejects it, which proves the grader compares with the key, not that the key is right. Two authoring mistakes were caught this way before release: a second line order that also printed the expected output (ts-i2-e3, rewritten) and a missing wrong answer (k8s-b1-e3).
- Prerequisites stay inside each skill; TypeScript needs JavaScript, Kubernetes needs Docker, Spring Boot needs Java, OOP and REST API Design, and Terraform needs AWS through `skill_prerequisites.csv`. The minimum is repeated and named: js-b1, js-b2, js-i2, js-a1 (TypeScript); docker-b1, docker-b2, docker-i2 (Kubernetes); java-i1, oop-a1, rest-b2, rest-i1, java-i2, java-a1 (Spring Boot); aws-a1, aws-i1, aws-i2, aws-b2 (Terraform).
- The 24 batch-5 videos passed YouTube oEmbed on 2026-12-03 (title and channel copied exactly) and are marked `author_must_watch`. spring-b1 uses Programming with Mosh's "Spring Boot Tutorial for Beginners [2025]" (Spring Boot 3), chosen instead of an older Java Brains introduction; only its first part fits the lesson. tf-i2's video shows DynamoDB locking; the lesson also names the S3 lock file used by current Terraform versions, and the video's description in the lesson says so.

Opening a lesson, practical self-checks and interactive exercises are recorded but never count as evidence. The system chooses the lesson version (`tutor.lesson_mode`) and the delivery order (`delivery.choose_delivery`); the learning methods are one input to the delivery, worth at most one point; the career chooses the worked examples (data vs software).

**Tables** (created automatically in the C4 database): `c4_topic_progress`, `c4_skill_learning`, `c4_learning_attempts`, `c4_learning_events`, `c4_generated_curricula`.

**Optional AI lessons:** set `C4_LLM_API_KEY` (or `ANTHROPIC_API_KEY`) and optionally `C4_LLM_MODEL` on the backend only, never in the frontend or Git. Without a key, skills without curated lessons are shown as *Self-study* and nothing is generated. Generated lessons must pass `curriculum.validate_skill` and are labelled "AI-generated".

## Data provenance and limitations

- The trained models were trained on **synthetic** data (800 simulated students, `c4_config.json`). No real-student validation or accuracy figures exist in this repository, and none are claimed.
- `job_postings_monthly.csv` is labelled **synthetic**, so the demand-trend signal (and `D_forecast`) is not shown to students; real O*NET flags are used instead.
- ESCO URIs are empty in the datasets, so ESCO is not used.
- The readiness score summarises evidence for one career; it is not an employment probability.
- The career comes from Component 03 (see [Target career from Component 03](#target-career-from-component-03) for its limits): careers outside C4's 32, C4 careers C3 cannot recommend, and C3's fixed Component 02 sample input.
- C1 skills not in the 85-skill C4 catalogue are listed in the results and ignored, unless `cv_skill_map.py` maps them (see [CV skills that are not catalogue names](#cv-skills-that-are-not-catalogue-names)). The mapping decisions were reviewed by the C4 author with O*NET tool examples as support; they are not validated with employers, and a C1 level for a framework (for example Express.js) is used as the level of the skill it is part of.
- Tutor thresholds are design settings, not validated with real students. Short answers are graded by keywords, not by a person. Curated lessons cover 20 skills (HTML and CSS, JavaScript and Java added as batch 1 of the "Lessons coming soon" skills; Linux, Networking and Cloud as batch 2; Docker, REST API Design and AWS as batch 3; React, CI/CD and ETL and Data Pipelines as batch 4; TypeScript, Kubernetes, Spring Boot and Terraform as batch 5); others are self-study unless AI lessons are configured. Lesson quizzes are C4's own checks, so they never raise a skill above 3/5; Component 01 (an updated CV) is still needed for verified levels.
- Interactive exercises are practice only: they never change mastery, placement, evidence, the roadmap or readiness, and the exercise endpoint does not check lesson locks. fill_blank accepts only the listed answers after normalisation, so a different but correct line is marked "Not quite". The 13 Git / plain-text exercises and the 15 HTML/CSS exercises are checked by structure only in the tests, not by running them. Batch 2: of 51 exercises, 14 (Linux) are run, 21 are proven by calculation and 16 are structure only (Linux 14 / 2 / 2, Networking 0 / 12 / 6, Cloud 0 / 7 / 8). The Linux shell exercises were run in Git for Windows' GNU bash and coreutils, not on a Linux machine, and the Linux permission exercises are proven by calculation, not by running chmod (it has no effect on NTFS under Git Bash). The batch-2 videos are marked "author must watch". Batch 3: of 54 exercises, none is run, 38 are proven by calculation and 16 are structure only (Docker 0 / 11 / 7, REST API Design 0 / 14 / 4, AWS 0 / 13 / 5). Docker is never run; the REST answers are checked against a reference test app written to the lesson's rules, which is weaker than running against a real API; no AWS account is used and AWS prices are made up. The batch-3 videos are marked "author must watch". Batch 4: of 54 exercises, 34 are run, 11 are proven by calculation and 9 are structure only (React 14 / 2 / 2, CI/CD 3 / 9 / 6, ETL 17 / 0 / 1). React runs with server rendering, so clicks and effects are proven only with models, not run; the JSX checks need the frontend's node_modules (react, react-dom, esbuild) and are skipped as not verified without them; CI/CD uses no CI service, and its workflow files are read with a YAML-subset parser written for the tests, not a full YAML parser; the ETL lessons use plain Python and SQLite, not a real warehouse or orchestrator. The batch-4 videos are marked "author must watch". Batch 5: of 72 exercises, 21 are run, 32 are proven by calculation and 19 are structure only (TypeScript 14 / 0 / 4, Kubernetes 0 / 12 / 6, Spring Boot 7 / 8 / 3, Terraform 0 / 12 / 6). **The Spring Boot "run" exercises run plain Java in the existing Java runner, not the Spring framework**: Spring is not installed or downloaded, so annotations, auto-configuration, request mapping, properties and Spring Data are never executed; they are proven with small models of the documented rules or checked by structure only, which is weaker than running a Spring application. **Terraform is never run**: there is no terraform binary, no cloud account and no HCL engine; each answer is checked with a model of one documented rule on the fixed text shown. **TypeScript runs with its types stripped by esbuild, with no type checking** (the `typescript` package is not installed), so the run exercises prove only what the program does, and the answers about type errors are structure only; the TypeScript checks need node and the frontend's esbuild and are skipped as not verified without them. **Kubernetes is never run**: no cluster or kubectl is used, the manifests are read with the YAML-subset parser written for the tests, and the answers are proven with small models of documented rules, which is weaker than applying them to a real cluster. The batch-5 videos are marked "author must watch". The HTML/CSS Chromium check was a one-off and is not repeated in CI. The JavaScript and Java checks need node and java installed and are skipped (reported as not verified) without them. JavaScript runs in Node.js, not a browser, so the DOM exercises use Node's built-in EventTarget/Event instead of real page elements. The exercises were drafted with an AI coding assistant and have not been validated with students.

## Model compatibility

The models were saved with scikit-learn 1.6.1 / NumPy 2.x; the backend pins scikit-learn 1.5.2 / NumPy 1.26.4 (Component 03). `analysis._numpy2_pickle_compat` lets NumPy 1.26 rebuild the pickled training RNG state while loading only. Gap and severity predictions were compared with a scikit-learn 1.6.1 / NumPy 2.2 environment on 5,929 feature rows: maximum probability difference 4.4e-16, no class differences.

`*.joblib` is git-ignored at the repository root, so the models are not in Git, CI or Railway. Without them the form still works and the analysis endpoint returns 503 with an explanation; model tests are skipped.

## Tests

```bash
cd backend
.venv\Scripts\python -m unittest tests.component04_roadmap.test_c4 -v   # C4 only
.venv\Scripts\python -m unittest tests.component04_roadmap.test_cv_skill_map -v   # CV skills that are not catalogue names
.venv\Scripts\python -m unittest tests.component04_roadmap.test_tutor tests.component04_roadmap.test_learning_api -v   # learning coach
.venv\Scripts\python -m unittest tests.component04_roadmap.test_c3_link -v   # career from Component 03 (stub C03, never the real model)
.venv\Scripts\python -m unittest tests.component04_roadmap.test_certificate_check -v   # certificate check, cap, retry lock, old rows
.venv\Scripts\python -m unittest tests.component04_roadmap.test_batch2_proofs -v   # Linux / Networking / Cloud proofs (needs GNU bash for the shell part)
.venv\Scripts\python -m unittest tests.component04_roadmap.test_batch3_proofs -v   # Docker / REST API Design / AWS proofs (no Docker, internet or AWS)
.venv\Scripts\python -m unittest tests.component04_roadmap.test_batch4_proofs -v   # React / CI/CD / ETL proofs (needs frontend/node_modules for React, GNU bash for CI/CD)
.venv\Scripts\python -m unittest tests.component04_roadmap.test_batch5_proofs -v   # TypeScript / Kubernetes / Spring Boot / Terraform proofs (esbuild from frontend/node_modules for TypeScript, java for Spring Boot's plain Java; no cluster, Spring or terraform)
.venv\Scripts\python -m unittest discover -s tests                   # whole backend (as in CI)
```

The GitHub API is mocked in the tests; no network calls are made.
