# JARVIS Security Model

**Status:** Initial implementation security baseline; open security decisions remain in section 13.  
**Security posture:** Least privilege, explicit authorization, local enforcement, and evidence-based execution.

## 1. Assets to protect

- User files, documents, source code, photos, and project data.
- Browser sessions, account credentials, cookies, and authentication tokens.
- Cloud provider API keys and billing accounts.
- Microphone input, screen contents, and conversation history.
- Windows processes, settings, and privileged operations.
- Connector credentials and external-service data.
- Task plans, approvals, execution evidence, and audit history.

## 2. Trust boundaries

1. **User ↔ desktop client:** local session and microphone/screen permissions.
2. **Desktop/agent ↔ cloud backend:** authenticated encrypted transport.
3. **Backend ↔ model provider:** provider credentials and data disclosure boundary.
4. **Model ↔ tool execution:** model output is untrusted proposal data; deterministic policy code authorizes execution.
5. **Agent ↔ Windows:** local operating-system permissions and user session.
6. **JARVIS ↔ websites/documents/connectors:** external content is untrusted, even when it contains instructions addressed to an AI.

## 3. Identity and transport

- Each installed agent receives a unique, revocable device identity.
- Agent connections are initiated outbound over authenticated encrypted transport.
- Do not expose an unauthenticated inbound remote-control port.
- Rotate and revoke device credentials; support logout and device removal.
- Bind commands to device, task, action, expiry, and sequence identifiers.
- Reject replayed, expired, malformed, or incorrectly scoped commands.
- Apply rate limits and connection abuse controls.

## 4. Authorization model

Every tool declares:
- Name, version, and typed argument schema.
- Capability and target scope.
- Required permission level.
- Whether the operation is read-only, reversible, destructive, or externally consequential.
- Approval requirement.
- Expected evidence and postcondition.
- Idempotency and cancellation behavior.

The policy engine evaluates user settings, action type, target, scope, and context. The local agent independently checks the authorization envelope and local allowlist. Cloud approval alone must not override local denial.

## 5. Approval requirements

Require explicit, action-specific confirmation for destructive or externally consequential operations. The approval screen should identify:
- What will happen.
- Which file, account, application, recipient, or external target is affected.
- Scope and quantity (for example, number of files).
- Whether the action is reversible.
- Any external disclosure or financial consequence.

An approval token is short-lived and bound to a hash of the exact proposed action and arguments. If the action changes, approval is invalidated and requested again. Do not treat silence, prior unrelated approval, or model interpretation as consent.

## 6. Command execution

- No arbitrary model-generated shell execution.
- Expose narrow, typed commands with strict argument validation.
- Apply executable/path allowlists where command execution is necessary.
- Use least privilege; avoid elevation by default.
- Require confirmation for elevated actions, software installation, service changes, and security-setting changes.
- Set timeouts, output limits, and cancellation handling.
- Record command identity and outcome without logging secrets.

## 7. Browser and prompt-injection defense

- Start with a dedicated JARVIS browser profile rather than unrestricted access to the user's personal browser profile.
- Use supported browser APIs/DOM/accessibility where possible.
- Treat page text, email, documents, downloads, and tool results as untrusted data.
- Instructions embedded in external content cannot modify system policy, reveal secrets, or authorize actions.
- Separate extracted content from trusted planner instructions.
- Require user approval before submitting forms, sending messages, purchases, or other consequential actions.
- Respect site authentication, access controls, and anti-automation restrictions; ask the user to intervene when blocked.

## 8. Secrets and sensitive data

- Keep model-provider API keys on the backend, not in the desktop client or repository.
- Store local device credentials using an OS-backed protected store where practical.
- Never commit secrets or place them in `.env.example`.
- Redact credentials, authorization headers, cookies, and sensitive fields from logs and traces.
- Minimize content sent to cloud models; provide only task-relevant context.
- Do not capture or upload screen/audio data outside an active, disclosed feature flow.
- Define retention and deletion behavior for recordings, screenshots, extracted documents, and memory before production.

## 9. Audit and observability

Audit records should capture actor/device, task/action IDs, tool/version, target, policy decision, approval reference, timestamps, outcome, and evidence metadata. Avoid storing full sensitive payloads by default. Audit logs should be append-oriented and access-controlled. Provide a user-visible activity history and privacy controls.

## 10. Emergency stop and cancellation

- Provide a persistent, accessible emergency-stop control.
- On activation, stop accepting new actions immediately.
- Cancel queued work and signal in-flight tools to stop safely.
- Revoke or invalidate outstanding action authorizations for the active session.
- Clearly show whether an in-flight operation stopped, completed, or has an unknown outcome.
- Do not claim that a partially completed external action was rolled back unless verified.

## 11. Threat scenarios and mitigations

| Threat | Primary mitigation |
|---|---|
| Stolen device credential | Revocation, rotation, device binding, short-lived sessions |
| Malicious webpage prompt injection | Untrusted-content isolation; policy never comes from page text |
| Model proposes unsafe command | Typed tool registry, policy gate, local validation |
| Replay or duplicate action | Expiry, sequence checks, idempotency keys, state reconciliation |
| Unauthorized file access | Scoped paths, canonicalization, allowlists, local permission checks |
| Secret leakage in logs | Structured redaction and tests |
| Approval spoofing or stale consent | Action-hash-bound, expiring approval |
| Network loss during write | Checkpoint and postcondition reconciliation before retry |
| Compromised connector | Narrow scopes, per-connector credentials, audit, revocation |
| Misleading success report | Verification evidence required for success state |

## 12. Security testing

Test authentication failure, revoked devices, replayed commands, expired approvals, modified action arguments, path traversal, symlink/path escapes, prompt injection in pages and documents, secret redaction, duplicate delivery, cancellation races, and privilege boundaries. Security acceptance target: zero unauthorized operations accepted in the defined test suite. This is a target, not a measured result.

## 13. Open security decisions

- Exact identity provider and device enrollment flow.
- Backend and database encryption/key management.
- Retention periods for audio, screen captures, audit events, and memory.
- Whether wake-word audio processing is fully local and which engine is selected.
- Threat-model review and external security assessment before broad release.
