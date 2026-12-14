# Input Manager core v0.1

## Scope

This module manages explicit gamepad-to-player assignment and the publication of one normalized input sample per logical player and frame. It builds on the backend-neutral `InputFrame` container.

## Device identity and assignment

- A gamepad is identified by its backend instance ID, not its current enumeration index.
- Assignment is explicit; detection order never silently determines P1–P4.
- One gamepad instance may belong to at most one logical player.
- A player with an assigned gamepad must be explicitly unassigned or disconnected before a different gamepad can replace it.
- Keyboard input can be enabled independently per player and can coexist with a gamepad.
- Disconnect, unassignment, and any binding change clear that player's current frame sample. Disconnect does not unregister the logical player or reassign another device.

## Frame contract

The capture/normalization layer publishes one combined `PlayerInputSample` per player and frame. If keyboard and gamepad are both enabled, the caller is responsible for combining their inputs before publication; this module deliberately does not invent button precedence, axis arbitration, dead zones, or hotkey policy.

Starting a frame invalidates all previous samples to prevent stale input. Disconnect and explicit unassignment also clear the affected player's current sample.

## Compatibility boundary

This module does not change `MOVIE_PORTS`, `Movie.track`, `MovieInput.port`, SNES controller writes, or WRAM. It does not poll SDL, enumerate devices, translate physical buttons, or call `snes_setButtonState`. A later SDL adapter must route only P1/P2 through the original two-port path; P3/P4 must be consumed by native player runtime code.

## Validation

Thirteen unit tests cover stable device identity, unique assignment, explicit replacement, keyboard/gamepad coexistence, disconnect cleanup, stale-sample invalidation, frame reset, source validation, and invalid arguments. CI validates the isolated manager only, not SDL or game runtime integration.
