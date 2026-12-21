# Windows desktop capabilities: first increment

- Choose a display before starting a Windows session with the Display field or the native client's `--display N` option. Monitor 1 is primary; a missing display produces an error without sharing a different display. This does not switch an already-running session.
- The existing observe operation reports the capture display and normal screen-session monitor inventory. Private app sessions do not return monitor inventory.
- The new elements operation returns names, IDs, roles and enabled state for the current app-bound frame, without exporting the separate value field. Existing `act` commands can invoke an element ID through the existing safety checks. The Windows client revalidates element identity; this does not grant system-wide accessibility access.
- The offline Decider explicitly reports vision_backend_required instead of inventing a visual answer. Real image analysis and Dexter still require configured, approved backends.
- A native Windows app launch that gets ERROR_ELEVATION_REQUIRED reports needs_admin. No Windows prompt is bypassed, no credential is collected, and no action automatically resumes. Cancelled launches are distinct.
- Remaining: native Windows build and two-monitor smoke test, selecting a monitor inside a running session, named window listing/focus/move/close, scoped clipboard, vision provider + Dexter validation, and deployed connector registration. Existing OAuth, consent, and active clients were not changed.

## Verification

Ran the focused Python test functions against base 5adb2c7 and the patch using PYTHONPATH=src:tests. The new monitor metadata, offline Decider, and app element operation tests failed on the original behavior; the patched Python tests passed. The Rust tests are included but weren't executed: Cargo wasn't present in the available environments and the Rust toolchain download was blocked. Build on Windows using the existing Windows Drive build/test workflow before replacing binaries.
