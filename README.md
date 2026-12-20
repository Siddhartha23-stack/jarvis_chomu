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

**Stage: Approved architecture baseline; implementation foundation pending.** The repository currently contains design documents and directory placeholders. No working application modules have been verified.

## Planned design documents

- `docs/PROJECT_SPEC.md` — requirements, supported domains, use cases, and acceptance criteria.
- `docs/ARCHITECTURE.md` — system components, communication, task lifecycle, and data flow.
- `docs/REPOSITORY_BLUEPRINT.md` — proposed source tree and module responsibilities.
- `docs/SECURITY_MODEL.md` — permissions, approvals, threat controls, and privacy.
- `docs/ROADMAP.md` — phased implementation plan and verification targets.

## Important limitations

JARVIS cannot guarantee automation of every application or website. CAPTCHAs, MFA, inaccessible interfaces, anti-automation controls, privilege boundaries, and unsupported APIs may require user intervention.

## Design gate

The architecture baseline was approved on 17 December 2026. Remaining decisions are tracked in the specification and roadmap.

## Development foundation

The initial implementation provides a loopback-only backend health endpoint,
a desktop shell displaying the supplied SN monogram, and a versioned agent
heartbeat contract. The shell uses standard-library Tkinter pending a later UI
decision. Text requests, authenticated transport, device enrollment, and voice
sessions are not connected yet. No provider credentials are required.

From the repository root, with Python 3.11 or newer:

    py -m unittest discover -s tests/unit -v
    py -m services.backend.api
    py -m apps.desktop

The health endpoint is available at http://127.0.0.1:8000/health.
The desktop requires Tkinter. The backend is a development server and must
not be exposed to a network. Tests have been run on Python 3.15.2.
The next increment is validated configuration and authenticated agent enrollment
and transport. ElevenLabs speech output remains pending and requires a selected
female voice ID and backend credentials.
