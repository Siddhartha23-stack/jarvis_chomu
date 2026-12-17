# JARVIS System Architecture

**Status:** Approved baseline for initial implementation (17 December 2026)

The user has approved proceeding with this architecture as the initial implementation baseline. The architecture may be revisited after the first working vertical slice; do not block implementation on the optional refinements identified during review.  
**Architecture style:** Modular monolith with a separately running Windows agent.

## 1. System overview

JARVIS separates cloud intelligence from local execution:

- **Desktop client:** user interface, microphone/speaker interaction, task display, approvals, and emergency controls.
- **Cloud backend:** authentication, model access, planning, policy coordination, task orchestration, persistence, usage metering, and audit.
- **Windows agent:** a lightweight local process that discovers capabilities and executes narrowly scoped, approved actions on the user's machine.
- **External services:** model/voice APIs and explicitly configured application connectors.

The local machine continues to run MATLAB, browsers, Office, IDEs, EDA tools, and other desktop software. The backend does not remotely replace those application workloads.

## 2. Logical components

### Desktop and voice
- `desktop_ui`: dashboard, task timeline, approvals, settings, permissions, usage, and memory controls.
- `voice_client`: PTT, wake-word state, audio capture/playback, mute, and cancellation.
- `session_client`: authenticated session lifecycle and reconnect behavior.

### Cloud gateway and intelligence
- `api_gateway`: authenticated client/agent API, validation, rate limits, and request routing.
- `voice_gateway`: cloud voice session setup and controlled audio relay.
- `model_router`: provider/model selection, capability routing, quotas, and usage capture.
- `intent_engine`: converts user input into a typed intent with uncertainty.
- `planner`: produces a structured plan using registered tool schemas.
- `context_manager`: maintains bounded conversation and task context.
- `memory_service`: optional, permission-aware long-term memory and retrieval.

### Execution and governance
- `orchestrator`: coordinates plans, tool calls, approvals, and results.
- `tool_registry`: typed tool definitions, versions, capabilities, and schemas.
- `policy_engine`: allow/deny/approval decisions using action, target, scope, and risk.
- `approval_manager`: binds user approval to a specific immutable action proposal.
- `task_manager`: task state machine, checkpoints, cancellation, and idempotency.
- `verification_engine`: evaluates postconditions and evidence.
- `recovery_engine`: bounded retries, reconnects, and safe compensation where possible.

### Local Windows agent
- `agent_runtime`: device identity, outbound secure connection, command validation, and local policy enforcement.
- `screen_observer`: permitted screen/window observation and evidence capture.
- `windows_uia`: semantic Windows UI Automation.
- `input_controller`: keyboard/mouse fallback with focus and target checks.
- `process_manager`: application/window discovery and process lifecycle.
- `file_manager`: scoped file operations with precondition/postcondition checks.
- `command_runner`: narrow, policy-gated command execution; never a general model-to-shell bridge.

### Browser and connectors
- `browser_manager`: dedicated JARVIS browser profile and session lifecycle.
- `browser_automation`: DOM/accessibility-first browser actions and controlled visual fallback.
- `browser_research`: navigation, extraction, and source metadata.
- `connector_sdk`: common capability, schema, permission, error, and evidence contract.
- `app_connectors`: application-specific integrations, loaded only when configured.

### Infrastructure
- `database`: durable task, approval, audit, device, and usage records.
- `event_bus`: internal typed events; start in-process.
- `observability`: structured logs, metrics, traces, and redaction.
- `security`: token validation, secret handling, encryption, and policy primitives.

## 3. Control flow

1. User speaks or types a request.
2. Desktop client establishes an authenticated session and sends the request to the cloud.
3. Intent engine produces a typed interpretation and uncertainty estimate.
4. Planner proposes a sequence of registered tool calls and expected postconditions.
5. Policy engine evaluates each proposed action.
6. If required, approval manager presents exact action details and waits for explicit user approval.
7. Orchestrator dispatches an approved tool call to the correct connector or local agent.
8. Local agent validates device identity, command schema, scope, expiry, and local policy before execution.
9. Tool returns structured result and evidence.
10. Verification engine checks the expected postcondition.
11. Task manager records completion, failure, or partial completion and exposes the result to the user.

The model proposes plans; deterministic code enforces schemas, permissions, approvals, and execution constraints.

## 4. Computer-control selection

The planner/connector selects the safest reliable available interface for each action:

1. Application API.
2. Browser DOM/accessibility/browser automation.
3. Windows UI Automation.
4. Visual screen understanding.
5. Keyboard/mouse fallback.

A fallback must re-check active window, focus, target identity, and action scope. If the target cannot be identified confidently, stop and ask the user.

## 5. Task state machine

Recommended states:

- `created`
- `planning`
- `awaiting_approval`
- `ready`
- `running`
- `verifying`
- `completed`
- `partially_completed`
- `failed`
- `cancel_requested`
- `cancelled`
- `needs_user_intervention`

Only valid transitions are accepted. Cancellation prevents new actions after acknowledgement. An in-flight action may need a connector-specific safe-stop procedure; the UI must distinguish cancellation requested from cancellation confirmed.

## 6. Tool invocation contract

Each invocation should carry at minimum:

- `task_id`, `step_id`, and unique `action_id`.
- Tool name and schema version.
- Typed arguments and target identity.
- Requested permission scope.
- Policy decision and approval reference, if applicable.
- Deadline/expiry and idempotency key.
- Expected postcondition.
- Execution result, error classification, and evidence references.

Never pass arbitrary natural-language shell instructions as an executable tool contract.

## 7. Event and transport model

Use HTTPS for authenticated request/response operations and a secure WebSocket or equivalent outbound channel for live sessions and agent events. The local agent establishes the connection outward. Reconnection uses device authentication, sequence numbers, acknowledgements, and deduplication.

Events should be versioned and typed, for example: `task.created`, `task.updated`, `approval.requested`, `approval.resolved`, `tool.started`, `tool.result`, `verification.completed`, `agent.heartbeat`, and `usage.recorded`.

## 8. Persistence model (logical entities)

- User and user preferences.
- Device and device credential metadata.
- Session and conversation.
- Task and task step.
- Tool definition/version.
- Approval request and decision.
- Execution result and evidence metadata.
- Audit event.
- Usage record and budget policy.
- Memory item and retrieval metadata (if enabled).

Keep secrets out of ordinary task and audit records. Store file contents or screenshots only when required, authorized, and covered by retention policy.

## 9. Deployment shape

Start with one cloud backend process organized into modules, one database, and a separate Windows agent. Use an in-process event mechanism initially. Add a queue/worker or separate services only when measured throughput, isolation, or reliability needs justify them.

A small development database may be used initially, but migrations and repository boundaries should permit a managed relational database later. A vector index is optional and should be introduced only when retrieval needs justify it.

## 10. Failure handling

- Network interruption: pause dispatch, reconcile action IDs and acknowledgements, then resume only safe steps.
- Tool timeout: query state or verify postcondition before retrying.
- Unknown action outcome: mark uncertain; never blindly repeat a non-idempotent operation.
- Agent disconnect: mark device unavailable and pause local actions.
- UI target mismatch: stop rather than clicking an unintended control.
- Verification failure: report failure or partial completion, not success.

## 11. Initial technology candidates (not yet locked)

Python and FastAPI for backend/agent; PySide6 for desktop UI; Playwright for browser automation; Windows UI Automation/pywinauto for desktop semantics; OS-native credential protection; PostgreSQL for durable cloud data; SQLite for local state; HTTPS/WebSocket transport; structured logs and OpenTelemetry-compatible instrumentation.

Exact versions and provider APIs must be selected against current official documentation during implementation planning. Avoid adopting every candidate in the first milestone.
