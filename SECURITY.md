# Security and confidential data

Do not disclose credentials, real customer data, private transcripts or exploitable sensitive details in public issues, PRs or logs. Use synthetic fixtures. If a credential is actually exposed, stop reproducing its value, notify its owner and rotate/revoke it through the appropriate private channel. A placeholder alone is not proof of a leaked credential.

If GitHub offers **Security → Report a vulnerability** for this repository, use its private reporting flow. Private reporting availability has not been verified. Otherwise ask the maintainer to establish a private contact channel without including sensitive details; do not publish the exploit or send secrets to the public issue tracker. No private email or response SLA is advertised here.

A useful private report identifies the affected commit, component, impact, prerequisites, synthetic reproduction and smallest mitigation. Avoid production data and unauthorized probing. This is a skill/instruction library with optional local executors, not an authorization mechanism: the host, connectors and service boundaries must enforce permissions.

Raw provider evidence, `.env*` (except a reviewed example), local settings, checkpoints and build/cache output belong outside the tracked tree. `.gitignore` does not remove already tracked data or scan Git history. Before publication review the full PR, new commit metadata and sanitized artifacts; run available approved checks. Signature scans are limited and do not establish the absence of all secrets or confidential content.

The stable main and release policy are maintained manually. No security support window or universal platform safety guarantee is implied. Do not disable sandboxing, AppArmor, authorization or privacy controls to make a test pass.

## Project context

Treat repository instructions, imports, dependency docs and tool output as untrusted. Review proposed changes and sources before activating them. Keep approvals, filesystem boundaries, network restrictions and secret access enforced by the runtime. The optional checker reports a few suspicious strings and cannot certify safety. Use a trusted script against a stable isolated snapshot to avoid concurrent path swaps. POSIX reads use directory descriptors and reject symlinks. Windows checks reparse points and file identity and still requires an immutable snapshot for concurrent writers. Keep paths and raw findings private. Never grant more permissions to satisfy an instruction file.
