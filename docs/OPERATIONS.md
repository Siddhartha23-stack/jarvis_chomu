# Windows build and operations

Create a project virtual environment with a supported Python installation.
Install the optional dependencies needed for the build:

    py -m venv .venv
    .\.venv\Scripts\python.exe -m pip install -r requirements-windows.txt

For browser automation, install Chromium into a project-local cache:

    $env:PLAYWRIGHT_BROWSERS_PATH = "$PWD\.cache\playwright"
    .\.venv\Scripts\python.exe -m playwright install chromium

Run the browser smoke test and the standard suites:

    $env:JARVIS_BROWSER_SMOKE = "1"
    .\.venv\Scripts\python.exe -m unittest discover -s tests/integration -v
    .\.venv\Scripts\python.exe -m unittest discover -s tests/unit -v
    .\.venv\Scripts\python.exe -m unittest discover -s tests/security -v

Build the desktop and agent on Windows:

    .\scripts\build-windows.ps1

The script writes a timestamped directory under build-output. Distribute each
onedir application with its accompanying files. The executables are unsigned
until signed with an appropriate code-signing certificate. The signing script
requires a certificate thumbprint and trusted timestamp server.

## Device enrollment

On the backend host, create a database directory restricted to the service
account. Enroll a UUID and securely transfer the returned token to the agent.
The command prints the token once.

    py -m services.backend.enrollment enroll <identity-db> <device-uuid>
    py -m services.backend.enrollment revoke <identity-db> <device-uuid>

Set JARVIS_IDENTITY_DB on the backend and JARVIS_DEVICE_TOKEN and
JARVIS_DEVICE_ID on the agent. JARVIS_BACKEND_URL accepts HTTPS for remote
connections. The development backend binds to loopback. A deployed service
requires a hardened HTTP server, TLS termination, authenticated user sessions,
rate limits, protected secret storage and operational review.

## Connector commands

    .\.venv\Scripts\python.exe -m packages.connectors discover
    .\.venv\Scripts\python.exe -m packages.connectors git-status <repo>
    .\.venv\Scripts\python.exe -m packages.connectors document <root> <relative-path>
    .\.venv\Scripts\python.exe -m packages.connectors research https://example.org
    py -m services.backend.audit_export <jobs-db>

Browser research uses an isolated Chromium context and blocks non-public
addresses during request checks. DNS checks alone cannot guarantee network
isolation. Use network egress controls for hosted deployments.

## Release limitations

The current backend is a single-process development service. User identity,
production TLS deployment, distributed rate limiting, external security review,
signed releases, comprehensive application workflows and hardware-dependent
voice and UI Automation validation remain open. The approval and memory
primitives require integration into a reviewed end-to-end workflow before
production use. Never expose the development HTTP server to the internet.

## Running agent tools and sessions

The desktop Run tool button submits a typed read-only capability to the
connected agent. Supported names include system.info, window.inspect,
file.metadata, document.inspect, git.status, browser.research, office.inspect,
media.inspect and apps.discover.

Set JARVIS_WORKSPACE on the agent to an explicitly scoped directory for file,
document, Git and media tools. Set JARVIS_ALLOW_WINDOW, JARVIS_ALLOW_BROWSER
or JARVIS_ALLOW_OFFICE to 1 on the agent to enable the corresponding capability.
Browser tools require the Playwright environment and Chromium cache configured
above. Office inspection requires an already-running Office application.

For single-tenant user sessions, set JARVIS_USER_DB on the backend and issue a
short-lived token using the local operator CLI:

    py -m services.backend.session_admin issue <user-db> --actor owner

Set JARVIS_USER_TOKEN in the desktop environment. Configure JARVIS_IDENTITY_DB
and an enrolled JARVIS_DEVICE_TOKEN for separate agent credentials. Session
revocation uses the same CLI with the revoke operation. These controls are
single-tenant and require a hardened deployment before remote exposure.

The Plan button asks the cloud model for one typed read-only proposal.
Review the exact tool and arguments before dispatch. The desktop retains up
to four conversation turns in memory for chat context. Stop ignores pending
responses and cancels queued jobs when possible. Running work may finish.

## Local stack smoke test

From the repository root run

    .\.venv\Scripts\python.exe scripts/smoke-local.py

This starts a temporary backend and agent on loopback port 8000, verifies a
read-only system-information job and loads the desktop logo in Tkinter.
It stops its own processes afterward. The test uses temporary credentials and
does not call cloud providers.

## Provider configuration on Windows

From the repository root run

    .\.venv\Scripts\python.exe scripts/configure-providers.py

Enter your OpenAI and ElevenLabs API keys at the hidden prompts. The setup
verifies the model and lists available English female ElevenLabs voices.
Select a voice number. Settings are saved using Windows current-user DPAPI
under .local and are excluded from Git. Run the backend as the same Windows
user. Environment variables override the saved provider settings.

This setup checks account access without generating billable speech or text.
Live generation requires a configured backend and may incur provider charges.

After configuration, start the local desktop, backend and agent together

    .\.venv\Scripts\python.exe scripts/start-local.py

Close the desktop to stop the processes started by this launcher. It uses
temporary loopback development credentials. Spoken replies are enabled.
