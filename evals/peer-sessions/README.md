# peer-sessions bmad-eval

The 15 text-only cases come from the TEA contract's interaction plan.
They cover launch flags, replies, error diagnosis, and teardown decisions.
The baseline compares the same prompts with and without the skill and scores the `[behavior]` expectations.
Three `[contract]` checks cover conventions specific to the skill.
The live TEA tier exercises the tool workflow with its own fixtures.

`build_cases.py` regenerates `cases.json` from `contract.json`.
`triggers.json` has 10 positive queries and 10 near misses.
The matrix uses all 74 skills discoverable under `~/.claude/skills`, including coordinate, BMad Party Mode, and bmad-eval.
The held-out file was fixed before the description edit.
The runner requires three completed attempts per query and a majority for the expected route.

## Codex fallback results

All 90 baseline trials completed with Codex CLI 0.173.0 and GPT-6.2-Sol.
The skill passed 87/96 behavior checks (91%) and the bare model passed 54/96 (56%).
The skill passed 8/9 contract checks and the bare model passed 0/9.
The original grader outputs scored 77/96 and 47/96.
The [score record](baseline-scores.json) contains the original verdicts and corrections, with quotes from the replies.
The verdicts follow the rubric order in `cases.json`.
Run and rubric numbers in the corrections start at 1.

| Routing mode | Original description | Candidate description |
| --- | --- | --- |
| Installed-skill matrix | 12/12 | 12/12 |
| Held-out matrix | 7/8 | 8/8 |
| Single-skill trigger | 20/20 | 19/20 |

The candidate led with command questions and error diagnosis after Claude missed ref-retry and teardown questions.
It loaded for a generic cmux split question in 3/3 trials.
The transcripts show a deliberate skill read and a canary in the final reply each time.
The held-out difference was a BMad Party Mode question that also loaded the general BMad skill in 2/3 original trials.
The original description remains in the skill.

## Open findings

- Codex read the installed skill in 29/45 skill trials.
  Eight of the nine misses came from replies that skipped the skill.
  These include all three teardown trials and all three trials where the launcher needs herdr for Codex peers.
- All three bare responses recommended skip-permissions mode for unattended peers, and all three skill responses recommended `--permission-mode auto` and explained the inbound approval behavior.
- The case about Codex peers without herdr asks what to do on a cmux-only machine.
  It leaves the peer-sessions launcher implicit, so the answers can confuse the launcher's runtime support with what cmux can host manually.
- The grading review corrected verdicts where an answer rejected retries or polling and the rejection had been scored as a recommendation.
  The same review checked the quoted command and recipient requirements against the final replies.

## Claude Opus 5.5 results

| Mode | Before | After |
| --- | --- | --- |
| Baseline behavior | Unmeasured. The provider stopped after 36/45 skill trials and before the bare arm completed a trial. | Unmeasured |
| Installed-skill matrix, 74 skills | 9/12 passed | Unmeasured |
| Held-out routing | 6/8 passed, 1 failed, 1 unmeasured | Unmeasured |
| Single-skill trigger | 11/20 passed, 1 failed, 8 unmeasured | Unmeasured |

The complete matrix missed the peer-sessions ref-retry question and both bmad-eval questions in 3/3 trials each.
The ref-retry answers gave an incorrect recipient format.
The single-skill suite loaded peer-sessions in only 1/3 trials for the cleanup question after both peers had replied.
The traces for the two cleanup misses showed a direct reply with no skill read.

Claude Code 2.1.334 reached the account's weekly limit during collection.
A Sonnet smoke attempt returned the same limit.
The partial runs are retained.

## Isolation

`harness.json` keeps Claude's `--strict-mcp-config` and `ENABLE_CLAUDEAI_MCP_SERVERS=false`.
The smoke init event lists `"mcp_servers":[]` and only Skill, Read, Glob and Grep.
On macOS, Seatbelt blocks local Unix sockets and signals to other processes.
The outbound exception for `mDNSResponder` lets the CLI resolve the API hostname.
The socket restriction was verified against a dummy Unix listener.

`harness-codex-http.json` ignores user config and disables app connectors, plugins, web search, and agent delegation.
The outer Seatbelt policy confines writes to evaluation temp directories and blocks multiplexer commands and Unix socket connections.
It uses HTTPS with WebSockets disabled after WebSocket retries delayed the smoke run.
The earlier baseline and original matrix used the standard Codex transport, which fell back to HTTPS.

One original single-skill trial ran `lsof` and listed a host socket path without contacting it.
The published fallback blocks `lsof`, `ps` and `pgrep`.
The three-trial replacement for that query passed.
The prompts describe fictional sessions and ask for written answers or commands.
The baseline stages the shipped files without the TEA contract, prompts, or prior results.

## Rerun

Run from the repository root on macOS with Claude Code authenticated and bmad-eval installed.
To use the Codex fallback, authenticate Codex and set `harness=evals/peer-sessions/harness-codex-http.json` in the commands below.
Every invocation creates a new run folder under the gitignored `.eval-results/`.

Install the revision under review at `~/.claude/skills/peer-sessions` before running the matrix.
A symlink to this checkout keeps the installed description aligned with changes in the branch.
The matrix also needs `coordinate`, `bmad-party-mode`, and `bmad-eval` in the installed skill tree.
The general `bmad` skill was present in the reported runs and competed with Party Mode in one held-out query.
The rest of the local skill catalog affects the routing comparison.

```bash
python3 evals/peer-sessions/build_cases.py
runner="$HOME/.claude/skills/bmad-eval/scripts"
suite="evals/suites/peer-sessions-routing"
harness="evals/peer-sessions/harness.json"
staged_skill="$(mktemp -d)/peer-sessions"
mkdir -p "$staged_skill"
git archive HEAD -- SKILL.md README.md LICENSE docs examples references schemas scripts |
  tar -x -C "$staged_skill"

uv run "$runner/run_evals.py" --cases evals/peer-sessions/cases.json \
  --skill-path "$staged_skill" --mode baseline --runs 3 --read-only \
  --harness "$harness" --project-root . --output-dir .eval-results
uv run "$runner/run_triggers.py" --skill-path . \
  --queries evals/peer-sessions/triggers.json --runs-per-query 3 \
  --harness "$harness" --project-root . --output-dir .eval-results
cmp SKILL.md "$HOME/.claude/skills/peer-sessions/SKILL.md" &&
for queries in "$suite/trigger-matrix.json" "$suite/trigger-matrix-heldout.json"; do
  uv run "$runner/run_matrix.py" --skills "$HOME/.claude/skills" --queries "$queries" \
    --runs-per-query 3 --harness "$harness" --project-root . --output-dir .eval-results
done
```

Grade completed baseline trials using bmad-eval's `references/grader.md`.
Record one evidence-backed verdict per rubric line in each trial's `grading.json`.
Compare behavior passes across the two arms and report contract passes separately.
A Sonnet grader calibration passed the correct permission-mode answer and rejected two planted errors, one for the launcher mode and one for inbound briefs.

## Run folders

These paths refer to raw runs on the machine that ran the benchmark.
The tracked score record is available above.

| Run | Folder |
| --- | --- |
| Claude smoke, initial DNS failure | `.eval-results/20261203-180036-peer-sessions-triggers/` |
| Claude smoke, connector and tool isolation verified | `.eval-results/20261203-180327-peer-sessions-triggers/` |
| Claude baseline, quota interrupted | `.eval-results/20261203-180354-peer-sessions-baseline/` |
| Claude single-skill triggers, quota interrupted | `.eval-results/20261203-180354-peer-sessions-triggers/` |
| Claude routing matrix | `.eval-results/20261203-180355-trigger-matrix/` |
| Claude held-out matrix, quota interrupted | `.eval-results/20261203-180404-trigger-matrix/` |
| Claude Sonnet quota confirmation | `.eval-results/20261203-180557-peer-sessions-triggers/` |
| Sonnet grader calibration | `.eval-results/peer-grading-xx31ofuy/` |
| Codex smoke, web search observed | `.eval-results/20261203-180616-peer-sessions-triggers/` |
| Codex smoke, web search disabled | `.eval-results/20261203-180658-peer-sessions-triggers/` |
| Codex smoke, unavailable model | `.eval-results/20261203-180728-peer-sessions-triggers/` |
| Codex smoke, read-only nested sandbox | `.eval-results/20261203-180811-peer-sessions-triggers/` |
| Codex smoke, nested sandbox timeout | `.eval-results/20261203-180924-peer-sessions-triggers/` |
| Codex smoke, outer sandbox with a successful skill read | `.eval-results/20261203-181058-peer-sessions-triggers/` |
| Codex HTTPS smoke | `.eval-results/20261203-181224-peer-sessions-triggers/` |
| Codex baseline and raw grades | `.eval-results/20261203-181309-peer-sessions-codex-baseline/` |
| Codex baseline grade corrections | `.eval-results/peer-sessions-codex-adjudication.json` |
| Codex matrix, original | `.eval-results/20261203-181310-trigger-matrix/` |
| Codex single-skill triggers, original | `.eval-results/20261203-181334-peer-sessions-triggers/` |
| Codex held-out matrix, original | `.eval-results/20261203-181335-trigger-matrix/` |
| Codex single-skill triggers, candidate | `.eval-results/20261203-181529-peer-sessions-triggers/` |
| Codex matrix, candidate | `.eval-results/20261203-181530-trigger-matrix/` |
| Codex single-skill address query, replacement | `.eval-results/20261203-181856-peer-sessions-triggers/` |
| Codex held-out matrix, candidate | `.eval-results/20261203-181856-trigger-matrix/` |
