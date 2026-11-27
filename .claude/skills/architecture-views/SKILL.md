---
name: architecture-views
description: How to describe a system's structure in text by C4 zoom levels (context, containers, components, code) and by Views and Beyond view types (module, component-and-connector, allocation, data), each with its element catalog and rationale. Use when an audit or a decision describes or compares structure.
---

# Architecture views

Two frames for describing structure. C4 fixes the zoom level; Views and Beyond fixes the
viewpoint. Use the smallest level and the fewest views the question needs.

## C4 levels

- **Context**: the system, its users and the systems it talks to. For whoever asks what
  the system is for.
- **Containers**: the separately running or deployed parts (programs, data stores) and
  how they talk. A program and a data store it owns are separate containers, even when
  both run on one machine.
- **Components**: the modules or packages inside one container, with their
  responsibilities and dependencies. Most structural findings live here.
- **Code**: classes and functions. Only for the element a finding is about.

## View types

- **Module views**: decomposition (what contains what), uses (what depends on what) and
  layers (allowed directions of dependency).
- **Component-and-connector views**: runtime elements and the connectors between them
  (calls, files, processes, locks).
- **Allocation views**: where the software runs and is installed: environments,
  processes, files on disk, the install footprint.
- **Data view**: entities, who owns each, where it is stored, its lifecycle and
  consistency rules.

## A view packet

Each view you describe has:

- a primary presentation: a short indented list or a table, never a picture assumed;
- an element catalog: each element's responsibility and interfaces;
- rationale: the drivers (by id) and decisions it serves;
- what it leaves out, so a reader does not take silence for absence.

## Placing a finding

Say which view and level a structural finding belongs to, such as "module view, layers,
component level". Two findings in different views about one element may be one cause.

## Text only

No diagram tooling is assumed. A table or an indented list is the presentation; element
names stay the same in every view.
