# JARVIS — Universal Windows Assistant

JARVIS is a cloud-powered, voice-first universal assistant for Windows. It combines cloud AI reasoning with a lightweight local Windows agent that performs approved actions on the user's computer.

## Product principles

- **Cloud intelligence, local execution:** AI reasoning and advanced voice/vision processing use cloud services; Windows applications perform their work locally.
- **Hybrid computer control:** Prefer application APIs, then browser DOM/accessibility, Windows UI Automation, visual understanding, and keyboard/mouse fallback.
- **Multiple interaction modes:** Wake-word activation, push-to-talk, and text input, with mute and emergency stop controls.
- **Balanced autonomy:** Allowlisted, reversible routine actions may run automatically. Sensitive, destructive, or externally consequential actions require approval.
- **Evidence-based completion:** Verify observable results before reporting a task as successful.
- **Security by design:** Authenticated outbound agent connectivity, local permission enforcement, scoped tool contracts, secret protection, audit logs, and prompt-injection defenses.

## Current status

**Stage: Requirements and architecture design.** No implementation code is approved or included yet. The initial work is to document and review the product specification, architecture, repository structure, security model, and development roadmap.

## Planned design documents

- `docs/PROJECT_SPEC.md` — requirements, supported domains, use cases, and acceptance criteria.
- `docs/ARCHITECTURE.md` — system components, communication, task lifecycle, and data flow.
- `docs/REPOSITORY_BLUEPRINT.md` — proposed source tree and module responsibilities.
- `docs/SECURITY_MODEL.md` — permissions, approvals, threat controls, and privacy.
- `docs/ROADMAP.md` — phased implementation plan and verification targets.

## Important limitations

JARVIS cannot guarantee automation of every application or website. CAPTCHAs, MFA, inaccessible interfaces, anti-automation controls, privilege boundaries, and unsupported APIs may require user intervention.

## Design gate

Implementation begins only after the design documents have been reviewed and explicitly approved.
