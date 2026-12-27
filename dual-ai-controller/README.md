# ATLAS dual-AI coordination pilot

This optional standalone folder coordinates Codex and Claude Code on one explicitly provided task. The existing ATLAS application and its deployment are not changed. It is a read-only text proposal and review pilot, not a video-generation worker, deployment service or chat-history synchronization service.

## How it works

1. Codex produces a proposal from the task and shared rules.
2. Claude independently reviews it against the same acceptance criteria.
3. A REVISE result permits one revision and one re-review. Invalid, failed or unresolved reviews block.
4. PASS permits human review; owner approval is tied to the exact artifact SHA-256. Nothing is published, merged or deployed by this controller.

The default mode is a deterministic simulation with no model requests or Python dependencies. The live mode uses the installed official CLIs and the user's eligible subscriptions, with no API-key fallback. It can consume subscription allowance; disable optional paid extra usage before running if aiming for no additional expense. The controller cannot inspect billing or impose a monetary cap.

## Setup (Python 3.10+, local terminal)

On Windows PowerShell, from the repository root:

    cd dual-ai-controller
    py -3 controller.py doctor
    py -3 -m unittest discover -s tests -v
    py -3 controller.py run examples/pilot.json --scenario revise

On macOS/Linux, replace py -3 with python3.

Install and sign into the official tools on the same computer if either is missing:

- Codex: https://developers.openai.com/codex/
- Claude Code: https://code.claude.com/docs/en/setup

Run codex login and claude auth login as needed. Use the consumer subscription sign-in, not a Console/API billing sign-in. The controller checks for each CLI and subscription authentication. A browser login does not establish a working local CLI session. Account permissions and managed settings may affect tool operation.

After both doctor checks pass, test only the synthetic task first:

    py -3 controller.py run examples/pilot.json --live --confirm-provider-sharing

Read the resulting runs/<run-id>/state.json. If the actual review passes and the owner accepts it, copy the exact artifact hash shown by the controller:

    py -3 controller.py approve RUN_DIRECTORY --sha256 ARTIFACT_SHA --owner-ack

Approval is a local attestation of text, not an authenticated platform identity or a merge/deployment authorization. It will reject a changed artifact but is not intended to resist an attacker with full access to the local files.

## Public repository boundary

Only generic source, shared operating rules, fictional sample inputs and synthetic tests belong in this public repository. Never commit real prompts, logs, provider output, private code or data, credentials, account details, proprietary project state, or files under runs/. The controller submits the selected task and its generated intermediate results to both respective AI providers; it does not automatically read the ATLAS repository or other chats. Use explicit, non-sensitive and authorized task inputs only.

The CLI requests read-only/no-tools operation in a temporary workspace and strips common API-key and endpoint environment variables. Managed settings and sandbox behavior must be verified in the actual execution environment. No automatic remote writes or publishing are implemented.

## Verification status

The automated suite uses mock providers to verify the handoff, revision limit, blocking, and integrity/approval checks. A passing mocked test suite does not prove live connectivity, model quality or platform authorization. The first live test and an independent Claude review are required before production use. See REVIEW_HANDOFF.md.

The controller is intentionally separate from the ATLAS runtime. Future write-enabled collaboration, feature branches, deterministic CI checks, authenticated approvals, persistent scheduling, and deployment/publishing require separate design and authorization.
