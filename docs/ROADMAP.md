# JARVIS Development Roadmap

**Status:** Approved architecture baseline for initial implementation.  
**Implementation gate:** Preserve phase exit criteria and track unresolved decisions.

## Delivery principles

- Build a modular monolith first; split services only when measured needs justify it.
- Deliver one secure, observable vertical slice at a time.
- Start with harmless read-only capabilities before file writes or UI control.
- Add tests and verification alongside every execution capability.
- Meter cloud API usage and enforce quotas from the first cloud-backed milestone.
- Treat all performance figures below as targets, not achieved results.

## Phase 0 — Requirements and design (Steps 1–6)

1. Finalize the product specification.
2. Catalogue use cases and supported domains.
3. Approve the permission and autonomy matrix.
4. Approve system architecture and module boundaries.
5. Approve data-flow, privacy, and trust-boundary design.
6. Approve versioned tool and event contracts.

**Exit gate:** Architecture baseline approved on 17 December 2026. Record remaining decisions and complete versioned contracts during foundation work.

## Phase 1 — Project and communication foundation (Steps 7–16)

7. Initialize repository structure and development conventions.
8. Select supported runtime versions and create a reproducible environment.
9. Define validated configuration and secret handling.
10. Create backend skeleton and health checks.
11. Create Windows agent skeleton.
12. Implement user/device authentication and revocation.
13. Establish authenticated outbound transport.
14. Define versioned event protocol and deduplication.
15. Add persistence schema and migrations.
16. Add structured logging, redaction, and usage metering.

**Exit gate:** Backend and agent can authenticate, connect, report health, and disconnect safely; no privileged actions are enabled.

## Phase 2 — Voice and conversation (Steps 17–24)

17. Implement push-to-talk.
18. Integrate cloud voice sessions.
19. Add speech output and playback controls.
20. Add text interaction.
21. Add wake-word activation and measure false activations.
22. Implement session lifecycle and reconnect behavior.
23. Add bounded conversation context.
24. Add mute, stop, and microphone-state indicators.

**Exit gate:** Repeatable voice/text sessions with visible capture state, cancellation, and usage records.

## Phase 3 — Intelligence and task planning (Steps 25–35)

25. Implement AI gateway and provider abstraction.
26. Add model routing and quota enforcement.
27. Implement structured intent representation.
28. Implement schema-constrained planning.
29. Build typed tool registry.
30. Add deterministic tool selection and capability checks.
31. Implement policy engine.
32. Implement action-specific approval manager.
33. Implement orchestrator.
34. Add task state machine, checkpoints, and idempotency.
35. Add cancellation and safe-stop semantics.

**Exit gate:** Plans can execute only harmless mocked tools through policy and state-machine controls.

## Phase 4 — Universal Windows agent (Steps 36–48)

36. Implement screen/window observation with privacy controls.
37. Discover active windows and applications.
38. Add Windows UI Automation adapter.
39. Add guarded keyboard input.
40. Add guarded mouse input.
41. Add visual fallback with target confirmation.
42. Add scoped clipboard operations.
43. Add process discovery and launch/close controls.
44. Add scoped file manager.
45. Add system information queries.
46. Add allowlisted settings operations.
47. Add narrowly scoped command runner.
48. Add execution evidence and postcondition verification.

**Exit gate:** Supported read-only and reversible workflows pass tests; risky actions are blocked or approval-gated.

## Phase 5 — Browser automation (Steps 49–59)

49. Discover installed browsers and supported automation options.
50. Create an isolated JARVIS browser profile/session.
51. Implement safe navigation.
52. Add semantic DOM/accessibility interactions.
53. Add visual interaction fallback.
54. Add search and source-aware research extraction.
55. Add controlled download handling.
56. Add upload handling with user-visible scope.
57. Add website workflow orchestration.
58. Gate submit/send/purchase actions with approval.
59. Add browser recovery and anti-automation handoff.

**Exit gate:** Supported-site benchmarks pass; unsupported or blocked flows stop safely and request user intervention.

## Phase 6 — Application connectors (Steps 60–68)

60. Publish connector SDK and conformance tests.
61. Discover installed applications and capabilities.
62. Add Office document, spreadsheet, and presentation connectors.
63. Add development tools and source-control connectors.
64. Add engineering connectors for MATLAB, Simulink, Altium, KiCad, Vivado, and related tools through supported interfaces.
65. Add communication connectors with send approval.
66. Add cloud platform and database connectors.
67. Add media workflow connectors.
68. Add configured custom connector loading.

**Exit gate:** Every connector declares capabilities, scopes, schemas, failure modes, evidence, and tests.

## Phase 7 — Reliability, memory, and security (Steps 69–80)

69. Complete verification framework.
70. Add diagnosis and structured error classification.
71. Add bounded retries and recovery.
72. Add durable checkpoints and resume.
73. Add duplicate prevention and idempotency tests.
74. Add opt-in memory controls and retention.
75. Add permission-aware retrieval.
76. Complete audit history and export.
77. Add protected credential vault integration.
78. Add privacy and data-retention controls.
79. Complete prompt-injection and tool-output defenses.
80. Implement and test emergency stop.

**Exit gate:** Security and reliability suites pass, with remaining risks documented.

## Phase 8 — Dashboard and production (Steps 81–90)

81. Build desktop dashboard shell.
82. Add voice/session panel.
83. Add task/activity timeline.
84. Add approval review panel.
85. Add permissions and connected-app panel.
86. Add memory and privacy panel.
87. Add API usage, budget, and quota panel.
88. Build unit, integration, security, and end-to-end test suites.
89. Package and sign the Windows application/agent.
90. Prepare deployment, monitoring, support, and release process.

**Exit gate:** Production-readiness review, documented limitations, rollback plan, and user acceptance.

## Initial benchmark scenarios

- Research a topic, collect sources, and save a summary.
- Find relevant papers and download only user-approved files.
- Run a MATLAB experiment locally and report measured output.
- Diagnose a supported VS Code project issue.
- Find duplicate files but request approval before deletion.
- Create an Excel report and verify the saved workbook.
- Fill a web form but stop before final submission.
- Transfer context across two supported applications.
- Recover safely after internet interruption.
- Activate emergency stop during a multi-step task.

## Proposed measurable test targets

These are initial targets, not current performance claims:

- At least 95% transcription accuracy on a defined command test corpus.
- Wake-word false activation and missed detection measured under realistic noise.
- 100 successful push-to-talk session starts in 100 controlled attempts.
- 100 simulated network interruptions with safe reconciliation.
- Zero unauthorized operations accepted in the defined security suite.
- At least 99/100 supported application launches.
- At least 95% completion on defined supported browser/UI benchmarks.
- 100% expected file-state match in deterministic file-operation tests.
- At least 95% completion on the defined multi-step workflow benchmark.
- Zero duplicate non-idempotent actions during tested retries and reconnects.
- Zero high-risk actions without required approval.
- No new action starts after cancellation acknowledgement.
- No success report without sufficient verification evidence.
- No secrets or private file contents exposed in prompts/logs except explicitly approved disclosure.
- Measure median and p95 latency, cost per successful task, CPU/RAM use, and recovery rates.

## Recommended first implementation milestone

After design approval, build a narrow vertical slice:

1. Desktop text interface with clear task state and stop control.
2. Cloud request handling and structured plan output.
3. Authenticated outbound Windows-agent connection.
4. Typed tool registry and local policy enforcement.
5. One harmless read-only capability, such as active-window/application discovery.
6. Evidence-backed result, audit event, and usage record.

Do not begin with unrestricted mouse/keyboard control, broad shell access, memory, or dozens of connectors. Expand only after this first slice is secure, testable, and reliable.

## Open decisions before implementation

- Cloud provider, model, and voice endpoints.
- Monthly API budget and quota thresholds.
- Wake-word engine and activation behavior.
- Backend hosting and database deployment.
- Initial MVP application/connector priorities.
- Data retention periods and telemetry defaults.
- Supported Windows versions beyond the initial Windows 11 target.
