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

**Stage: Development foundation.** A local desktop client, development API, cloud text and speech adapters, and read-only agent primitives are available. Production deployment and broad automation remain pending.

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

## Development setup

Run from the repository root with Python 3.11 or newer on Windows.
Tkinter and Windows PowerShell System.Speech are required for the desktop
and optional local speech recognition. No third-party Python packages are required.

Set these environment variables in the backend PowerShell session before starting:

    $env:JARVIS_DEV_TOKEN = [guid]::NewGuid().ToString()
    $env:OPENAI_API_KEY = "<your API key>"
    $env:JARVIS_MODEL = "<your available model ID>"
    $env:ELEVENLABS_API_KEY = "<your ElevenLabs key>"
    $env:ELEVENLABS_VOICE_ID = "<your chosen female voice ID>"
    $env:JARVIS_DEVICE_ID = [guid]::NewGuid().ToString()
    py -m services.backend.api

In the desktop and agent sessions set JARVIS_DEV_TOKEN to the same value.
For the agent also set JARVIS_DEVICE_ID to the backend value. Keep credentials
out of source control and shell history where possible.

    py -m apps.desktop
    py -m agent.windows.runtime.client

The System info button queues a read-only request for the running Windows agent. The development queue persists in SQLite. Interrupted running jobs are marked uncertain on restart.

The desktop supports text, optional ElevenLabs spoken replies, push-to-talk
and optional local wake-word recognition. Speech recognition requires an
installed Windows speech recognizer and microphone access. Stop cancels
local listening and playback and ignores pending replies. Cloud requests
already sent may finish and incur charges.

The API binds to loopback for development. The daily provider request
ceiling defaults to 20 and can be set with JARVIS_DAILY_REQUEST_LIMIT.
The ledger is stored under runtime-data or JARVIS_LEDGER_PATH.
This development token is shared locally and is unsuitable for deployment.
Production device enrollment, TLS, user identity, full task orchestration,
application connectors and packaging remain unfinished.

Run tests with

    py -m unittest discover -s tests/unit -v
    py -m unittest discover -s tests/security -v

Cloud adapters are tested with mocks. Live provider, microphone and
desktop playback tests require the corresponding services and hardware.

## Windows builds and connector setup

See [Windows build and operations](docs/OPERATIONS.md) for the isolated build
environment, browser setup, device enrollment and signing instructions.
A Windows build has been generated locally under build-output. Build artifacts
are excluded from Git.

The browser and native application adapters include optional capabilities.
Production user authentication, deployment, signed releases and full
application workflows remain outstanding. The development server must remain
on loopback.
