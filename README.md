<div align="center">

# Zombies Ate My Neighbors: Four Survivors

**An independent project exploring four-player local co-op for the PC port of _Zombies Ate My Neighbors_.**

[![Project status](https://img.shields.io/badge/status-pre--implementation-6b7280)](#project-status)
[![Target](https://img.shields.io/badge/target-PC-2563eb)](#project-scope)
[![Players](https://img.shields.io/badge/local%20players-4%20planned-7c3aed)](#design-goals)

[English](README.md) · [Español](README.es.md) · [Credits](CREDITS.md)

</div>

---

## Overview

**Zombies Ate My Neighbors: Four Survivors** is an independent fan project focused on extending the existing [unofficial PC port by moshferatu](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port) with support for **up to four local players**.

The project aims to build on the PC port's existing two-player implementation while preserving its original game behavior and introducing the additional systems required for a reliable four-player experience.

This repository is the home of the project's research, technical specifications, architecture decisions, implementation planning, and—when development reaches that stage—the project's own source changes.

## Project status

<sub>Current phase: research, technical design, and implementation preparation.</sub>

The four-player mode is **not yet implemented or available as a playable build**. The repository currently contains planning and technical documentation. Compilation, runtime validation, and gameplay tests must be completed before implementation milestones can be considered verified.

Progress will be reported according to evidence: documented, implemented, built, tested, or released. A planned feature must not be interpreted as an available feature.

## Design goals

The current design establishes these core goals:

- **Four local players:** extend the existing two-player PC port to support up to four simultaneous player characters.
- **Hybrid camera:** use a shared view while players remain sufficiently close, transition to split-screen as they move apart, and return to a shared view when they regroup.
- **Individual scoring:** each player maintains an independent score.
- **Individual lives:** each player has an independent life count.

Camera thresholds, split-screen layout, input assignment, and other implementation details remain subject to technical validation.

## Project scope

### Primary objective

Deliver a technically sound four-player local co-op extension for the existing PC port.

### Longer-term possibilities

Mobile adaptation and online multiplayer may be explored in the future. They are **not current deliverables** and are not prerequisites for the local co-op objective.

## Technical approach

The project follows an incremental approach:

1. Audit the existing PC port and identify assumptions tied to its two-player design.
2. Establish a four-player native player-management model without prematurely changing legacy game state.
3. Validate input handling, actor creation, scheduler capacity, camera behavior, HUD, and player-specific state.
4. Integrate changes in small, testable stages.
5. Verify behavior with reproducible tests before declaring milestones complete.

The existing PC port remains the technical foundation. This project does not claim that connecting additional controllers alone is sufficient to create additional in-game players.

## Upstream project

The work builds on:

**[moshferatu/zombies-ate-my-neighbors-pc-port](https://github.com/moshferatu/zombies-ate-my-neighbors-pc-port)**

That project is an unofficial PC port of the 1993 game. It provides the existing PC implementation and two-player functionality that Zombies Ate My Neighbors: Four Survivors intends to extend. Its authors, acknowledgements, and licensing terms remain distinct from this project; see [Credits and acknowledgements](CREDITS.md).

## Repository contents

Project documentation is organized around:

- Technical audits of the upstream port.
- Player-management design and implementation planning.
- Test strategy and verification criteria.
- Development-environment preparation.
- Research into relevant cooperative-development and testing methodologies.

Implementation status will be stated explicitly as source code is added. Documentation describing a proposed design is not evidence that the corresponding feature exists in the game.

## Requirements and game data

This repository does not include the original game ROM, game data, copyrighted assets, or a playable game build. A legally obtained copy of the original game may be required when building or running the upstream PC port; consult that project's documentation for its own requirements.

Do not submit ROM files or other copyrighted game assets to this repository.

## Credits

Zombies Ate My Neighbors: Four Survivors stands on the work of the original game developers and the maintainers of the PC port. It also references external research and testing methodologies.

See **[CREDITS.md](CREDITS.md)** for project attribution, upstream acknowledgements, and third-party references.

## Licensing and upstream code

The upstream PC port repository does not currently publish a project-wide license file, and GitHub reports no license for the repository as a whole. Its vendored LakeSnes component has a separate MIT license; that license does not cover the entire port.

No permission to reuse, modify, or redistribute the upstream port's code should be inferred from its public availability. The project must clarify the applicable rights and obtain the necessary authorization before incorporating upstream source or distributing a derivative build. This repository currently contains documentation and planning only; it does not include copied upstream game code.

## Legal notice

_Zombies Ate My Neighbors_ and all related names, characters, artwork, music, game data, and trademarks are the property of their respective rights holders. Zombies Ate My Neighbors: Four Survivors is an independent, unofficial fan project. It is not affiliated with, endorsed by, or sponsored by LucasArts, Konami, or the maintainers of the upstream PC port.

No ownership of the original game or its intellectual property is claimed.

## Contributing

Technical proposals, reproducible findings, and focused improvements are welcome. Before contributing code, please review the relevant design and implementation documents and keep changes isolated and testable.

Until a project-specific license is added, do not assume that this repository grants permission to reuse, redistribute, or sublicense its original materials. Third-party components remain subject to their respective licenses.

---

<div align="center">

**Independent fan project · Built upon the work of the original creators and upstream port maintainers**

</div>
