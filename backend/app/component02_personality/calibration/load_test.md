# Profile generation latency under load (2026-12-01)

Built by `load_test.py` against http://127.0.0.1:8020. Each request is a complete assessment (50 statements, 10 scenarios, four
written answers of about 100 words) with different answers every time, sent to `POST /api/personality/assess`. Target
(proposal Table 5): the 95th percentile at most 5 seconds.

First request after start-up (loads the language model, excluded below): **38.3 s**

| Students at the same time | Requests | Errors | Median (s) | 95th percentile (s) | Slowest (s) | Within 5 s | Profiles per second | Target met |
|---|---|---|---|---|---|---|---|---|
| 1 | 5 | 0 | 1.67 | **1.93** | 1.93 | 100% | 0.56 | yes |
| 5 | 25 | 0 | 7.33 | **7.90** | 8.22 | 0% | 0.66 | no |
| 10 | 50 | 0 | 14.64 | **15.47** | 16.59 | 0% | 0.67 | no |
| 20 | 100 | 0 | 32.04 | **45.47** | 48.91 | 0% | 0.54 | no |

Each student sends 5 assessments one after another; all students start together.

## What this shows

* **One student at a time: target met** (95th percentile 1.9 s, every request within 5 s).
* **Several students at the same moment: target not met on this laptop.** The server produces about 0.55-0.67
  profiles per second however many students arrive, so each extra student submitting at the same moment adds
  about 1.5 s of waiting. No request failed, even with 20 at once.
* Where the time goes: about 85% of a request is Sentence-BERT reading the writing on the CPU (profiled). The
  questionnaire, scenarios, fusion and explanations take a few hundredths of a second.
* Tried and rejected: (1) scoring one text at a time instead of in parallel was slower (0.53 vs 0.70 profiles per
  second in-process); (2) an int8-compressed Sentence-BERT was 2x faster but changed its output too much (cosine
  0.37 to the original embeddings), so it would no longer be the validated model.
* In practice: at 0.55 profiles per second the server handles about 2,000 profiles an hour, far more than the
  100-120 study participants, who submit at different times. The target holds unless several students press
  "Analyse" within the same few seconds (e.g. a whole lab class at once). Options: a server with more CPU cores
  (throughput grows with cores), a GPU, or loading the language model when the server starts so the first student
  does not wait about 38 s.

Machine: Intel64 Family 6 Model 126 Stepping 5, GenuineIntel, 4 logical CPUs, Windows 11,
Python 3.12.10; the browser, other programs and the server share this machine.

Notes
* The text model runs on the CPU and is the slow part; requests are handled in parallel threads, so with many
  students at once each request waits for CPU time. Profiles per second shows the server's capacity.
* The first request after a restart loads the language model; the page tells the student it can take up to a
  minute. Pre-loading the model when the server starts would remove this wait.
* The deployed server's CPU will differ from this machine; re-run the test there.
