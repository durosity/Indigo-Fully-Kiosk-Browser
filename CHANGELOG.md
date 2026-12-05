# Changelog

## v1.0.2

### Fixes
- Action names now render correctly in Indigo (Actions.xml used the wrong tag for action names, so labels fell back to internal IDs).
- Removed the Take Photo and Trigger Motion Event actions, which called commands (`takePicture`, `triggerMotion`) that don't exist in the Fully Kiosk REST API.
- Remote Admin password is now URL-encoded, so passwords with `&`, `=`, `+`, spaces etc. work.
- Fixed `deviceInfo` response parsing: successful polls no longer log as API errors.
- Defensive type coercion on numeric/boolean states, so missing or null API fields don't crash state updates.
- Command callbacks use `time.sleep()` instead of `self.sleep()`.
- Removed unused `json` import.

### Security
- Password field is masked in the device config UI.
- Port is validated (integer 1–65535).

### Improvements
- `batteryLevel` is now the UI display state; the redundant `displayState` state was removed.
- Cleaner URL/params building helpers.
- Timeout and connection errors are distinguished from generic errors when sending commands.
- `update_frequency` is initialised in `__init__`.

### Breaking changes
- Take Photo and Trigger Motion Event actions removed (they never worked).
- `displayState` device state removed; use `batteryLevel`.

## v1.0.1

- Initial public release.
