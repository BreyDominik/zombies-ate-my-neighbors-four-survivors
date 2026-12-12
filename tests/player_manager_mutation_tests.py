#!/usr/bin/env python3
"""Run deterministic mutation checks against the isolated Player Manager tests.

Each mutant is compiled in a temporary directory. The production sources in the
working tree are never modified. A mutant is considered killed only when the
existing unit-test executable runs successfully as a build and then exits
non-zero because an assertion detects the injected defect.
"""

from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "src" / "player_manager.c"
HEADER = ROOT / "src" / "player_manager.h"
TESTS = ROOT / "tests" / "player_manager_tests.c"
CC = os.environ.get("CC", "cc")


def replace_once(text: str, old: str, new: str, label: str) -> str:
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected one source match, found {count}")
    return text.replace(old, new, 1)


def mutate_capacity(header: str, source: str) -> tuple[str, str]:
    return header.replace("#define PLAYER_MANAGER_CAPACITY 4u",
                          "#define PLAYER_MANAGER_CAPACITY 2u", 1), source


def mutate_reject_p4(header: str, source: str) -> tuple[str, str]:
    return header, replace_once(
        source,
        "return (unsigned int)id < PLAYER_MANAGER_CAPACITY;",
        "return (unsigned int)id < PLAYER_MANAGER_CAPACITY - 1u;",
        "reject P4",
    )


def mutate_allow_duplicate(header: str, source: str) -> tuple[str, str]:
    return header, replace_once(
        source,
        "if (player->registered) {",
        "if (false) {",
        "allow duplicate registration",
    )


def mutate_unregister_all(header: str, source: str) -> tuple[str, str]:
    old = """  player->registered = false;
  player->state = PLAYER_LIFECYCLE_UNREGISTERED;
  return PLAYER_MANAGER_OK;
"""
    new = """  {
    size_t i;
    for (i = 0; i < PLAYER_MANAGER_CAPACITY; ++i) {
      manager->slots[i].registered = false;
      manager->slots[i].state = PLAYER_LIFECYCLE_UNREGISTERED;
    }
  }
  return PLAYER_MANAGER_OK;
"""
    return header, replace_once(source, old, new, "unregister all players")


def mutate_allow_invalid_activation(header: str, source: str) -> tuple[str, str]:
    return header, replace_once(
        source,
        "if (player->state != PLAYER_LIFECYCLE_READY) {",
        "if (false) {",
        "allow invalid activation",
    )


def mutate_reverse_enumeration(header: str, source: str) -> tuple[str, str]:
    old_registered = """  for (i = 0; i < PLAYER_MANAGER_CAPACITY && written < capacity; ++i) {
    if (manager->slots[i].registered) {
      out_ids[written] = manager->slots[i].id;
"""
    new_registered = """  for (i = PLAYER_MANAGER_CAPACITY; i > 0u && written < capacity; --i) {
    if (manager->slots[i - 1u].registered) {
      out_ids[written] = manager->slots[i - 1u].id;
"""
    source = replace_once(source, old_registered, new_registered,
                          "reverse registered enumeration")

    old_active = """  for (i = 0; i < PLAYER_MANAGER_CAPACITY && written < capacity; ++i) {
    if (manager->slots[i].registered &&
        manager->slots[i].state == PLAYER_LIFECYCLE_ACTIVE) {
      out_ids[written] = manager->slots[i].id;
"""
    new_active = """  for (i = PLAYER_MANAGER_CAPACITY; i > 0u && written < capacity; --i) {
    if (manager->slots[i - 1u].registered &&
        manager->slots[i - 1u].state == PLAYER_LIFECYCLE_ACTIVE) {
      out_ids[written] = manager->slots[i - 1u].id;
"""
    source = replace_once(source, old_active, new_active,
                          "reverse active enumeration")
    return header, source


def mutate_ready_counted_as_active(header: str, source: str) -> tuple[str, str]:
    target = "manager->slots[i].state == PLAYER_LIFECYCLE_ACTIVE) {"
    if target not in source:
        raise RuntimeError("count READY players as active: source match not found")
    return header, source.replace(
        target,
        "manager->slots[i].state != PLAYER_LIFECYCLE_UNREGISTERED) {",
        1,
    )


MUTANTS = (
    ("MUT-01 capacity limited to two", mutate_capacity),
    ("MUT-02 P4 rejected by ID validation", mutate_reject_p4),
    ("MUT-03 duplicate registration accepted", mutate_allow_duplicate),
    ("MUT-04 unregister clears every player", mutate_unregister_all),
    ("MUT-07 invalid activation accepted", mutate_allow_invalid_activation),
    ("MUT-06 player enumeration reversed", mutate_reverse_enumeration),
    ("MUT-13 READY players counted as active", mutate_ready_counted_as_active),
)


def main() -> int:
    original_header = HEADER.read_text(encoding="utf-8")
    original_source = SOURCE.read_text(encoding="utf-8")
    failures: list[str] = []

    with tempfile.TemporaryDirectory(prefix="player-manager-mutation-") as tmp:
        temp_root = Path(tmp)
        for name, mutation in MUTANTS:
            mutated_header, mutated_source = mutation(original_header, original_source)
            mutant_dir = temp_root / name.split()[0]
            mutant_dir.mkdir()
            header_path = mutant_dir / "player_manager.h"
            source_path = mutant_dir / "player_manager.c"
            binary_path = mutant_dir / "player_manager_mutant_tests"
            header_path.write_text(mutated_header, encoding="utf-8")
            source_path.write_text(mutated_source, encoding="utf-8")

            build = subprocess.run(
                [CC, "-std=c11", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
                 "-I", str(mutant_dir), str(source_path), str(TESTS),
                 "-o", str(binary_path)],
                text=True, capture_output=True, check=False,
            )
            if build.returncode != 0:
                failures.append(f"{name}: mutant did not compile")
                print(f"ERROR {name}: compilation failed")
                print(build.stderr)
                continue

            run = subprocess.run(
                [str(binary_path)], text=True, capture_output=True, check=False
            )
            if run.returncode == 0:
                failures.append(f"{name}: mutant survived the test suite")
                print(f"SURVIVED {name}")
            else:
                print(f"KILLED {name}")
                if run.stdout:
                    print(run.stdout.rstrip())

    if failures:
        print("\nMutation testing failed:")
        for failure in failures:
            print(f"- {failure}")
        return 1

    print(f"\nAll {len(MUTANTS)} deliberate mutants were detected.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
