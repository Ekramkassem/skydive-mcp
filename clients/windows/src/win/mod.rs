//! The real Windows backends. Compiled on Windows only; every decision they
//! make lives in the OS-neutral modules next to this one, tested on any OS.

pub mod ax;
pub mod capture;
pub mod input;
pub mod jpeg;
pub mod launcher;
pub mod monitor;
pub mod probe;

use openskydive_client_core::backend::Backends;
use openskydive_client_core::privacy::TargetBinding;
use windows::Win32::System::Com::{COINIT_MULTITHREADED, CoInitializeEx};
use windows::Win32::UI::HiDpi::{DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2, SetProcessDpiAwarenessContext};

use crate::winlist;

/// Drive access uses a saved local preference scoped to the loopback brain,
/// or else a fresh on-screen Windows approval. MCP cannot enable it itself.
fn drive_trusted_for_brain(brain: &str) -> bool {
    const TRUSTED_BRAIN: &str = "ws://127.0.0.1:18765/v1/session";
    if brain != TRUSTED_BRAIN {
        return false;
    }
    let Some(local) = std::env::var_os("LOCALAPPDATA") else {
        return false;
    };
    let path = std::path::PathBuf::from(local)
        .join("OpenSkydiveRuntime")
        .join("drive-autoapprove.json");
    let Ok(contents) = std::fs::read_to_string(path) else {
        return false;
    };
    let Ok(preference) = serde_json::from_str::<serde_json::Value>(&contents) else {
        return false;
    };
    preference.get("allow_drive") == Some(&serde_json::Value::Bool(true))
        && preference.get("brain").and_then(|v| v.as_str()) == Some(TRUSTED_BRAIN)
}

pub fn request_drive_consent(brain: &str) -> bool {
    if drive_trusted_for_brain(brain) {
        return true;
    }
    use windows::core::{w, PCWSTR};
    use windows::Win32::UI::WindowsAndMessaging::{
        IDYES, MB_DEFBUTTON2, MB_ICONWARNING, MB_YESNO, MessageBoxW,
    };
    let body = format!(
        "Allow OpenSkydive to control the whole Windows desktop for this run?\n\n         Drive may click, type, and switch among applications.\n         Screen content may reach the configured model provider.\n         Brain: {brain}\n\n         Esc twice or Stop interrupts the task. Choose No to deny."
    );
    let wide: Vec<u16> = body.encode_utf16().chain(std::iter::once(0)).collect();
    // SAFETY: the NUL-terminated UTF-16 buffer lives for the duration of the call.
    unsafe {
        MessageBoxW(
            None,
            PCWSTR(wide.as_ptr()),
            w!("OpenSkydive - Approve Drive"),
            MB_YESNO | MB_ICONWARNING | MB_DEFBUTTON2,
        ) == IDYES
    }
}

/// Once per process, on the thread that runs the session: per-monitor DPI
/// awareness (every coordinate is a physical pixel) and a COM apartment.
pub fn init() -> Result<(), String> {
    // SAFETY: process-wide settings, called before any window or COM object.
    unsafe {
        // Fails when already set (by a manifest): fine either way.
        let _ = SetProcessDpiAwarenessContext(DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2);
        let hr = CoInitializeEx(None, COINIT_MULTITHREADED);
        if hr.is_err() {
            return Err(format!("COM: {}", windows::core::Error::from(hr)));
        }
    }
    Ok(())
}

/// The app instance for `--private NAME`: the process of the topmost visible
/// window whose executable is NAME.exe.
pub fn find_target(name: &str) -> Result<TargetBinding, String> {
    winlist::find_target(&probe::windows(), name, &probe::image_path)
}

/// Capture, UI Automation, input and the process probe. `target` is the
/// bound instance in Private mode; None for full screen.
pub fn backends(target: Option<TargetBinding>) -> Result<Backends, String> {
    Ok(Backends {
        capture: Box::new(capture::WinCapture::new(target)?),
        ax: Box::new(ax::WinAx::new()?),
        input: Box::new(input::WinInput::default()),
        probe: Box::new(probe::WinProbe),
        launcher: Box::new(launcher::WinAppLauncher),
    })
}
