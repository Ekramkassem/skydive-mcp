# Windows Drive integration

The native Windows client supports full-desktop Drive using the SendInput backend. Unlike Background, it may switch between apps.

The desktop UI offers Dry Run, Background, Guide and Drive. Selecting Drive always targets the full desktop and never silently reuses an app-only target.

Every real Drive session opens a native Windows confirmation with No selected by default. The command-line parser and MCP cannot set drive_consent; only a positive local approval in the native Windows dialog can set it for that run. Fake backends reject Drive entirely.

The existing Esc-twice takeover, input release, and desktop Stop paths remain active. High-risk action confirmation requests are still denied by default.

This is experimental until the local Windows desktop has actually tested the consent, Stop, Esc-twice, input-release and cross-app behavior.

Build the two EXEs with the Windows Drive Actions workflow. No Rust installation is required on the local machine.
