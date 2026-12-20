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
