# Player Gameplay State Store v0.1

## Scope

This module adds isolated native gameplay fields for logical players P1–P4. It complements, rather than replaces, `player_state` (score and lives).

Fields:
- health;
- selected weapon and selected item;
- 14 weapon inventory slots and 12 item inventory slots;
- individual rescued-neighbor count.

## Representation

- Quantities are native unsigned integers, not SNES BCD.
- Inventory slot counts (14/12) mirror the audited legacy layout.
- Selection uses a zero-based slot index; `UINT16_MAX` means no selection.
- Health and rescue counts are stored without game-specific caps or award rules.
- The caller owns game policy, initialization values, slot-to-weapon/item mapping, and event attribution.
- Every field is indexed by stable `PlayerId`; no player state is stored in WRAM by this module.

## Compatibility boundary

The legacy port exposes two-player WRAM fields, including two health/selection values, two inventory blocks, and two rescue counters. This module deliberately does not map P3/P4 to guessed WRAM addresses and does not perform BCD conversion. A later compatibility adapter must explicitly translate P1/P2 values and be validated against the port's actual memory lifetime and gameplay routines.

The exact writer for ordinary rescue-counter increments remains unlocated. This module provides storage only; it does not claim that a particular collision or score callback represents a confirmed rescue event.

## Validation

The standalone test executable checks four-player isolation, initialization, inventory boundaries, selection sentinel, underflow/overflow rejection, rescue-count overflow, and clearing. It does not validate gameplay behavior, WRAM integration, ROM-dependent logic, or runtime performance.
