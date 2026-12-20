# Windows Drive consent

The Windows client supports full-desktop Drive through the native SendInput backend.

## Persistent approval (optional)

To skip future Drive prompts for the current Windows account and the local brain only, create:

`%LOCALAPPDATA%\OpenSkydiveRuntime\drive-autoapprove.json`

with these exact contents:

```json
{
  "allow_drive": true,
  "brain": "ws://127.0.0.1:18765/v1/session"
}
```

This preference is *local only*. It is never sent to GitHub, and cannot be enabled through a remote MCP argument. The native client checks that the brain URL matches the loopback endpoint exactly. For all other URLs or if the file is absent, malformed or disabled, the Windows dialog remains the default.

To revoke unattended Drive, set `allow_drive` to `false` or delete the file, and terminate the running Drive client. The next session will require a local approval again.

Existing Escape-twice / Stop, active user takeover and high-risk confirmation denials remain enabled.

**Warning:** Persistent approval allows anyone who is already authorized to use this account's OpenSkydive MCP integration to control the desktop without another on-screen prompt. Protect the MCP OAuth account and access token. The Windows desktop must be unlocked for interactive input to function.

Build and test through `.github/workflows/windows-drive.yml`. Validate the change on a real Windows desktop; reboot persistence and unattended safety should be verified separately.
