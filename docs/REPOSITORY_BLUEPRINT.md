# JARVIS Repository Blueprint

**Status:** Proposed implementation structure under the approved architecture baseline. This is a design map, not a claim that these directories or modules already exist.

## 1. Proposed tree

```text
jarvis_chomu/
├── README.md
├── pyproject.toml
├── .gitignore
├── .env.example
├── docs/
│   ├── PROJECT_SPEC.md
│   ├── ARCHITECTURE.md
│   ├── REPOSITORY_BLUEPRINT.md
│   ├── SECURITY_MODEL.md
│   └── ROADMAP.md
├── apps/
│   └── desktop/
│       ├── ui/
│       └── voice/
├── services/
│   └── backend/
│       ├── api/
│       ├── intelligence/
│       ├── orchestration/
│       ├── governance/
│       ├── memory/
│       └── usage/
├── agent/
│   └── windows/
│       ├── runtime/
│       ├── observation/
│       ├── automation/
│       ├── files/
│       └── processes/
├── packages/
│   ├── contracts/
│   ├── connector_sdk/
│   ├── connectors/
│   ├── security/
│   └── observability/
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── security/
│   ├── reliability/
│   └── scenarios/
├── scripts/
└── deploy/
```

## 2. Directory responsibilities

- `apps/desktop`: Windows UI, voice controls, session client, approvals, task timeline, settings, and usage views. It should not contain model-provider secrets.
- `services/backend/api`: authenticated HTTP/WebSocket endpoints, request validation, and rate limiting.
- `services/backend/intelligence`: intent interpretation, model routing, planning, and context assembly.
- `services/backend/orchestration`: task execution, step sequencing, cancellation, and recovery.
- `services/backend/governance`: policy evaluation and approval lifecycle.
- `services/backend/memory`: optional memory storage and retrieval with user controls.
- `services/backend/usage`: metering, quotas, budgets, and cost summaries.
- `agent/windows/runtime`: device authentication, outbound connection, command validation, heartbeat, and local policy enforcement.
- `agent/windows/observation`: screen and window observation with privacy controls.
- `agent/windows/automation`: UIA and controlled keyboard/mouse fallback.
- `agent/windows/files`: scoped file operations and verification.
- `agent/windows/processes`: process and window discovery/lifecycle.
- `packages/contracts`: versioned request, response, event, task, and tool schemas shared across components.
- `packages/connector_sdk`: connector interface, capability declarations, permission scopes, errors, and evidence contract.
- `packages/connectors`: optional app/browser/engineering integrations.
- `packages/security`: reusable authentication, redaction, policy, and secret-handling primitives.
- `packages/observability`: structured logging, metrics, trace context, and audit helpers.
- `tests`: deterministic unit, integration, security, recovery, and end-to-end scenario tests.
- `scripts`: developer and maintenance scripts; scripts must be documented and safe by default.
- `deploy`: deployment templates and packaging configuration; no secrets committed.

## 3. Dependency direction

Preferred dependency direction:

1. Contracts are foundational and have minimal dependencies.
2. Connector SDK depends on contracts.
3. Connectors and agent adapters implement SDK/contracts.
4. Backend orchestration depends on interfaces, not concrete UI automation implementations.
5. Desktop client communicates through public API contracts.
6. Security and observability primitives are reused without circular imports.

Avoid importing backend internals into the Windows agent or desktop application.

## 4. Configuration policy

- Commit `.env.example` with placeholder names only, never real values.
- Keep cloud provider credentials on the backend.
- Use a protected local credential store for device credentials.
- Separate development, test, and production configuration.
- Validate configuration at startup and fail closed for missing security-critical settings.
- Do not place tokens, passwords, cookies, or private file contents in logs.
- Record model/provider selection and usage policy as configuration, not hard-coded assumptions.

## 5. Testing layout

- Unit tests: schemas, state transitions, policy rules, parsers, and deterministic logic.
- Integration tests: API, database, agent transport, and connector contracts.
- Security tests: authentication, authorization, prompt injection, secret redaction, approval bypass, and path/scope escapes.
- Reliability tests: reconnects, timeouts, retries, duplicate delivery, cancellation, and crash recovery.
- Scenario tests: complete workflows across supported applications with observable postconditions.

Use mocks for cloud billing APIs and external systems where deterministic tests are needed. Keep a small separately marked live-smoke suite for actual provider and application connectivity.

## 6. Repository conventions

- Use typed interfaces and versioned schemas for cross-process contracts.
- Keep modules cohesive and avoid premature microservices.
- Add tests with each behavior change.
- Use small commits with imperative, scoped messages.
- Document security impact for changes to tools, permissions, or data flow.
- Never commit credentials, personal data, screenshots, or user documents.
- Add a connector only with declared capabilities, permission scopes, failure modes, and verification tests.

## 7. Build order

Create the minimal project skeleton against the approved architecture baseline. Start with contracts, configuration validation, logging/redaction, backend health endpoint, agent identity/heartbeat, and a harmless read-only capability. Add execution tools incrementally behind policy enforcement and tests.
