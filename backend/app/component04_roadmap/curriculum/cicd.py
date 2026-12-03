# Owner: Dewmi - Component 04. Curated lesson bank for CI/CD (SK032). Drafted with an AI assistant, checked by the curriculum validator and tests, and reviewed by the C4 author.
# No CI service and no network are used. cicd-b2's shell exercises are RUN in GNU bash through the shell sandbox
# (exercise_runner.run_shell). Every other computable answer (pipeline logs, workflow triggers and branch and path
# filters, the job graph and skipped jobs, cache keys, image tags, rolling batches, the change failure rate) is proven
# by calculation on the fixed text shown, with a small YAML-subset parser written for the tests (PyYAML is not used), in
# tests/component04_roadmap/test_batch4_proofs.py; the rest is checked by structure only. Workflow syntax is shown in
# GitHub Actions form, with the GitLab CI and Jenkins equivalents in cicd-i1, so the lessons stay tool-neutral. CI/CD
# needs Git and Docker (skill_prerequisites.csv); topic prerequisites stay inside this skill.
SKILL_ID = "SK032"

TOPICS = [
    dict(
        id="cicd-b1", title="CI, continuous delivery and continuous deployment", stage="Beginner", requires=[],
        delivery_type="concept",
        objective="Explain continuous integration, continuous delivery and continuous deployment, read a pipeline's stages, "
                  "and say why a failed stage stops the stages after it.",
        main_idea="A pipeline builds and tests every change automatically (CI). Continuous delivery keeps every passing "
                  "change ready to release with one approval; continuous deployment releases it with no manual step.",
        explanation="From the Git skill (git-b2 and git-i1) you need two ideas: a branch holds work in progress, and a pull "
                    "request asks to merge it into the main branch. Continuous integration (CI) means developers merge small "
                    "changes into main often, at least daily, and every push or pull request automatically builds the code "
                    "and runs the tests, so a problem is found within minutes, while the change is still fresh. The automated "
                    "sequence is called a pipeline, and it is split into stages, usually build, then test, then deploy. If a "
                    "stage fails, the stages after it do not run (they are skipped) and the team is told: this is failing "
                    "fast. Continuous delivery goes further: every change that passes the pipeline is packaged and ready to "
                    "release, and a person decides when, with one click or approval. Continuous deployment removes that step: "
                    "every change that passes goes to production automatically. Both depend on good automated tests, because "
                    "the tests are what decide whether a change is safe. The pipeline itself is described in a file in the "
                    "repository (a GitHub Actions workflow, a .gitlab-ci.yml file or a Jenkinsfile), so it is versioned and "
                    "reviewed like the code. The benefits are small changes, quick feedback, fewer painful merges and "
                    "releases that happen the same way every time.",
        foundation=["CI: every change is built and tested automatically.", "A failed stage stops the later stages.",
                    "Delivery: ready to release with an approval. Deployment: released automatically."],
        challenge="Your team releases once a month after a week of manual testing. Describe, in order, three changes that "
                  "would move it towards continuous delivery.",
        example=dict(title="Two pipeline runs on main, with continuous deployment", language="text",
                     code="Pipeline #418 for commit 3f2a9c1 on branch main\n"
                          "  build    passed   0:48\n"
                          "  test     failed   1:12   2 of 140 tests failed\n"
                          "  deploy   skipped         (an earlier stage failed)\n\n"
                          "Pipeline #419 for commit 8b41e0c on branch main\n"
                          "  build    passed   0:47\n"
                          "  test     passed   1:10   140 of 140 tests passed\n"
                          "  deploy   passed   0:35   released automatically",
                     steps=["Each push to main starts a pipeline with three stages: build, test and deploy.",
                            "In #418 two tests failed, so the test stage failed and deploy was skipped.",
                            "The developer fixed the tests and pushed again; #419 passed every stage.",
                            "With continuous deployment, #419 went to production with no manual step; with continuous "
                            "delivery it would wait for an approval."]),
        career_examples=dict(data="Data teams run their SQL models' tests in CI on every pull request, so a broken "
                                  "transformation never reaches the shared dashboard.",
                             software="Teams with continuous deployment release many times a day, each release a small, "
                                      "tested change that is easy to undo."),
        key_ideas=["CI builds and tests every change automatically.", "A pipeline is a sequence of stages; a failure skips the rest.",
                   "Continuous delivery needs an approval; continuous deployment does not.",
                   "The pipeline file is versioned and reviewed with the code."],
        mistakes=["Calling a nightly build CI when developers merge only once a week.",
                  "Using continuous delivery and continuous deployment as if they meant the same thing."],
        practice="Draw the stages of a pipeline for a small web app and mark which stage would stop a release if the tests fail.",
        practical=dict(task="Write a one-page proposal for adding CI to a project: what runs on every pull request, what "
                            "runs on main, where the pipeline file lives, and whether you recommend continuous delivery or "
                            "continuous deployment, with one reason.",
                       rubric=["CI is defined correctly and runs on every change",
                               "Stages are listed in order with what happens when one fails",
                               "Delivery and deployment are distinguished and the choice is justified"]),
        next_link="Next you will see how each step of a pipeline passes or fails: exit codes.",
        quiz=[
            dict(id="cicd-b1-q1", type="single", concept="continuous integration",
                 prompt="What does continuous integration mean?",
                 options=["Merging small changes often, with every change built and tested automatically",
                          "Deploying to production every night by hand", "Working on one long-lived branch for months",
                          "Testing only before a big release"], answer=0,
                 explanation="CI is frequent merging plus an automatic build and test of each change."),
            dict(id="cicd-b1-q2", type="single", concept="delivery or deployment",
                 prompt="What is the difference between continuous delivery and continuous deployment?",
                 options=["In delivery a person approves the release; in deployment every passing change is released "
                          "automatically", "They are the same", "Delivery skips the tests", "Deployment needs no pipeline"],
                 answer=0, explanation="Both keep changes releasable; only continuous deployment releases with no manual step."),
            dict(id="cicd-b1-q3", type="single", concept="failing fast",
                 prompt="In the worked example, why was pipeline #418 not deployed?",
                 options=["The test stage failed, so the later stage was skipped", "The build took too long",
                          "Deploy only runs on Fridays", "The commit was on main"], answer=0,
                 explanation="A failed stage stops the pipeline; deploy comes after test, so it was skipped."),
        ],
        diagnostic=[
            dict(id="cicd-b1-d1", type="single", concept="pipeline",
                 prompt="What is a CI/CD pipeline?",
                 options=["An automated sequence of stages (build, test, deploy) that runs for each change", "A Git branch",
                          "A type of server", "A code review"], answer=0,
                 explanation="The pipeline is the automation that turns a change into a tested, releasable build."),
            dict(id="cicd-b1-d2", type="single", concept="pipeline file",
                 prompt="Where is a pipeline usually described?",
                 options=["In a file in the repository, reviewed like code", "Only in the CI server's settings page",
                          "In the README", "In an email to the team"], answer=0,
                 explanation="Keeping the pipeline in the repository versions it with the code it builds."),
        ],
    ),
    dict(
        id="cicd-b2", title="Steps are commands: exit codes and failing fast", stage="Beginner", requires=["cicd-b1"],
        delivery_type="procedure",
        objective="Explain how a pipeline step passes or fails from its commands' exit codes, and use set -e, &&, || and "
                  "test to make a step fail when it should.",
        main_idea="A step runs shell commands. It passes when they exit with code 0 and fails on any other exit code, so a "
                  "step's script must stop at the first command that fails.",
        explanation="Every step in a pipeline runs commands in a shell on a runner, a fresh machine or container. From the "
                    "Linux skill (linux-a1) you need the minimum about exit codes: every command ends with an exit code, 0 "
                    "means success, any other number means failure, and $? holds the code of the last command. A step fails "
                    "when its script ends with a non-zero code. By default, bash keeps going after a failing command and the "
                    "script's code is that of its last command, so a failure in the middle can be hidden. set -e makes the "
                    "script stop at the first command that fails (GitHub Actions starts bash steps with -e for this reason). "
                    "a && b runs b only if a succeeded; a || b runs b only if a failed; and cmd || true deliberately ignores a "
                    "failure, which you should do only for a command that is allowed to fail. test -f path (also written [ -f "
                    "path ]) exits with 0 when the file exists, which is a simple way to check that a build produced its "
                    "output. When a step fails, the job stops and the later steps are skipped, unless they are marked to "
                    "always run, for example to upload logs.",
        foundation=["Exit code 0 = success; anything else = failure.", "set -e stops the script at the first failure.",
                    "&& = only if it worked; || = only if it failed."],
        challenge="A step runs the tests and then prints 'done'. The tests fail but the step is green. Explain why and give two "
                  "ways to fix the script.",
        example=dict(title="Checking a build's output and stopping at a failure", language="shell",
                     code="printf 'console.log(1)' > app.js\n"
                          "mkdir -p dist\n"
                          "cp app.js dist/app.js\n"
                          "test -f dist/app.js && echo \"build output found\"\n"
                          "test -f dist/missing.js || echo \"missing.js not found (exit code $?)\"\n"
                          "bash -c 'set -e; echo \"step 1\"; false; echo \"step 2\"'\n"
                          "echo \"the step script exited with $?\"",
                     steps=["test -f dist/app.js succeeds (exit code 0), so && runs the echo: build output found.",
                            "test -f dist/missing.js fails with exit code 1, so || runs its echo and $? shows the 1.",
                            "The inner script has set -e: it prints step 1, false fails, and step 2 never runs.",
                            "The inner script ended with exit code 1, which is what would make a pipeline step fail."]),
        career_examples=dict(data="A data pipeline's CI step runs the data tests with set -e, so one failing check stops the "
                                  "deployment of the new transformation.",
                             software="Developers debugging a 'green but broken' pipeline usually find a command whose "
                                      "failure was hidden by || true or a missing set -e."),
        key_ideas=["A step fails when its script ends with a non-zero exit code.", "set -e stops at the first failing command.",
                   "&& and || chain commands on success or failure.", "test -f checks that a build produced its output."],
        mistakes=["Ending a step with a command that always succeeds (such as echo), which hides an earlier failure.",
                  "Adding || true to a command whose failure should stop the pipeline."],
        practice="Write a step script that builds into dist/, checks that dist/app.js exists, and stops with an error if it "
                 "does not.",
        practical=dict(task="Write the scripts for a build step and a test step. Each must stop at the first failure, check "
                            "that the expected files were produced, and print a clear message. Show the exit code of each "
                            "script when everything passes and when the check fails.",
                       rubric=["The scripts use set -e (or && chains) so a failure stops them",
                               "A test -f (or similar) check verifies the build output",
                               "The exit codes are shown and explained for both cases"]),
        next_link="Next you will write the workflow file that decides when the pipeline runs.",
        quiz=[
            dict(id="cicd-b2-q1", type="single", concept="exit codes",
                 prompt="Which exit code means that a command succeeded?",
                 options=["0", "1", "255", "Any positive number"], answer=0,
                 explanation="0 is success; every other exit code is a kind of failure."),
            dict(id="cicd-b2-q2", type="single", concept="set -e",
                 prompt="A step's script is: set -e; echo A; false; echo B. What does it print?",
                 options=["A", "A and B", "B", "Nothing"], answer=0,
                 explanation="false fails, so set -e stops the script before echo B."),
            dict(id="cicd-b2-q3", type="single", concept="|| true",
                 prompt="Why would someone write npm audit || true in a step?",
                 options=["To let the step continue even when that command fails", "To run the command twice",
                          "To make the command faster", "To fail the step on purpose"], answer=0,
                 explanation="|| true turns a failure into success; use it only for commands that are allowed to fail."),
        ],
        diagnostic=[
            dict(id="cicd-b2-d1", type="single", concept="failing steps",
                 prompt="When does a pipeline step fail?",
                 options=["When its script ends with a non-zero exit code", "When it prints anything",
                          "When it takes more than one second", "Only when the runner crashes"], answer=0,
                 explanation="The CI tool reads the exit code of the step's script."),
            dict(id="cicd-b2-d2", type="single", concept="&&",
                 prompt="What does make build && make deploy do if make build fails?",
                 options=["make deploy does not run", "make deploy runs anyway", "Both run again", "make build is skipped"],
                 answer=0, explanation="&& runs the second command only when the first one succeeded."),
        ],
    ),
    dict(
        id="cicd-i1", title="Workflow files: triggers, branch and path filters", stage="Intermediate",
        requires=["cicd-b1"], delivery_type="syntax",
        objective="Read and write a workflow file's triggers, and predict which pushes and pull requests start it from its "
                  "branch and path filters.",
        main_idea="The on: block lists the events that start a workflow. Branch and path filters, written as glob patterns, "
                  "narrow them down; when both are given, both must match.",
        explanation="A GitHub Actions workflow is a YAML file in .github/workflows/ with three main parts: name, on (the "
                    "triggers) and jobs. In YAML, indentation with spaces shows nesting, key: value pairs make a mapping, and "
                    "a list is written either as [a, b] or as lines that start with - . Common triggers are push (commits "
                    "pushed to a branch), pull_request (a pull request is opened or gets new commits), schedule (a cron time) "
                    "and workflow_dispatch (a manual Run button). Filters narrow push and pull_request: branches and "
                    "branches-ignore (for pull_request, branches is the branch the pull request will merge into), tags, paths "
                    "and paths-ignore. Patterns are globs: * matches any characters except /, and ** matches any characters "
                    "including /. So release/* matches release/1.2 but not release/2026/12, while release/** matches both. "
                    "Quote patterns that start with * or contain special characters. With paths, the workflow runs when at "
                    "least one changed file matches; with paths-ignore, it is skipped only when every changed file matches an "
                    "ignored pattern. When both a branch filter and a path filter are given, both must match. Other CI tools "
                    "use different names for the same ideas (see the table), so what you learn here carries over.",
        foundation=["on: lists the events; filters narrow them.", "* stops at /; ** crosses /.",
                    "Branches and paths must both match when both are given."],
        challenge="The documentation team complains that every typo fix in docs/ runs the full 20-minute test suite. Change "
                  "the triggers so it does not, without skipping code changes.",
        example=dict(title="A workflow that runs on main, on release branches and on pull requests into main", language="text",
                     code="name: CI\n"
                          "on:\n"
                          "  push:\n"
                          "    branches: [main, 'release/**']\n"
                          "    paths-ignore: ['docs/**']\n"
                          "  pull_request:\n"
                          "    branches: [main]\n"
                          "jobs:\n"
                          "  test:\n"
                          "    runs-on: ubuntu-latest\n"
                          "    steps:\n"
                          "      - uses: actions/checkout@v4\n"
                          "      - run: npm ci\n"
                          "      - run: npm test\n\n"
                          "push to main, changed src/app.js              -> runs\n"
                          "push to release/2026/12, changed src/app.js   -> runs\n"
                          "push to feature/login, changed src/app.js     -> does not run\n"
                          "push to main, changed only docs/guide.md      -> does not run\n"
                          "pull request into main from feature/login     -> runs",
                     steps=["on: has two triggers: push (with a branch filter and a paths-ignore filter) and pull_request.",
                            "release/** matches release/2026/12 because ** also matches the / inside the name.",
                            "feature/login is not in the push branch list, so its pushes do not start the workflow.",
                            "A push that changes only files under docs/ is skipped by paths-ignore; the pull request into "
                            "main runs because its target branch matches."]),
        career_examples=dict(data="Data teams run the expensive data tests only when files under models/ or sql/ change, "
                                  "using path filters.",
                             software="Monorepos use path filters so the front-end pipeline runs only for front-end changes "
                                      "and the API pipeline only for API changes."),
        visual=dict(kind="table", caption="The same ideas in three CI tools",
                    columns=["", "GitHub Actions", "GitLab CI", "Jenkins"],
                    rows=[["Pipeline file", ".github/workflows/*.yml", ".gitlab-ci.yml", "Jenkinsfile"],
                          ["A group of work", "job (under jobs:)", "job, placed in stages:", "stage { ... }"],
                          ["One command", "a step (run:)", "a line under script:", "a step such as sh '...'"],
                          ["When it runs", "on: push / pull_request", "rules: and workflow:", "triggers { } or a webhook"],
                          ["Job order", "needs:", "stages: order and needs:", "stages run in order"]],
                    how_to_read="The names differ but the ideas are the same; this course shows GitHub Actions syntax."),
        key_ideas=["A workflow file has name, on and jobs.", "push, pull_request, schedule and workflow_dispatch are common triggers.",
                   "In globs, * does not match / but ** does.",
                   "paths runs when any changed file matches; paths-ignore skips only when all do."],
        mistakes=["Writing release/* and expecting it to match release/2026/12.",
                  "Thinking pull_request branches filters the branch the changes come from (it is the target branch)."],
        practice="Write the on: block for a workflow that runs on pushes to main and to hotfix branches, and on pull requests "
                 "into main, but never for changes that touch only *.md files.",
        practical=dict(task="Write the triggers of a workflow for a team's repository and a table of six example events "
                            "(branch, changed files) with whether each one starts the workflow and why.",
                       rubric=["The YAML is valid and the triggers match the team's rules",
                               "Branch and path patterns use * and ** correctly",
                               "Every row of the table gives the right result with a reason"]),
        next_link="Next you will connect jobs into a graph and share files between them.",
        quiz=[
            dict(id="cicd-i1-q1", type="single", concept="on:",
                 prompt="Which key in a GitHub Actions workflow lists the events that start it?",
                 options=["on", "jobs", "runs-on", "steps"], answer=0,
                 explanation="on: holds the triggers; jobs: holds the work."),
            dict(id="cicd-i1-q2", type="single", concept="* and **",
                 prompt="A workflow has branches: ['release/*']. Does a push to release/2026/12 start it?",
                 options=["No: * does not match /", "Yes: * matches anything", "Only if it is also a pull request",
                          "Only on Mondays"], answer=0,
                 explanation="release/* matches one level only; release/** would match release/2026/12."),
            dict(id="cicd-i1-q3", type="single", concept="pull_request branches",
                 prompt="For pull_request, what does branches: [main] filter on?",
                 options=["The branch the pull request will merge into", "The branch the changes come from",
                          "The default branch of every fork", "Tags"], answer=0,
                 explanation="For pull requests the branch filter checks the target (base) branch."),
        ],
        diagnostic=[
            dict(id="cicd-i1-d1", type="single", concept="workflow location",
                 prompt="Where do GitHub Actions workflow files live?",
                 options=[".github/workflows/ in the repository", "The repository root, named Jenkinsfile",
                          "A folder on the developer's PC", "Inside the Docker image"], answer=0,
                 explanation="Every YAML file in .github/workflows/ is a workflow."),
            dict(id="cicd-i1-d2", type="single", concept="YAML",
                 prompt="What shows nesting in a YAML file?",
                 options=["Indentation with spaces", "Curly braces only", "Semicolons", "Line numbers"], answer=0,
                 explanation="YAML uses indentation, so a wrong number of spaces changes the meaning."),
        ],
    ),
    dict(
        id="cicd-i2", title="Jobs, dependencies (needs), artifacts and caching", stage="Intermediate",
        requires=["cicd-i1"], delivery_type="syntax",
        objective="Order jobs with needs, predict which jobs run in parallel or are skipped, pass files between jobs with "
                  "artifacts, and build a cache key that changes only when the dependencies change.",
        main_idea="Jobs run in parallel on separate runners unless needs makes one wait for another. Jobs share files "
                  "through artifacts, and a cache keyed on the lockfile's hash saves time between runs.",
        explanation="A workflow's jobs each run on their own fresh runner (runs-on). Without needs they all start at the "
                    "same time. needs: [build] makes a job wait until build has succeeded; if a needed job fails or is "
                    "skipped, the waiting job is skipped too (unless it says if: always(), for example to send a report). So "
                    "needs draws a graph of jobs, and the jobs whose needs are all done can run in parallel. The steps of one "
                    "job run in order and share that job's files, but jobs do not share files: the build job uploads its "
                    "output as an artifact (actions/upload-artifact) and a later job downloads it (actions/download-artifact). "
                    "A cache keeps downloaded dependencies between runs. It is saved under a key, usually built from a hash "
                    "of the lockfile: key: npm-${{ hashFiles('package-lock.json') }}. If the lockfile has not changed, the key "
                    "is the same and the cache is restored (a hit); if a dependency changed, the key changes (a miss), the "
                    "dependencies are installed and saved under the new key. A cache only saves time and may be missing at "
                    "any moment; an artifact is a result a later job needs. A matrix runs the same job for several versions, "
                    "for example Node.js 18, 20 and 22.",
        foundation=["No needs = parallel; needs = wait for success.", "A failed need skips the jobs that wait for it.",
                    "Artifacts pass results between jobs; caches only save time."],
        challenge="A pipeline takes 14 minutes: lint (2), build (5), unit tests (4) and e2e tests (6) run one after another. "
                  "Draw a needs graph that keeps it correct and find the new total time.",
        example=dict(title="Four jobs with needs, a cache and an artifact", language="text",
                     code="jobs:\n"
                          "  lint:\n"
                          "    runs-on: ubuntu-latest\n"
                          "    steps:\n"
                          "      - run: npm run lint\n"
                          "  build:\n"
                          "    runs-on: ubuntu-latest\n"
                          "    steps:\n"
                          "      - uses: actions/checkout@v4\n"
                          "      - uses: actions/cache@v4\n"
                          "        with:\n"
                          "          path: ~/.npm\n"
                          "          key: npm-${{ hashFiles('package-lock.json') }}\n"
                          "      - run: npm ci\n"
                          "      - run: npm run build\n"
                          "      - uses: actions/upload-artifact@v4\n"
                          "        with:\n"
                          "          name: site\n"
                          "          path: dist/\n"
                          "  test:\n"
                          "    needs: [build]\n"
                          "    runs-on: ubuntu-latest\n"
                          "    steps:\n"
                          "      - uses: actions/download-artifact@v4\n"
                          "        with:\n"
                          "          name: site\n"
                          "      - run: npm test\n"
                          "  deploy:\n"
                          "    needs: [lint, test]\n"
                          "    runs-on: ubuntu-latest\n"
                          "    steps:\n"
                          "      - run: ./deploy.sh",
                     steps=["lint and build have no needs, so they start together on two runners.",
                            "build restores the npm cache when package-lock.json is unchanged, then uploads dist/ as site.",
                            "test needs build: it starts after build and downloads the site artifact.",
                            "deploy needs lint and test, so it runs last and only if both succeeded."]),
        career_examples=dict(data="Data pipelines in CI cache their Python packages and pass a built dbt project between "
                                  "the test and the deploy job as an artifact.",
                             software="Teams cut pipeline times by running lint and tests in parallel and by caching "
                                      "dependencies on the lockfile's hash."),
        key_ideas=["Jobs run in parallel unless needs orders them.", "A failed or skipped need skips the waiting job.",
                   "Artifacts carry files from one job to another.", "A cache key built from the lockfile changes only with the dependencies."],
        mistakes=["Expecting a later job to see the files the build job created, without an artifact.",
                  "Building the cache key from a file that changes on every commit, so the cache is never reused."],
        practice="Rewrite a pipeline whose jobs run one after another so that independent jobs run in parallel, and add a "
                 "cache for its dependencies.",
        practical=dict(task="Design the jobs of a workflow for a web app: lint, build, unit tests, e2e tests and deploy. Give "
                            "the needs of each job, which ones run in parallel, which artifact each job uploads or downloads, "
                            "and the cache key. Explain what happens when the unit tests fail.",
                       rubric=["needs gives a correct order with parallel jobs where possible",
                               "Artifacts carry the build output to the jobs that need it",
                               "The cache key depends only on the lockfile, and the failure case is explained"]),
        next_link="Next you will build and publish a Docker image from the pipeline, using secrets safely.",
        quiz=[
            dict(id="cicd-i2-q1", type="single", concept="parallel jobs",
                 prompt="Two jobs have no needs. How do they run?",
                 options=["In parallel, each on its own runner", "One after the other, in file order",
                          "On the same runner, sharing files", "They do not run"], answer=0,
                 explanation="Without needs, jobs start together on separate runners."),
            dict(id="cicd-i2-q2", type="single", concept="needs",
                 prompt="In the worked example, which jobs must finish before deploy starts?",
                 options=["lint, build and test (deploy needs lint and test, and test needs build)", "Only build",
                          "None: deploy starts first", "Only lint"], answer=0,
                 explanation="deploy waits for lint and test, and test itself waits for build."),
            dict(id="cicd-i2-q3", type="single", concept="cache keys",
                 prompt="Only README.md changed since the last run. Is the npm cache in the worked example restored?",
                 options=["Yes: the key depends only on package-lock.json, which did not change",
                          "No: any change makes a new key", "No: caches are never restored on main",
                          "Only if README.md is in the cache"], answer=0,
                 explanation="hashFiles('package-lock.json') gives the same hash, so the key matches the saved cache."),
        ],
        diagnostic=[
            dict(id="cicd-i2-d1", type="single", concept="artifacts",
                 prompt="How does a test job get the files that the build job produced?",
                 options=["The build job uploads them as an artifact and the test job downloads it",
                          "Jobs share one disk automatically", "Through the cache only", "They cannot get them"], answer=0,
                 explanation="Each job has its own runner, so files move between jobs as artifacts."),
            dict(id="cicd-i2-d2", type="single", concept="skipped jobs",
                 prompt="test needs build, and build fails. What happens to test?",
                 options=["It is skipped", "It runs anyway", "It runs twice", "It fails with the same error"], answer=0,
                 explanation="A job runs only when everything it needs has succeeded."),
        ],
    ),
    dict(
        id="cicd-i3", title="Building and publishing a Docker image safely", stage="Intermediate",
        requires=["cicd-b2", "cicd-i2"], delivery_type="procedure",
        objective="Build, test and push a Docker image from a pipeline, tag it with the commit, push only from main, and keep "
                  "registry credentials in secrets.",
        main_idea="The pipeline builds one image per commit, tags it with the commit SHA, tests it, and pushes it from main "
                  "only, using a secret for the registry login. The image that passed the tests is the one deployed.",
        explanation="From the Docker skill you need two ideas: docker build -t name:tag . builds an image from the Dockerfile "
                    "(docker-i1), and an image reference has the form registry/repository:tag (docker-b1). A pipeline for a "
                    "containerised app checks out the code, builds the image, runs the tests (in the image or before building), "
                    "logs in to the registry and pushes. Tag each image with something that identifies the exact code: the "
                    "commit SHA, often its first 7 characters (ghcr.io/acme/shop:3f2a9c1), plus a version tag such as 1.4.0 "
                    "for releases; latest alone does not tell you what is running. Pull requests build and test the image but "
                    "do not push it; only main pushes, with a condition such as if: github.ref == 'refs/heads/main'. Secrets: "
                    "registry passwords and tokens are stored as encrypted secrets in the CI tool and used as ${{ "
                    "secrets.NAME }}; they never appear in the workflow file, the Dockerfile or the log (CI tools mask them in "
                    "logs). Give the workflow's token only the permissions it needs (for example contents: read and packages: "
                    "write), and pin third-party actions to a version. Build once and promote: the same image, with the same "
                    "tag, moves from testing to staging to production, because a new build could differ from what was tested.",
        foundation=["Build, test, log in, push: in that order.", "Tag with the commit SHA; push only from main.",
                    "Passwords live in secrets, never in files or logs."],
        challenge="A teammate wants to build a fresh image for production from the same commit after it passed staging. "
                  "Explain the risk and what you would do instead.",
        example=dict(title="A workflow that pushes a SHA-tagged image from main only", language="text",
                     code="on:\n"
                          "  push:\n"
                          "    branches: [main]\n"
                          "  pull_request:\n"
                          "    branches: [main]\n"
                          "permissions:\n"
                          "  contents: read\n"
                          "  packages: write\n"
                          "jobs:\n"
                          "  image:\n"
                          "    runs-on: ubuntu-latest\n"
                          "    steps:\n"
                          "      - uses: actions/checkout@v4\n"
                          "      - run: docker build -t ghcr.io/acme/shop:${GITHUB_SHA::7} .\n"
                          "      - run: docker run --rm ghcr.io/acme/shop:${GITHUB_SHA::7} npm test\n"
                          "      - if: github.ref == 'refs/heads/main'\n"
                          "        uses: docker/login-action@v3\n"
                          "        with:\n"
                          "          registry: ghcr.io\n"
                          "          username: ${{ github.actor }}\n"
                          "          password: ${{ secrets.GITHUB_TOKEN }}\n"
                          "      - if: github.ref == 'refs/heads/main'\n"
                          "        run: docker push ghcr.io/acme/shop:${GITHUB_SHA::7}\n\n"
                          "Commit 3f2a9c1d8e47b05a6c9e2f1d0b8a7c6e5d4f3a2b on main -> pushes ghcr.io/acme/shop:3f2a9c1",
                     steps=["The image is built and tagged with the first 7 characters of the commit SHA.",
                            "The tests run inside the image that was just built.",
                            "On a pull request the two if: conditions are false, so nothing is logged in or pushed.",
                            "On main the login uses a secret, and the tested image is pushed with its SHA tag."]),
        career_examples=dict(data="Data teams publish their pipeline images with SHA tags, so a scheduled job can always be "
                                  "traced back to the exact code it ran.",
                             software="Release engineers promote one tested image through staging and production and roll "
                                      "back by redeploying an earlier SHA tag."),
        key_ideas=["Build, test, then push the same image.", "Tag images with the commit SHA (and a version on releases).",
                   "Push only from main; pull requests just build and test.", "Credentials are secrets with the least permissions needed."],
        mistakes=["Writing a registry password in the workflow file, where everyone with read access can see it.",
                  "Building a new image for production instead of promoting the one that passed the tests."],
        practice="Write the steps of a job that builds, tests and pushes an image for a small API, with a condition so that "
                 "pull requests never push.",
        practical=dict(task="Write a workflow that builds a Docker image for an app, runs its tests in the image, and pushes "
                            "it to a registry from main only, tagged with the commit SHA. Use a secret for the login, set the "
                            "permissions, and explain how you would roll back.",
                       rubric=["The steps are in the right order and the image is tagged with the commit SHA",
                               "Push and login run only on main, and the password comes from a secret",
                               "The rollback uses an earlier image tag, not a rebuild"]),
        next_link="Next you will release the image to users with deployment strategies and measure delivery with DORA metrics.",
        quiz=[
            dict(id="cicd-i3-q1", type="single", concept="SHA tags",
                 prompt="Why tag images with the commit SHA?",
                 options=["Each image points to the exact code it was built from", "SHA tags make images smaller",
                          "Registries refuse other tags", "So latest is always updated"], answer=0,
                 explanation="The SHA identifies the commit, so you always know what an image contains."),
            dict(id="cicd-i3-q2", type="single", concept="secrets",
                 prompt="Where should the registry password go?",
                 options=["In the CI tool's encrypted secrets, used as ${{ secrets.NAME }}", "In the workflow file",
                          "In the Dockerfile with ENV", "In the README"], answer=0,
                 explanation="Secrets are encrypted, masked in logs and never stored in the repository."),
            dict(id="cicd-i3-q3", type="single", concept="push only from main",
                 prompt="In the worked example, what happens on a pull request into main?",
                 options=["The image is built and tested but not pushed", "The image is pushed with the tag latest",
                          "Nothing runs", "Only the login step runs"], answer=0,
                 explanation="Both the login and the push have if: github.ref == 'refs/heads/main', which is false for a "
                             "pull request."),
        ],
        diagnostic=[
            dict(id="cicd-i3-d1", type="single", concept="order",
                 prompt="Which of these comes first in the pipeline?",
                 options=["Build the image", "Push the image", "Deploy the image", "Delete the old image"], answer=0,
                 explanation="You can only test and push an image after it has been built."),
            dict(id="cicd-i3-d2", type="single", concept="build once",
                 prompt="Why deploy the image that passed the tests instead of building a new one?",
                 options=["A new build could differ from what was tested", "Building after testing is not allowed",
                          "Registries keep only one image", "To use the latest tag"], answer=0,
                 explanation="Promoting the same image means production runs exactly what was tested."),
        ],
    ),
    dict(
        id="cicd-a1", title="Deployments: environments, strategies, rollback and DORA metrics", stage="Advanced",
        requires=["cicd-i3"], delivery_type="concept",
        objective="Compare recreate, rolling, blue-green and canary deployments, plan a rollback, and calculate DORA "
                  "metrics such as the change failure rate.",
        main_idea="How you release decides how many users a bad version can reach and how fast you can undo it. DORA metrics "
                  "measure how often and how safely a team delivers.",
        explanation="The same image moves through environments, usually staging and then production; an environment can "
                    "require an approval (continuous delivery) and has its own secrets and settings. Strategies: recreate "
                    "stops the old version and then starts the new one, which is simple but causes downtime. A rolling update "
                    "replaces the instances in batches (10 instances, 2 at a time, means ceil(10 / 2) = 5 batches) while the "
                    "rest keep serving, so old and new versions run side by side for a while. Blue-green runs two full "
                    "environments: the new version is started in green, tested, and then all traffic is switched from blue to "
                    "green at once; rollback is switching back, but you pay for both while they run. A canary release sends a "
                    "small share of traffic, for example 5%, then 25%, then 100%, to the new version while watching error rates "
                    "and latency, and stops as soon as they rise. Feature flags separate deploying code from releasing a "
                    "feature to users. Health checks decide whether a new instance gets traffic. Rollback means deploying the "
                    "previous image tag again, which is why tags must identify versions; database changes must stay backward "
                    "compatible so the old version still works after a rollback. The DORA research program measures delivery "
                    "with four metrics: deployment frequency, lead time for changes, change failure rate (deployments that "
                    "caused a failure divided by all deployments) and the time to restore service after a failure.",
        foundation=["Rolling = batches; blue-green = switch all at once; canary = a small share first.",
                    "Rollback = deploy the previous tag again.",
                    "Change failure rate = failed deployments / all deployments."],
        challenge="A payment service must never be fully down and a bad release must reach as few users as possible. Choose a "
                  "strategy, give its steps and the signals that would stop it.",
        example=dict(title="A rolling update, a canary that stops, and one month of DORA data", language="text",
                     code="Rolling update: 12 instances, at most 3 replaced at a time\n"
                          "  batch 1: instances 1-3\n"
                          "  batch 2: instances 4-6\n"
                          "  batch 3: instances 7-9\n"
                          "  batch 4: instances 10-12   -> 4 batches\n\n"
                          "Canary: 5% -> 25% -> 50% -> 100% of traffic, error-rate limit 1%\n"
                          "  at 5%: error rate 0.4%   -> continue\n"
                          "  at 25%: error rate 4.8%  -> stop, send all traffic back to the old version\n\n"
                          "November: 40 deployments, 6 caused a failure\n"
                          "  change failure rate = 6 / 40 = 15%",
                     steps=["12 instances replaced 3 at a time need ceil(12 / 3) = 4 batches.",
                            "The canary passes at 5% but breaks the 1% error-rate limit at 25%, so it stops there.",
                            "Only a quarter of the traffic saw the bad version, and rolling back is just moving traffic back.",
                            "6 of 40 deployments caused a failure, so the change failure rate is 15%."]),
        career_examples=dict(data="Teams roll out a new recommendation model as a canary to a few percent of users and "
                                  "compare its metrics before sending everyone to it.",
                             software="Site reliability engineers choose the deployment strategy per service and report "
                                      "DORA metrics to show whether delivery is getting faster and safer."),
        visual=dict(kind="table", caption="Deployment strategies",
                    columns=["Strategy", "Downtime", "Users exposed to a bad version", "Rollback"],
                    rows=[["Recreate", "yes", "all", "redeploy the old version"],
                          ["Rolling", "no", "a growing share", "roll back batch by batch"],
                          ["Blue-green", "no", "all, after the switch", "switch traffic back (fast)"],
                          ["Canary", "no", "a small share first", "move the small share back (fast)"]],
                    how_to_read="Canary limits who sees a bad version; blue-green makes the switch and the rollback instant."),
        key_ideas=["Rolling replaces instances in batches.", "Blue-green switches all traffic between two environments.",
                   "Canary sends a small share of traffic first and watches the metrics.",
                   "DORA: deployment frequency, lead time, change failure rate, time to restore."],
        mistakes=["Running a database change that the previous version cannot work with, so a rollback breaks the app.",
                  "Calling a release a canary without watching any metric that could stop it."],
        practice="For 20 instances replaced 5 at a time, list the batches; then calculate the change failure rate for 25 "
                 "deployments with 2 failures.",
        practical=dict(task="Write a release plan for a web shop's checkout service: the environments, the deployment "
                            "strategy and its steps, the metrics and limits that stop the release, and the rollback. Add "
                            "the DORA metrics you would report each month and how you would calculate them.",
                       rubric=["The strategy fits the service and its steps are concrete",
                               "Stop conditions and the rollback (an earlier image tag) are defined",
                               "The DORA metrics are named and calculated correctly"]),
        next_link="In the Software Developers roadmap, CI/CD comes after Git and Docker and before Kubernetes.",
        quiz=[
            dict(id="cicd-a1-q1", type="single", concept="blue-green",
                 prompt="What makes rollback fast in a blue-green deployment?",
                 options=["The old environment is still running, so traffic is switched back",
                          "The database is deleted", "Only 5% of users are affected", "Instances are replaced one by one"],
                 answer=0, explanation="Blue keeps running until you are sure about green, so going back is one switch."),
            dict(id="cicd-a1-q2", type="single", concept="canary",
                 prompt="What is a canary release?",
                 options=["Sending a small share of traffic to the new version first and watching it",
                          "Releasing on a fixed weekday", "Running two full environments", "Deploying without tests"],
                 answer=0, explanation="The small share acts as an early warning before everyone gets the new version."),
            dict(id="cicd-a1-q3", type="single", concept="rolling batches",
                 prompt="A rolling update replaces 20 instances, 4 at a time. How many batches does it take?",
                 options=["5", "4", "20", "80"], answer=0, explanation="ceil(20 / 4) = 5 batches."),
        ],
        diagnostic=[
            dict(id="cicd-a1-d1", type="single", concept="change failure rate",
                 prompt="There were 50 deployments, and 5 of them caused a failure. What is the change failure rate?",
                 options=["10%", "5%", "45%", "50%"], answer=0, explanation="5 / 50 = 10%."),
            dict(id="cicd-a1-d2", type="single", concept="rollback",
                 prompt="What is the simplest rollback when every image is tagged with its commit?",
                 options=["Deploy the previous image tag again", "Rebuild the old code from memory", "Delete the registry",
                          "Wait for the next release"], answer=0,
                 explanation="The previous tag is the exact image that ran before, so redeploying it restores that version."),
        ],
    ),
]
