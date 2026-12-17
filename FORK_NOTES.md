# Fork Notes

Working notes for the [GregVaz/Mouser](https://github.com/GregVaz/Mouser) fork of [TomBadash/Mouser](https://github.com/TomBadash/Mouser). Start here to continue the work from another computer or user account. For how the code works, see [DEVELOPMENT.md](DEVELOPMENT.md).

## Set up a new machine or user account

These steps are for macOS 14.4 or later. They need `git` and [uv](https://docs.astral.sh/uv/getting-started/installation/). The Python that ships with macOS is too old for Mouser, so uv downloads a separate Python 3.12.

```bash
git clone https://github.com/GregVaz/Mouser.git
cd Mouser
uv venv --seed --python 3.12 .venv
source .venv/bin/activate
python -m pip install --require-hashes -r requirements.txt
QT_QPA_PLATFORM=offscreen python -m unittest discover -s tests
./build_macos_app.sh
```

The tests have five [known failures on macOS](#known-test-failures-on-macos). The build creates `dist/Mouser.app`. To use it:

1. Quit Logitech Options+ if it is installed. The two apps conflict.
2. Move `dist/Mouser.app` to `/Applications` and open it.
3. In **System Settings → Privacy & Security → Accessibility**, enable **Mouser** only. Running `python main_qml.py` instead requires granting the permission to the terminal or to Python, which extends it to other scripts.

macOS may ask for the permission again after each rebuild, because the app is signed ad hoc.

Some things are not in git and stay with each user account:

| What | Where |
|---|---|
| Python environment and builds | `.venv/`, `build/`, `dist/` |
| Mouser settings and button mappings | `~/Library/Application Support/Mouser/config.json` |
| Logs | `~/Library/Logs/Mouser/` |

## Working on the fork

- Create branches from `master`, named `<type>/<short-description>`, for example `feat/mx-ergo-support`.
- Open pull requests against the fork. Without `--repo`, `gh` may target the original project:

  ```bash
  gh pr create --repo GregVaz/Mouser --base master
  ```

- To change a dependency, follow [Updating dependencies](DEVELOPMENT.md#updating-dependencies).

## Security review of v3.7.4

A read-only review of the source at commit `7bd6737` (December 2026) found no malicious code, telemetry or keylogging. On macOS the event tap receives only mouse movement, extra mouse buttons and scrolling. The only network access is to GitHub, to check for updates. On macOS, updates are never installed automatically.

| Risk | Status |
|---|---|
| Dependencies were not pinned or verified | Fixed with a hashed lockfile |
| Release zips are not notarized, and release files can be replaced | Avoided by building from source |
| The Accessibility permission would give a compromised build control of the keyboard and mouse | Inherent to the app; grant it to `Mouser.app` only |
| The Windows updater checks a hash but no signature | Open; that updater is off by default |
| With per-app profiles, the log records which app triggered a profile change | Open; the log stays on the computer |
| On Linux, the `udev` rule lets any program in the session simulate input | Open; needed for remapping |

The review did not cover the contents of the PyPI packages, whether the published binaries match the source, or the app's behavior while running.

## Known test failures on macOS

CI runs only on Linux, where the suite passes. On macOS, these tests also fail on the original code:

- `test_mouse_hook_contract`: `test_dispatcher_monkeypatch_forwards_to_platform_module`
- `test_wheel_divert`, in `MacOSSuppressionTests`:
  - `test_both_axes_inverted_in_single_pass`
  - `test_horizontal_inversion_negates_axis_2_in_place`
  - `test_os_inversion_resumes_when_logitech_reconnects`
  - `test_os_inversion_runs_when_native_inactive`

The cause has not been investigated.

## Next: Logitech MX Ergo support

The MX Ergo has no profile of its own, so Mouser treats it as a generic mouse. `test_mx_ergo_issue_22_reports_precision_mode_without_support_claim` in `tests/test_logi_devices.py` already records what one unit reported:

- Product ID `0xB01D`, name `MX Ergo Multi-Device Trackball`
- Controls `0x0052` (middle), `0x0053` (back), `0x0056` (forward), `0x005B` and `0x005D` (horizontal scroll), `0x00D7` (virtual gesture button)
- Control `0x00ED`, the precision mode button, which Mouser lists as unsupported

To continue:

1. Connect the MX Ergo and copy its device info, as described in [CONTRIBUTING_DEVICES.md](CONTRIBUTING_DEVICES.md). Compare it with the values above.
2. Add the device to `core/logi_device_catalog.py`, with its image and button positions.
3. Test whether the precision mode button can be remapped. Its recorded flags, `0x0171`, include bit `0x0020`, which means Mouser should be able to intercept it.
4. Update the existing test, which expects the generic profile.
