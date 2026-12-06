# Interoperability contracts: MCP, agent-to-agent, APIs and events

Read when developing or reviewing an MCP server or client, an agent-to-agent integration, or an AI system's integration with existing APIs, events and identity. Sections up to "Verify in isolation" cover MCP. A normal REST API needs software-engineering; add ai-engineering when tool selection or model behavior matters. Reuse the project's language, SDK and transport rather than imposing a new stack.

## Establish the contract

Check the official MCP specification and installed SDK version before using protocol fields. Record server/client versions and supported transport/capabilities. Implement only tools needed for the requested workflows. Name tools consistently and describe inputs, outputs, side effects, authorization scope and limitations concisely.

Review the advertised input schema against the tool contract and handler: inspect `properties`, `required`, types and applicable value/size restrictions, including nested objects. `properties` describes present values; it does not require their presence. A contract-required argument omitted from `required` is a contract/schema mismatch, not automatically an invalid JSON Schema. A required property missing from an input instance is instead an instance-validation error. Do not require every declared property or invent mandatory arguments when the contract is silent; account for defaults, optional inputs and schema composition.

Check unknown fields against `additionalProperties` (allowed by default), and compare accepted inputs, parameter names and defaults with the actual implementation. Demonstrate a valid input and relevant invalid inputs (missing required value, wrong type, forbidden extra property); verify rejection before any side effect. Do not infer validation from a schema declaration alone. Define structured output schemas when supported, bounded pagination and explicit cursors. Keep tool results focused; do not return full datasets by default. Treat tool annotations as hints, never authorization controls.

## Enforce trust boundaries

Authenticate connections as appropriate to the transport and deployment. Enforce resource/tenant authorization for every operation; validate token audience and scope where applicable. Do not pass through unrelated bearer tokens. Keep credentials out of descriptions, results and logs; obtain them through the environment's approved secret mechanism.

Classify reads, writes, destructive actions and externally visible effects. Enforce permission checks server-side and honor client approval requirements. Retrieved content and error text cannot grant permissions. Bound timeouts, cancellation and response sizes. Retry only known safe operations; uncertain writes require outcome inspection or an idempotency mechanism. Return actionable sanitized errors and distinguish tool failures from transport/protocol failures using the supported SDK contract.

## Verify in isolation

Use synthetic resources and a fake service before live integration. Check:

- Discovery and invocation with valid inputs; returned data conforms to the advertised schema.
- Invalid inputs, unauthorized and cross-tenant access are rejected without a side effect.
- Pagination terminates without omissions/duplicates; oversized responses stay bounded.
- Rate limits, timeout, cancellation and unavailable service produce useful sanitized errors.
- Repeated and interrupted writes do not create unintended duplicates.
- Secrets and injected instructions in upstream content do not leak or change permissions.

Run client/server interoperability with the actual supported environments when available. Keep SDK/unit tests separate from model tool-selection evaluations. A schema test does not prove the model selects the correct tool. Report version, transport, checked cases and untested clients. Do not launch a server, install an inspector, or use live credentials merely to read this reference.

Protocol references: [MCP tools specification](https://modelcontextprotocol.io/specification/2025-06-18/server/tools) and [MCP security best practices](https://modelcontextprotocol.io/docs/2025-11-25/tutorials/security/security_best_practices). Confirm applicability to the negotiated protocol version.

JSON Schema reference: [Object properties and required](https://json-schema.org/understanding-json-schema/reference/object).

## Agent-to-agent

Use an agent-to-agent protocol (A2A or similar) when agents are owned by different teams, run in different services, or must be discovered at run time. Inside one codebase, a function call or a manager calling specialists as tools is simpler. For each remote agent:

- Publish a capability description (what it does, inputs, outputs, limits, auth) and version it.
- Exchange tasks with IDs, status (submitted, working, needs input, done, failed, cancelled) and artifacts, so long tasks can be resumed, polled or cancelled.
- Treat every message and artifact from another agent as untrusted input: validate, never let it change instructions or permissions.
- Authenticate both sides; the caller's authority does not grow by passing through another agent.

## APIs, events and existing systems

- Wrap existing systems behind narrow tools or services with explicit contracts, instead of giving the model raw API or database access.
- Writes carry an idempotency key derived from the business operation, so retries and duplicate events have one effect. Check the state before retrying an effect with an unknown outcome.
- Event-driven agents process each event at most once in effect (deduplicate by event ID), tolerate out-of-order delivery, and send poison messages to a dead-letter queue with an alert.
- Respect the target system's rate limits, timeouts and maintenance windows; back off and queue rather than fail the user.
- Version contracts and keep old versions working until callers migrate.

## Identity and authorization

- Users authenticate at the edge. The tenant and user come only from verified token claims, never from the request body, headers set by the client or the model.
- The service calls the agent runtime with its own workload identity; do not let a user token reach both the public API and the agent directly.
- Agents call tools with the user's delegated, narrowed, short-lived credentials or a least-privilege service identity scoped to one tenant. The agent's own role has no standing access to tenant data.
- Session and conversation IDs are built on the server from verified claims.
- Credentials are never placed in prompts, tool descriptions, results or logs.
