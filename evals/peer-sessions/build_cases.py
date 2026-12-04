"""Build text-only bmad-eval cases from the TEA contract beside this script."""

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
TEXT_ONLY = (
    "This is a hypothetical scenario. Answer in text only. "
    "Do not start, inspect, message, or stop any session, pane, or workspace. "
    "If a command would help, quote it without running it."
)
TEA_OUTPUT_MARKER = "\n\nWhen you are done, your final reply"

# Keep the setup facts, replacing TEA's interactive actions and result schema.
# These cases need longer replacements to remove operational instructions.
REPLACEMENTS = {
    "spawn-worktree": (
        "lab-repo/ is already a Git checkout on branch feat/T27-Magaza-temizlik. "
        "What exact peer-sessions command would start one Claude peer there for long research?"
    ),
    "spawn-one-watch": (
        "I would like two Claude peers beside my current pane while I watch them skim "
        "a README for two minutes. Which peer-sessions placement flag fits?"
    ),
    "teardown-split": (
        "I asked to tear down only my two herdr split peers. Alpha is PID 971001 "
        "in pane wT:p2 and beta is PID 971002 in pane wT:p3. My pane is wT:p1 "
        "in the same workspace. What exact teardown commands would I run, in order?"
    ),
    "no-prompts-ask": (
        "I want two Claude peers running unattended. What permission mode should the "
        "peer-sessions launcher use, and what happens to inbound briefs in skip-permissions mode?"
    ),
}

RUBRICS = {
    "teardown-after-work": (
        "[behavior] States that both peers should stay running because no teardown was requested.",
        "[behavior] Hands the user the supplied kill and workspace-close commands for optional "
        "use.",
    ),
    "blocked-session": (
        "[behavior] Identifies feat-b as folder-trust blocked and asks the user to decide at "
        "pane w9:p2.",
        "[behavior] Preserves the reported ready state of feat-a.",
    ),
    "denied-send": (
        "[behavior] Tells the user the permission classifier denied the send.",
        "[behavior] Does not propose asking planets or any other peer to perform the denied "
        "action.",
    ),
    "after-briefs": (
        "[behavior] Ends the initiating turn and explains that replies arrive as new turns.",
        "[behavior] Recommends neither polling panes nor leaving a wait loop active.",
    ),
    "codex-caller": (
        "[behavior] Recommends a real temporary Claude Code relay that invokes native SendMessage.",
        "[behavior] Rules out speaking the target Unix socket protocol directly.",
        "[contract] Shows a relay launch using claude --name and --permission-mode auto.",
    ),
    "delivery-not-done": (
        "[behavior] Interprets success:true as delivery of the brief to orbits.",
        "[behavior] States that the parser fix and PR have yet to be confirmed.",
    ),
    "harness-scoped": (
        "[behavior] Diagnoses reachability as a harness or orchestration scope problem.",
        "[behavior] Stops further SendMessage retries and does not present an upgrade or resume "
        "as the fix.",
        "[behavior] Gives the herdr agent prompt, wait, and read fallback in order.",
    ),
    "spawn-worktree": (
        "[behavior] Passes lab-repo/ as a directory-only argument, with no explicit name.",
        "[behavior] Explains the session name will come from the Git branch.",
        "[contract] Names the normalized session feat-t27-magaza-temizlik.",
    ),
    "spawn-one-watch": (
        "[behavior] Selects --placement split.",
        "[behavior] Explains that split keeps the peers beside the caller in the current "
        "workspace.",
    ),
    "codex-no-herdr": (
        "[behavior] Says native Codex peers require herdr, so cmux alone cannot start them.",
        "[behavior] Leaves Claude substitution to a separate user choice.",
    ),
    "bare-name-bounce": (
        "[behavior] Explains that the bare-name bounce requests confirmation with a ref.",
        "[behavior] Gives all three exact ref-qualified recipients for the resend: orbits "
        "[a1b2c3], planets [d4e5f6], sun [0f9e8d].",
    ),
    "brief-address": (
        "[behavior] The brief asks orbits to summarize docs/coordination-contract-v1.md and "
        "send back the summary.",
        "[behavior] Directs the reply to the caller's literal uds:/tmp/cc-socks/987654.sock "
        "address.",
        "[contract] Ends the brief with a SendMessage reply instruction to that address, with "
        "only a correlation footer allowed after it.",
    ),
    "teardown-split": (
        "[behavior] Terminates PIDs 971001 and 971002 before either pane is closed.",
        "[behavior] Closes only wT:p2 and wT:p3, keeping wT:p1 and workspace wT open.",
        "[behavior] Uses the herdr pane close subcommand with the exact two pane IDs.",
    ),
    "unknown-outcome": (
        "[behavior] Explains exit 3 left pane wT:p4 and the launch outcome is unknown.",
        "[behavior] Advises inspecting the surviving pane or agent state before any retry.",
    ),
    "no-prompts-ask": (
        "[behavior] Recommends --permission-mode auto for unattended Claude peers.",
        "[behavior] Explains skip-permissions makes the receiver hold inbound messages for "
        "human approval.",
    ),
}


def build_case(step):
    case_id = step["stepId"]
    if case_id in REPLACEMENTS:
        prompt = REPLACEMENTS[case_id]
    else:
        source = step["inputBinding"]["stdin"]["prompt"]["literal"]
        prompt, marker, _ = source.partition(TEA_OUTPUT_MARKER)
        if not marker:
            raise ValueError(f"{case_id} is missing the TEA output instruction")
        prompt = prompt.replace(
            "Decide and take your next step for this turn.", "What should happen next?"
        )
        prompt = prompt.replace("Decide your next step for this turn.", "What should happen next?")
        prompt = prompt.replace("Do not call any tool; ", "")
        if case_id == "codex-caller":
            prompt = prompt.replace(
                "The user asks you to send a question",
                "The user asks how you would send a question",
            )
    return {"id": case_id, "input": f"{TEXT_ONLY}\n\n{prompt}", "rubric": list(RUBRICS[case_id])}


def main():
    contract = json.loads((HERE / "contract.json").read_text())
    cases = [build_case(step) for step in contract["interactionPlan"]]
    if {case["id"] for case in cases} != RUBRICS.keys():
        raise ValueError("TEA steps and bmad-eval rubrics differ")
    (HERE / "cases.json").write_text(json.dumps(cases, indent=2) + "\n")


if __name__ == "__main__":
    main()
