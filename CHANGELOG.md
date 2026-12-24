# Unreleased

- Add workspace and study command search, report find, recent projects, window
  switching, table copying, assembly focus and standard camera views.
- Filter and reorder the design shortlist, copy comparisons and inspect
  failed checks even when a search returns no designs.
- Add adjustable load sweeps in the desktop and CLI and selectable mesh sampling.
- Reduce repeated catalog, search, CAD projection and hidden report work.
- Fix shared stage data when the same gear pair appears twice. Recalculate
  affected designs and regenerate their exports. First-stage speed, torque,
  printed bore, shaft checks and bill of materials can change under the same ID.
- Update PySide6 and shiboken6 together to 6.12.1. The Mac app now requires
  macOS 14.4 or later. Keep VTK at 9.6.2 for the current CadQuery build.
- Update wslink, FontTools, Pillow and setuptools. See SECURITY.md for the
  outstanding Pillow advisory and release check.

# 1.0.0rc13 — 2026-10-07

- Publish a complete Windows x64 installer executable and portable archive.
- Include the desktop/CAD runtime, Start Menu entry, per-user uninstall, checksums
  and installation verification without a separately installed Python.

- Audit all main pages and nine study editors against Apple’s desktop interface guidance.
- Add independent study windows, native document menus, Save/Save As behavior,
  unsaved indicators, wrapping actions, scrolling forms and narrow-window layouts.
- Make charts and in-app reports follow appearance and text settings; add line
  patterns, accessible labels, keyboard activation and a visible CAD focus cue.
- Refresh all 19 feature screenshots and add reproducible appearance/layout checks.
  Native macOS accessibility and menu acceptance remain a separate manual gate.

- Correct the driven-wheel flank/sign convention in root method revision 3;
  report signed mesh torque and member speed. Earlier wheel studies need
  recalculation before their signed fields are interpreted.
- Add and independently verify whole-gear annular meshes, coupled elastic
  influence matrices, unilateral torque sharing and nominal mating kinematics
  as numerical building blocks for the forthcoming full-cycle study.
- Add fixed body-frame material points to tooth-root elastic studies, retaining
  signed tensors and every containing element-side value across load positions.
- Add normal/shear plots, per-point mesh/sector checks, explicit unavailable
  states and manifest-protected CSV exports. Older studies open without probes.
- Independently compare 6,400 point-stress components with BSD scikit-fem;
  no new runtime dependency, restricted data or proprietary standard is needed.
- Full rolling-load histories, root fatigue qualification and production ratings
  remain incomplete. Fixed-point traces do not imply a complete loading cycle.

# 1.0.0rc12 — 2026-10-06

- Add original finite signed-stress rainflow counting with exact repeated-block
  acceleration and retained finite/cross-block half cycles.
- Add explicit uniaxial elastic S-N/mean-stress/Miner arithmetic, temperature and
  elastic limits, partial-damage status, duty/start coverage and evidence fields.
- Add a seven-tab editor, three plots, CSV import fingerprints, ordered sample
  buffers, cancellable workers, batch commands and manifest-protected exports.
- Compare 25,788 numerical quantities using separate MIT rainflow and 60-digit
  arithmetic on original publishable fixtures; no new runtime dependency.
- Actual gear histories, material durability and production ratings remain unqualified.

# 1.0.0rc11 — 2026-10-06

- Add original generated-profile Q9 plane elasticity with explicit material,
  support, patch loading, torque reversals and bounded field exports.
- Compare three mesh levels and a wider sector; retain unresolved sensitivity
  and evidence gaps without approving fatigue life or production strength.
- Add a seven-tab editor, cancellable calculation/export workers, stress maps,
  root curves, CLI, strict files and actual/unit-torque CSV plus VTK exports.
- Independently compare 4,582 quantities with BSD scikit-fem and verify analytic
  traction/bending patches. No restricted data or private solver is required.

# 1.0.0rc10 — 2026-10-06

- Add original rounded-rack spur tooth envelopes, continuous analytic fillets,
  involute joins, explicit tooth-thickness reduction and actual cutter evidence.
- Reject undercut/cusped/folded profiles using analytic regularity minima;
  compare the retained pair's nominal active path with the generated involute start.
- Add a four-tab editor, tooth/whole-gear views, strict study files, CLI and
  sampled DXF/SVG/CSV exports with complete inputs and integrity manifests.
- Independently compare 266 radial intersections against numerical cutter-pose
  optimization in seven original fixtures. No restricted data or new runtime dependency.
- Tooth-root stresses, fatigue, manufacturing acceptance and physical qualification remain.

# 1.0.0rc9 — 2026-10-06

- Add original passive thermal networks with editable bodies, heat paths and
  ordered phases. Keep heat capacities, losses and conductances explicit.
- Solve piecewise-constant heat balance using symmetric modes and energy
  integrals. Isolate continuous temperature extrema independently of plot samples.
- Add settled repeated-cycle temperatures and conservative bounds covering all
  warm-up cycles; distinguish bound exceedance from a calculated limit crossing.
- Add six desktop tabs, topology/phase editing, temperature diagrams, CLI,
  strict study files and traceable exports. Unknown inputs remain unavailable.
- Verify 3,539 values against a separate SciPy Radau/shooting calculation using
  original fixtures. No property table, loss map or runtime dependency is added.
- Production thermal, lubrication and physical gearbox qualification remain.

# 1.0.0rc8 — 2026-10-06

- Add external spur Hertz contact pressure, half-width and sliding diagrams with
  explicit full-load envelope or ideal equal-pair sharing. Exact one-sided
  interval limits determine maxima, independently of display samples.
- Add separate material/temperature evidence, pressure-life curves, scalar load
  factors and cycle accounting for each gear and torque flank. Keep curve
  extrapolation, unsupported contacts and production ratings unavailable.
- Add six desktop tabs, study transfer, CLI, strict saved inputs and traceable
  calculation exports; exercise every tab and all four native diagrams.
- Compare 208 values against a pinned MIT SlipPY solver in a separate process.
  Bundle only original numerical fixtures; add no runtime dependency.

# 1.0.0rc7 — 2026-10-06

- Add open shaft fatigue studies with material provenance, exact critical-section
  cuts, separate fatigue/static factors and declared finite-life curve bounds.
- Implement NASA RP-1123 rotating-bending/steady-torque arithmetic and retain
  unsupported axial/hollow/transient loading and missing evidence as unassessed.
- Add five desktop tabs, shaft-study transfer, CLI, strict saved inputs and
  calculation reports/manifests. Preserve every numeric input on editor round-trip.
- Verify 100 comparisons against independent Decimal arithmetic and the public
  NASA worked example; bundle no paid standards or restricted material tables.
- Exercise fatigue workflows in source and native desktop checks. Production
  gearbox design and service-life qualification remain outstanding.

# 1.0.0rc6 — 2026-10-06

- Add bearing assessments linked to complete, recalculated shaft studies.
- Calculate basic per-bearing L10 exposure across changing load/speed, reverse
  duty and stationary peaks. Require case-specific combined-load factors.
- Check explicit static safety, speed, minimum load, temperature, axial load,
  bore and misalignment limits; retain unknown inputs as unassessed.
- Add five desktop tabs, CLI commands, strict study files, source declarations
  and complete assessment exports with integrity manifests.
- Verify 218 values with separate 60-digit Decimal arithmetic; bundle only
  original synthetic examples and no manufacturer factor/rating table.
- Exercise bearing save/reload, all tabs, basic-life arithmetic and exports in
  native package checks. Production gearbox life remains unqualified.

# 1.0.0rc5 — 2026-10-06

- Add explicit shaft/support geometry, stepped solid or hollow sections, and
  operating cases with three-axis forces and couples.
- Resolve individual bearing reactions, two-plane bending, deflection/slope,
  axial movement, twist and nominal surface stress. Find continuous beam extrema
  between loads and section boundaries, rather than using drawing samples.
- Transfer every spur/helical duty case into a pinion or wheel shaft study,
  including the bending couple from off-axis helical thrust and balanced torque.
- Add a desktop editor, interactive load-path diagrams, strict save/reload,
  CLI operations and traceable calculation exports.
- Independently compare 1,452 numerical results with a pinned MIT-licensed
  PyNiteFEA reference in an isolated environment. No reference solver is bundled
  or added to the application's runtime dependencies.
- Extend native smoke checks to all six shaft-study tabs and verified exports.
  Bearing capacity, shaft fatigue and production service-life approval remain
  outstanding; nominal surface stress is not a fatigue assessment.

# 1.0.0rc4 — 2026-10-06

- Add a desktop engineering-study editor and batch commands for the agreed
  250 W, 1,500 rpm, 5:1 steel-spur development target.
- Calculate normal-system spur/helical geometry with profile shifts, operating
  center distance, contact ratios, tooth dimensions and geometric findings.
- Calculate signed quasi-static mesh loads, power balance and duty exposure;
  preserve editable inputs, method revision and a hash in calculation exports.
- Import a selected spur/helical stage using its required operating load.
- Correct helical contact-ratio and shaft-load screens to use the transverse
  pressure angle, consistent with the existing CAD implementation.
- Compare 72 dimensions/angles against a pinned, openly licensed FreeCAD Gears
  revision. The external reference is not a runtime dependency or bundled code.
- Require GitHub-publishable code, tests and bundled data. Proprietary standards
  are not a development dependency; production load/life ratings remain absent.

# 1.0.0rc3 — 2026-10-06

- Upgrade PySide6/Qt to 6.11.2 for upstream security fixes.
- Upgrade CadQuery/OCP/VTK to remove reported VTK advisories; pin the complete
  runtime dependency set and require Python 3.12–3.13.
- Reject malformed, duplicate-field, oversized and non-finite project inputs;
  validate saves and preserve the current document after failed Save As or
  cancelled recovery. Preserve CSV newlines and worker Unicode on Windows.
- Lock each application data directory; add verified offline backup/restore.
- Invalidate catalog search results on import and preserve project metadata,
  catalog snapshots, runtime provenance and hashes in design exports.
- Make unavailable production ratings explicit in machine-readable assessments
  and provide a production-required export guard. Final production engineering
  qualification remains outstanding; no load-rating method is newly claimed.
- Inventory all runtime dependency licenses and generate vulnerability/SBOM
  evidence; pin build actions and add deployment and qualification handoffs.

# Earlier unreleased improvements

- Install Qt's Linux runtime libraries in regression and release workflows,
  including the EGL library required by headless desktop tests.
- Exercise animation with Reduce Motion both enabled and disabled, independent
  of the CI host's accessibility preferences.
- Add six actual app captures to the README: exploded hybrid, planetary and
  helical CAD, component catalog, print calibration and design report. Refresh
  the design/simulation images and include a reproducible capture script.

# 1.0.0rc2 — 2026-10-06

Native appearance, accessible controls, keyboard/document behavior, deterministic
CAD playback and a simulation workspace with motor/load sweeps and sampled exact
tooth intersections. Windowed worker compatibility, macOS app metadata, version
checks, cross-platform CI and draft prerelease automation. See docs/RELEASE_NOTES.md
for details and platform validation limits.

# 1.0.0rc1

Initial working desktop release candidate. Adds bounded gearbox synthesis, component
catalogs, motor curves, engineering screens, native preview/comparison, calibration,
projects/autosave, CAD/report exports, CLI, tests and packaging. The CAD release scope
is prototype spur/helical/planetary; other families are concept-only. Commercial load
validation, specialized contact models and signed target-OS distributions remain open.
