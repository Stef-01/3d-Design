---
name: Project index
description: Unbranded engineering catalogue for A2L projects
colors:
  ice: "#a0d3e6"
  bg: "#090b0d"
  p: "#101316"
  f: "#f0f3f5"
  mid: "#adb6be"
  muted: "#939da5"
  line: "#292e32"
  rule: "#3e464c"
typography:
  body:
    fontFamily: "Helvetica Neue, Helvetica, Arial, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "SFMono-Regular, Consolas, Liberation Mono, monospace"
    fontSize: "11px"
    lineHeight: 1.4
    letterSpacing: "0.04em"
rounded:
  control: "2px"
  dialog: "3px"
spacing:
  sm: "8px"
  md: "16px"
  lg: "30px"
components:
  button-primary:
    backgroundColor: "#e6ebef"
    textColor: "#0a0d10"
    padding: "0 15px"
    rounded: "{rounded.control}"
  button-secondary:
    backgroundColor: "#21262a"
    textColor: "{colors.f}"
    rounded: "{rounded.control}"
  input:
    backgroundColor: "#0d1013"
    textColor: "{colors.f}"
    rounded: "{rounded.control}"
    padding: "9px"
  nav:
    textColor: "{colors.muted}"
  filter:
    backgroundColor: "#1e2529"
    padding: "5px 9px"
  ticket:
    padding: "15px"
    backgroundColor: "#121619"
---
# Project index

## Overview

**Creative North Star — “Project index”**

The engineering catalogue is dark, minimal and unbranded. Large model previews share the page with compact controls for filtering and ordering projects.

Thin rules separate the tools, project details and next action. Each preview distinguishes a CAD model from an illustration.

**Key characteristics**
- Restrained monochrome typography
- Registration marks around the model
- Visible controls for ordering and filtering

## Colors

Graphite surfaces carry off-white text and steel-grey labels. Ice blue indicates focus, hover and pinned states. Workflow stages use a small coloured marker beside a text label.

## Typography

The light page heading scales from 45 to 70 px on large screens. Project titles use regular weight at 21 to 30 px. Body copy uses 14 px. Compact monospaced labels show equipment, revision, status and counts.

## Layout

Centre the workspace at 89% width, capped at 1440 px. The board opens first, with five lanes from Idea to Complete. A lane with more than four cards is twice as wide and shows them in two columns, and an empty lane is half as wide. The project grid uses three preview columns, two on a tablet. At 810 px and below, stack projects and lanes, show cards as rows with the picture on the left, add jump links to each lane, wrap the toolbar, and keep ordering controls visible. The project table scrolls horizontally.

## Elevation & Depth

**The flat surface rule.** Reserve cast shadows for the rendered object. Separate controls and records with tone and hairline rules.

## Shapes

Square preview corners use short registration marks. Buttons and fields have 2 px radii. Dialogs use 3 px.

## Components

Underline the active navigation item. Use a pale primary action and dark secondary buttons. Filter selections appear as removable labels. A grip supports reordering and the pin keeps a project near the top. The board offers stage selection alongside drag and drop. Each card shows its picture, material, time and weight, and what to print first. A known fault replaces that last line, in amber with a warning icon.

## Do's and Don'ts

- Keep project organisation accessible on mobile.
- Pair status colour with text.
- Avoid logos and decorative orange accents.
- Avoid boxed panels around the full project entry.
