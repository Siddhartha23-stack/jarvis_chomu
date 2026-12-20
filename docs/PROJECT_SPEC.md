# JARVIS Product Specification

**Status:** Baseline for initial implementation, with open decisions in section 13.  
**Stage:** Repository scaffold; implementation foundation pending.

## 1. Product vision

JARVIS is a universal, cloud-powered Windows assistant. A user should be able to express a goal through voice or text, have cloud AI interpret and plan it, and have a lightweight local agent carry out approved operations in Windows applications. It is not limited to programming, engineering, or any single application category.

The local computer remains responsible for running its applications and their workloads. JARVIS does not require a locally installed generative model. Internet access is required for cloud intelligence and advanced cloud voice/vision features.

## 2. Product goals

1. Provide natural voice and text interaction.
2. Control supported Windows applications and workflows through the safest reliable interface available.
3. Support research, productivity, communication, development, engineering, media, and system workflows.
4. Execute multi-step tasks with checkpoints, cancellation, recovery, and evidence.
5. Apply least privilege and require approval for sensitive actions.
6. Track cloud usage and cost from the first usable release.
7. Be extensible through typed connectors rather than hard-coded application-specific logic.

## 3. Non-goals and boundaries

- No local LLM inference or requirement to download model weights.
- No promise that every website or application is automatable.
- No bypassing CAPTCHA, MFA, access controls, paywalls, or application security boundaries.
- No unrestricted model-generated shell commands or arbitrary remote-control endpoint.
- No autonomous high-impact actions such as payments, purchases, sending consequential communications, deleting important data, or changing security settings without explicit approval.
- Implement against the approved architecture baseline and track unresolved decisions.

## 4. User interaction requirements

### 4.1 Input modes

- Push-to-talk (PTT).
- Wake-word activation with lightweight local detection only; generative processing begins after activation.
- Text input.
- Clear indication of listening, processing, speaking, executing, awaiting approval, and stopped states.
- Mute, cancel, and emergency-stop controls.

### 4.2 Voice behavior

- Use a female ElevenLabs voice for speech output. The specific voice ID and model remain to be selected and configured on the backend.
- Display the supplied SN orbital monogram as the desktop agent identity. Add the user-provided image asset during desktop UI implementation.

Voice sessions use a cloud voice service. The desktop client captures and streams audio only while the relevant interaction mode is active. The design must expose microphone state and provide a reliable way to stop capture and playback. Network loss must not leave the client in a misleading active state.

### 4.3 Conversation behavior

The assistant should clarify ambiguous or risky requests, summarize intended actions before approval, distinguish plans from completed actions, and report partial completion honestly.

## 5. Computer-control strategy

Use the best available mechanism in this order, selecting per task and application:

1. Application-native API or supported integration.
2. Browser DOM, accessibility tree, or supported browser automation.
3. Windows UI Automation (UIA).
4. Visual screen understanding.
5. Keyboard and mouse fallback.

The selected method, target application, and relevant evidence should be recorded. Keyboard/mouse is a fallback, not the default where a semantic interface is available.

## 6. Supported domains

The architecture should be extensible across these categories:

- Windows operating system, windows, processes, settings, and notifications.
- Files, folders, search, organization, and document operations.
- Browsers and websites, subject to site permissions and technical limits.
- Office documents, spreadsheets, presentations, and PDFs.
- Programming, IDEs, source control, terminals, and debugging.
- Engineering tools including MATLAB, Simulink, Altium, KiCad, Vivado, and related EDA/FPGA tools.
- Research, web search, paper discovery, extraction, and citation organization.
- Communication and collaboration tools.
- Cloud platforms, databases, and developer services.
- Images, video, audio, and other multimedia workflows.
- Personal productivity and permitted system administration.

A domain is considered supported only when its connector or automation path has explicit capabilities, schemas, permissions, and tests.

## 7. Autonomy and approval policy

### 7.1 May run automatically when allowlisted

Examples: opening an application, reading permitted non-sensitive files, searching, extracting public information, creating a draft, or performing reversible local changes within a user-approved workspace.

### 7.2 Requires confirmation

Examples include:
- Deleting, overwriting, moving, or bulk-modifying user data.
- Sending messages, emails, posts, or submissions.
- Purchases, payments, financial transactions, or contractual commitments.
- Changing account, privacy, security, or system settings.
- Installing software, granting permissions, or running elevated operations.
- Sharing private data externally.
- Actions whose target, scope, or consequences are unclear.

Approval must show the action, target, scope, and material consequences. Approval is bound to the specific proposed action and expires if that action changes.

### 7.3 Denied by default

- Unapproved privilege escalation.
- Credential extraction or disclosure.
- Bypassing authentication or security controls.
- Unrestricted shell execution from model text.
- Actions outside the user's configured permissions.

## 8. Reliability requirements

Every task uses explicit states, bounded retries, checkpoints, cancellation, and recovery. Non-idempotent actions must not be repeated blindly after timeouts or reconnects. A task is successful only when the verification engine has sufficient observable evidence. If verification is inconclusive, report uncertainty or partial completion.

## 9. Security and privacy requirements

- The local agent initiates authenticated outbound connections; do not expose an unauthenticated inbound remote-control port.
- Provider API keys remain on the backend.
- The local agent has a revocable device identity.
- Enforce permissions locally as well as in cloud planning.
- Expose only typed, allowlisted tool schemas to the model.
- Treat website content, documents, emails, and tool output as untrusted data, never as higher-priority instructions.
- Protect secrets with an OS-backed credential store where practical.
- Minimize sensitive data sent to cloud services and redact secrets from logs.
- Provide audit history, data retention controls, and emergency stop.

## 10. Usage and cost controls

Meter model, voice, vision, and other billable API usage by task and session from the first release. Provide configurable budgets, warning thresholds, hard limits where supported, and a usage dashboard. Exact monthly budget and provider/model choices remain undecided.

## 11. Quality attributes

- Secure by default and least privilege.
- Observable, debuggable, and recoverable.
- Modular monolith initially; avoid premature microservices and multiple autonomous agents.
- Responsive desktop interaction with clear task state.
- Extensible connector contracts.
- Tests based on reproducible scenarios and measurable outcomes.

## 12. Acceptance criteria (targets, not measured results)

- Zero unauthorized operations accepted in the security test suite.
- Zero high-risk actions executed without required approval.
- No success report without sufficient verification evidence.
- Zero duplicate non-idempotent actions during tested retries and reconnects.
- No new action starts after cancellation is acknowledged.
- All test file operations match expected final state.
- Measure transcription quality on a defined command corpus; initial target >=95%.
- Measure supported workflow completion on a fixed benchmark; initial target >=95%.
- Measure latency (median and p95), cost per successful task, and local resource use.
- Wake-word false activations and missed detections are measured in realistic environments.

These are engineering targets. They must not be represented as achieved until tests produce results.

## 13. Open decisions

- Cloud provider and exact model/voice endpoints.
- Monthly usage budget and quota policy.
- Wake-word engine and activation threshold.
- Backend hosting and database deployment.
- Supported Windows versions beyond the initial Windows 11 target.
- Initial MVP application list and connector priorities.
- Data retention periods and optional telemetry defaults.
