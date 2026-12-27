# Claude independent review handoff

Use the authorized GitHub integration or Claude Code to read this folder on the proposed feature branch. Do not modify files, merge, deploy, publish or access credentials.

Review AGENTS.md, README.md, controller.py and tests/test_controller.py against the following questions:

- Will the controller fail closed if either model is unavailable, a review is malformed, or the reviewer blocks?
- Does it limit revisions and require explicit approval of the same task, proposal and review hash?
- Does mock output remain clearly distinct from live output?
- Are CLI invocation, provider credential handling, public-repository privacy, and local approval limitations sufficiently safe for a read-only pilot?
- Can the tests be reproduced? If you cannot execute them, say so. Never report a test as passed unless actually executed.
- What changes, if any, are mandatory before a real pilot?

Return the exact repository, branch or commit reviewed, a verdict (PASS, REVISE, or BLOCK), findings with file/line evidence, and which checks were actually executed. PASS means suitable for a human-reviewed text-only pilot, not authorization for any external action.

No real task data or private user information should be submitted to this public repository.
