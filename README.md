<!-- SPDX-License-Identifier: GPL-3.0-or-later -->

# TaskCompass

A traditional desktop task manager organized around responsibilities, objectives,
projects, and guided planning at quarterly, sprint, weekly, and daily horizons.

**Phase 1.3 was formally accepted by the owner on 2026-12-04 on Linux and native Windows MSYS2 UCRT64.**
The [Phase 1.3 milestone](docs/milestones/Phase1.3.md#2026-12-04--formal-phase-13-acceptance)
records the combined offline regressions, interactive acceptance, isolated
MariaDB validation and deferred recovery rehearsals. Earlier acceptance records
remain in [Phase 1.1](docs/milestones/Phase1.1.md) and
[Phase 1.2](docs/milestones/Phase1.2.md). The persistent desktop opens verified
schema 2 or 3. Phase 1.3 features require schema 3. Startup never applies migrations.

Milestone plans and results live under `docs/milestones/`.

[AGENTS.md](AGENTS.md) contains the permanent Codex development, safety and
milestone-reporting instructions for this repository.

Start with [Installation.md](docs/Installation.md) for Windows/UCRT64 and CentOS
Stream 9 prerequisites, MariaDB Server installation and service startup. See
[Building.md](docs/Building.md) for build/run/test commands, scripted database
setup, QMYSQL diagnostics and validation limitations.
For the scripted Windows Phase 1.1 sequence, use
[WindowsPhase1.1.md](docs/WindowsPhase1.1.md).

Read in this order:

1. [Requirements and open decisions](docs/Requirements.md)
2. [Architecture proposal and technology comparison](docs/Architecture.md)
3. [Preliminary relational model](docs/DataModel.md)
4. [Phased implementation roadmap](docs/Roadmap.md)
5. [Desktop interactions: progress, contexts, ordering, dates and filters](docs/Interactions.md)
6. [Licensing and redistribution review](docs/Licensing.md)
7. [Repository inspection and checkbook reuse findings](docs/Inspection.md)

Organization uses nested pillars and projects, with flat objectives owned by one
pillar or project. Tasks belong to one objective, directly to one project, or remain
independent. Primary task context is optional and independent of organizational ownership. Sprint
selection is independent of ownership; project-, objective- and sprint-oriented
views reference the same records. See the [logical model](docs/DataModel.md).

Development targets CentOS Stream 9 with a terminal/VIM workflow. Offline desktop
use comes first, with MariaDB on Linux and Windows builds on Windows. A native
iPhone app (possibly Android later) will have a separate UI, potentially fewer
features, and must also work offline. Qt Quick/QML is a provisional mobile option.
Hosted storage must remain possible through a future API. The phone will synchronize its offline
database bidirectionally with a TaskCompass service running on Linux or Windows
over the internet. Shared C++ domain/application logic stays independent of
Widgets and QML. See the architecture proposal for layer boundaries, coding
preferences, and remaining implementation decisions.

The persistent desktop supports user-defined contexts, numeric priorities,
grouped drag-and-drop and keyboard ordering, task types, editable due dates,
Done for Today, work history, and undo/redo. The original
`TaskCompassPrototype` remains an in-memory demonstration. Phase 1.4 implementation and acceptance are tracked in the
[Phase 1.4 milestone](docs/milestones/Phase1.4.md).

TaskCompass project-owned code and documentation are free software: you may
redistribute and/or modify them under the GNU General Public License as published
by the Free Software Foundation, either version 3 of the License, or (at your
option) any later version. SPDX: **GPL-3.0-or-later**. It is provided without
warranty; see [LICENSE](LICENSE). Third-party components retain their own licenses.
[Licensing.md](docs/Licensing.md) records dependency obligations and unresolved
native-iOS distribution concerns. No distribution exception is granted.
