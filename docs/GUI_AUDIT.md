# Desktop interface audit against Apple’s Human Interface Guidelines

## Second pass

December 24, 2026 · Development changes after [9052719](https://github.com/jonahsaunders/Gearforge-Studio/commit/905271954bf54fafc3950d73a349eb7dc8030311)

The [design and focus screenshots](GALLERY.md#development-workspace) show the
same 12:1 hybrid example. The [user guide](USER_GUIDE.md#windows-appearance-and-keyboard-controls)
lists the new shortcuts and the simulation controls.

| Apple guidance | How to check this build |
| --- | --- |
| [Designing for macOS](https://developer.apple.com/design/human-interface-guidelines/designing-for-macos) | Open several studies, switch documents from Window and revisit a project through File → Open Recent. Use Clear Menu to forget the paths. |
| [Sidebars](https://developer.apple.com/design/human-interface-guidelines/sidebars) | Use the labeled workspace icons or Cmd/Ctrl+1–5. Hide the sidebar independently or use Focus Assembly to reserve more space for CAD. |
| [Keyboards](https://developer.apple.com/design/human-interface-guidelines/keyboards) | Use Cmd/Ctrl+Shift+P to find an enabled command, a study section or a labeled field. Use Cmd/Ctrl+F for the catalog and reports. Check Return, Escape, selection and table copying. |
| [Focus and selection](https://developer.apple.com/design/human-interface-guidelines/focus-and-selection) | Order and filter a multiselection. Confirm the active design follows its identity, hidden rows cannot enter comparisons, and an empty selection clears the inspector. |
| [Progress indicators](https://developer.apple.com/design/human-interface-guidelines/progress-indicators) | Run and cancel a job. The progress row appears only during work. Change inputs during a search and check that late results stay unavailable. |
| [Color](https://developer.apple.com/design/human-interface-guidelines/color) | Switch appearances and increase text size. Confirm the sidebar symbols and metrics follow palette changes and the sweep states how many points meet the load in text. |

### Calculation correction

Repeated gear pairs previously shared a single mutable stage inside a train.
That could replace the first stage’s speed, torque or printed bore with the
second stage’s values. Recalculate any affected designs, check the shaft fits
and replace prior exports. A matching candidate ID alone cannot distinguish
the two calculations.

Across all seven bundled gearbox examples, 239 displayed designs retained
their ordered IDs, with unchanged evaluation and rejection counts. The
commercial example has one corrected design and the helical example has five.
In those helical designs the first printed driver now matches its 8 mm input
shaft, while the next driver keeps its 10 mm bore. Regression tests check
separate stage loads, bore assignment and bill of materials entries.

### Performance verification

These are local Linux measurements from Python 3.12.16, PySide6 Essentials
6.11.3 and Qt offscreen. The same benchmark script ran against the baseline
and the revised source using a shared 32,738-triangle preview. The last desktop tests
were still running during the comparison. Values are medians of elapsed time, with
different workloads measured separately. They do not predict Mac frame rates.

| Operation | Runs | Before | After |
| --- | ---: | ---: | ---: |
| Default search, 5,608 combinations | 3 | 4,259 ms | 2,498 ms |
| Select another design, synchronous work | 12 | 288 ms | 1.6 ms |
| Filter 5,000 added catalog rows, synchronous work | 6 | 437 ms | 7.2 ms |
| Render one CAD frame, 840 × 400 | 9 | 838 ms | 227 ms |
| Render one 2D layout frame, 840 × 400 | 9 | 28.3 ms | 20.7 ms |

Selection now defers report layout and the operating sweep until the relevant
workspace opens. Catalog filtering uses an in-memory text index and a Qt model
that supplies cells on demand. The two synchronous measurements exclude later
painting. CAD shading reuses part-local geometry and normals. The 2D layout
timing varied between runs. Under heavier concurrent load it went from 38.6 ms
to 43.6 ms, so these measurements do not establish a consistent 2D speedup.

Run the benchmark from the source directory after installing dependencies.

```bash
PYTHONPATH=src QT_QPA_PLATFORM=offscreen python scripts/benchmark_desktop.py --cad
```

Use the same script with the other checkout’s source on `PYTHONPATH` to compare
builds. CAD construction is outside the timed section. The optional
`--preview FILE` accepts a local JSON result from `build_preview` for the
default candidate. The script checks its ID before measuring.

### Scope of the checks

The existing suite passed 424 tests, including real CAD export, STEP
reimport and sampled tooth intersections. Twenty new cases passed across
the desktop, engine and CLI runs. The desktop render audit covers 224 views across five main workspaces and
51 sections in nine study editors, using light and dark palettes at 100% and
130% text. Automated coverage includes the command finder, all nine report
search bars, stale worker results, project snapshots, failed job setup,
selection, comparison, catalog sorting, clipboard access, camera views and
the CLI sweep. See the native Mac acceptance checklist below. Offscreen Qt
cannot validate Finder integration, native menu placement, VoiceOver,
trackpad behavior, code signing or notarization.

## First pass

Reviewed October 7, 2026, on the development branch after 1.0.0rc12.
The scope covers all five main workspaces, all nine engineering editors (51
sections), Settings, advanced requirements, comparison, file operations, worker
feedback, charts and reports. Changes preserve native Qt controls and window
frames. They do not imitate Apple materials or change the calculation methods.

This is a source, behavioral and Windows Qt rendering audit. **It is not Apple
certification, a real-Mac visual review, or a VoiceOver compatibility claim.**

## Findings and changes

| Area | Finding | Change and verification |
| --- | --- | --- |
| Study workflow | Complex editors blocked the entire app and opened further modal editors. | Nine independent, resizable study windows retain the main workspace and sibling studies. Child studies belong to the main window; closing one leaves other studies available. A regression checks that an unsaved study can cancel quitting. |
| Document controls | Study Save always opened a destination picker; editors had no common shortcuts or modified-file marker. | Existing documents save in place. File menus provide Open, Save, Save As, Export and Close with standard shortcuts. Titles show filename and unsaved state; Qt receives the represented file path. All nine editors test save, cancelled Save As, successful Save As and failed saves. |
| Action hierarchy | Long button rows forced wide windows; Return could activate an unrelated button. | Secondary commands wrap; Calculate, cancellation and Close use native button-box layout. Auto-default buttons are disabled in study editors. Return in a field does not open, save or calculate; Cmd/Ctrl+Return calculates explicitly. |
| Keyboard and menus | Study commands and workspace selection lacked menu access. Catalog/profile activation relied on double-click. | File/Edit/Study/Window menus accompany study controls. Main View commands select workspaces with Cmd/Ctrl+1–5. Catalog rows and saved profiles support keyboard activation. Full-screen and minimize commands remain native. |
| Adaptable layout | Several new forms could exceed available screen height, especially at larger text sizes. | Scrollable study sections, wrapping form rows and action rows keep controls reachable. Tabs scroll without truncating their full labels. Initial study size fits the available display. The design workspace stacks requirements above results in narrow windows. Advanced requirements scroll separately from Apply/Cancel. |
| Labels and focus | Some names, form buddies, source fields and chart selectors were missing. The CAD canvas had no visible focus cue. | Shared form associations, named study sections/status/tables and explicit selectors improve Qt accessibility metadata. The keyboard-controlled CAD canvas draws a focus border and takes focus on click. Numeric reports and exports remain alternatives to custom plots. |
| Dark appearance | Tooth, root and history charts and some report text hard-coded a light surface or dark ink. | Custom chart surfaces/text use palette roles; series colors are adjusted to at least 4.5:1 against the current chart background. In-app reports follow the palette and text settings while printable exports retain their own presentation. Palette/font changes preserve report text and do not revive cleared results. |
| Color-independent meaning | Some tooth and root plots used color as the only series cue. | Tooth segments and paired root/probe curves now use named solid, dotted or dashed patterns. Existing PASS/WARN/FAIL, overload and unavailable text remain visible. A heatmap still needs its assessment/export for precise numerical interpretation. |
| Progress and recovery | New menu commands could otherwise bypass busy-state button disabling. | Study menu actions mirror the underlying worker controls, including Save As; calculation cancellation remains available. Existing edit invalidation, worker cancellation and atomic export protections are retained. |
| Motion | CAD already used explicit playback with step/seek and reduced-motion support. | Retained and regression checked. No new automatic motion, translucency or decorative animation is introduced. The macOS preference is still read at launch. |
| Reports and comparison | Dense reports used fixed CSS fonts/colors; comparison had no explicit Close action. | The in-app report renderer uses the application font and palette without changing result text or exported HTML. Comparison has a named table and native Close button. |

The changes follow Apple’s guidance on [macOS window behavior and command access](https://developer.apple.com/design/human-interface-guidelines/designing-for-macos),
[keeping modal tasks focused](https://developer.apple.com/design/human-interface-guidelines/modality),
[adaptable native windows](https://developer.apple.com/design/human-interface-guidelines/windows),
[keyboard conventions](https://developer.apple.com/design/human-interface-guidelines/keyboards),
[larger text, contrast and accessibility](https://developer.apple.com/design/human-interface-guidelines/accessibility),
and [Dark Mode](https://developer.apple.com/design/human-interface-guidelines/dark-mode).

## Reproducible evidence

- `python -m pytest tests/test_desktop_guidelines.py -q` exercises the shared
  document, layout, keyboard, color and report behaviors. Existing GUI tests also
  cover cancellation, file roundtrips and stale-result protection.
- `python scripts/audit_desktop.py` renders **224 views**: five main pages plus
  51 study sections, each at 1024 × 768 in light/dark and 100%/130% text. These
  input/empty-state images and their hashes are written to `build/gui-audit/`.
- `python scripts/capture_screenshots.py` renders **19 calculated example views**,
  including actual CAD, reports and engineering plots. The current gallery and
  [capture manifest](../screenshots/captures-all.json) contain the refreshed images.
- `python scripts/capture_screenshots.py --section studies --appearance dark
  --text-scale 1.3 --out build/gui-dark` exercises all nine editors with calculated
  example results, including fixed-point stress and both history plot views.
- [GUI_VALIDATION.json](GUI_VALIDATION.json) records the exact local verification
  results and source fingerprints. Offscreen images are not macOS screenshots.

## Appearance examples

Calculated root stress in dark appearance with 130% text:

![Root stress with compact keyboard-accessible selectors and a dark chart surface](../screenshots/root-dark.png)

A 1024 × 768 design workspace with 130% text stacks its panels and scrolls vertically:

![Large-text design workspace with requirements above results](../screenshots/layout-large-text.png)

## Remaining native-Mac acceptance work

A real supported Mac is required for the following checks; Qt metadata or an
image render cannot establish the result:

1. Finder launch, project double-click, document proxy paths, application menu
   merging, Cmd shortcuts, full-screen behavior and moving between displays.
2. VoiceOver reading order, editable table cells, names/values, status announcements,
   native file sheets, Full Keyboard Access and Switch Control. Custom CAD/plot
   geometry still has no individually navigable accessibility tree.
3. Live system appearance changes, Increase Contrast, display scaling and native
   focus rings. Explicit appearance overrides depend on the Qt platform plugin.
4. Reduce Motion at launch and the user-controlled playback setting. Live changes
   to the OS Reduce Motion preference are not currently observed.
5. Developer ID signing, hardened runtime, notarization, stapling and Gatekeeper
   on the exact release bundle. Those packaging checks are distinct from this audit.

The CAD viewer intentionally keeps a dark technical surface in both appearances.
Very wide data tables and plot captions can scroll horizontally; they are not
shrunk into unreadable text. The app currently uses English UI text and does not
claim localization, complete screen-reader support or full HIG conformance.

Qt platform behavior is documented in [Qt for macOS](https://doc.qt.io/qtforpython-6/overviews/qtdoc-macos-issues.html).
