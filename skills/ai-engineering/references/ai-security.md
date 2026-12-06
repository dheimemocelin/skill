# AI security

Read when an AI system handles untrusted input, private data, several customers, tools with side effects, or autonomous actions. Size the effort to the risk: an internal summarizer with no tools needs a short checklist; an agent that can send, pay or delete needs a threat model.

## Threat model, proportional to risk

List, for the main flows:

1. **Assets:** data (personal, confidential, credentials), actions (write, send, pay, delete, deploy), money and reputation.
2. **Entry points for untrusted content:** user input, uploaded files, retrieved documents, web pages, emails, tool and API results, other agents, memory.
3. **Trust boundaries:** where content or control moves between users, tenants, services, models and tools.
4. **Threats per boundary:** prompt injection (direct and indirect), data exfiltration (through answers, links, images, tool arguments), privilege escalation through tools, cross-tenant leakage, denial of wallet (runaway loops and costs), poisoned knowledge or memory, unsafe or harmful output, supply chain (models, packages, MCP servers, plugins).
5. **Controls and the test that proves each one.** Unproven controls are listed as open risks.

Revisit the model when a new tool, data source, tenant model or autonomy level is added.

## Prompt injection

Assume any untrusted text can contain instructions, and that no prompt wording fully prevents it. Controls that work are architectural:

- Keep untrusted content in labelled data sections; it never changes instructions or permissions.
- The model proposes, code disposes: validate every tool call against an allow-list, argument schema and the end user's permissions on the server.
- Give the agent that reads untrusted content no dangerous tools, or split reading and acting into separate steps with a validated, structured hand-off.
- Require human approval for consequential actions, showing the exact action and arguments.
- Limit exfiltration channels: no arbitrary URLs, rendered remote images or outbound calls to unapproved domains.
- Test with adversarial cases in the eval set (instructions hidden in documents, tool results and file names).

Detection classifiers and output filters help as an extra layer; never rely on them alone.

## Tenant isolation and access control

- Carry the authenticated user and tenant through every call. Tools, retrieval and memory filter by them on the server, before ranking or generation.
- Separate indexes, namespaces or row-level filters per tenant, and test cross-tenant queries to prove they return nothing.
- Caches, memory and logs are keyed and scoped by tenant; never share a cache entry across tenants or permission sets.
- The tenant and user come only from verified token claims. Session IDs are built on the server; client-sent tenant or session values are ignored.
- Agents act with the user's delegated rights, or with a dedicated identity with least privilege, never a shared admin credential. Use short-lived, scoped tokens.

## Least privilege and effect limits

Classify each tool: read, write, external effect, destructive. Grant the narrowest set per agent and per step. Add budgets: maximum steps, tokens, cost, tool calls and records changed per run, plus rate limits per user. Use dry-run, preview or draft modes, idempotency keys and an audit trail for every effect. Prefer reversible actions; irreversible ones need approval.

## Audit and supply chain

Keep an append-only audit trail of effects and approvals, bound to the exact action, arguments and approver; reject stale approvals. Pin and review models, packages, tool servers and plugins like any dependency, and record their provenance.

## Data protection

Minimize what enters prompts, context, memory and traces. Mask or tokenize personal data where the task allows. Know each provider's retention, training use and region, and use the approved ones only. Apply retention and deletion to logs, traces, eval datasets and memory, including derived embeddings. Credentials come from the secret store and never reach the model. Assume exceptions, traces and logs can contain sensitive data, and prove redaction with tests that inject secrets and personal data.

## Output safety

Model output is untrusted input to every system it reaches. Validate it before use (schema, allowed values, links, code), then hand it over safely:

- **SQL:** parameterized queries or the driver's bound parameters; never concatenate model output into a query string. Identifiers (table or column names) come from an allow-list.
- **Shell and processes:** call programs with an argument list, without a shell, so nothing is interpreted by it; allow-list the program and validate each argument. Prefer a library call over a command.
- **HTML and other output formats:** encode for the exact output context (HTML body, attribute, URL, JavaScript, CSS, Markdown rendered as HTML) using the framework's auto-escaping, and sanitize when rich text is genuinely required.
- **Templates:** pass model output only as data to a safe, auto-escaping template engine; never let it become template source, expressions or code to evaluate.
- **Every boundary:** the receiving side validates input, enforces the caller's permissions and applies its own constraints (types, sizes, rates), whoever produced the input.

For public-facing systems, add content policy checks and a reporting path.

## Verify

Security controls need tests: injection cases, cross-tenant access, unauthorized tool calls, exceeded budgets and leaked secrets in outputs and logs. Include them in the release gate. Red-team high-risk systems before launch and after major changes, and record findings as eval cases.
