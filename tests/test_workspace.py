"""Regression coverage for the second desktop pass and its batch equivalent."""
import json
from dataclasses import asdict
from pathlib import Path

import pytest
from PySide6.QtCore import Qt, QTimer
from PySide6.QtTest import QTest
from PySide6.QtGui import QKeySequence
from PySide6.QtWidgets import QApplication, QDialog

from gearforge.app import MainWindow
from gearforge.cli import main
from gearforge.engine import synthesize
from gearforge.models import Project
from gearforge.workspace import CommandFinder, section_commands

EXAMPLE = Path(__file__).parents[1] / "examples" / "commercial-example.gearforge"


def test_repeated_pair_keeps_two_independent_load_paths(catalog):
    project = Project.load(EXAMPLE)
    result = synthesize(project.requirements, project.profile, catalog)
    # A single 2:1 template appears twice. Preserve its existing external ID.
    c = next(c for c in result.candidates if c.id == "818672fbee95")
    first, second = c.stages
    assert first is not second and first.driver is not second.driver
    assert first.input_rpm == 400
    assert second.input_rpm == 200
    assert first.output_torque_nm == pytest.approx(second.input_torque_nm)
    assert second.output_torque_nm == pytest.approx(project.requirements.output_torque_nm)
    assert first.input_torque_nm == pytest.approx(project.requirements.output_torque_nm / (c.ratio * c.efficiency))


def test_cli_sweep_test_load_limits_and_no_overwrite(tmp_path):
    path = tmp_path / "sweep.json"
    cmd = ["sweep", str(EXAMPLE), "--candidate", "818672fbee95", "--out", str(path)]
    assert main(cmd + ["--points", "201"]) == 1
    assert main(cmd + ["--load-nm", "nan"]) == 1
    assert not path.exists()
    assert main(cmd + ["--points", "7", "--load-nm", "50"]) == 0
    saved = path.read_bytes()
    data = json.loads(saved)
    assert data["sampled_mesh_check"] is None
    sweep = data["sweep"]
    assert sweep["candidate_id"] == "818672fbee95"
    assert sweep["project_load_nm"] == .025 and sweep["test_load_nm"] == 50
    assert len(sweep["points"]) == 7 and all(p["status"] == "Overload" for p in sweep["points"])
    assert main(cmd) == 1 and path.read_bytes() == saved


@pytest.fixture
def window(tmp_path):
    app = QApplication.instance() or QApplication([])
    main_window = MainWindow(tmp_path)
    main_window.error = lambda e: pytest.fail(str(e))
    main_window.show()
    assert main_window.open_project(EXAMPLE)
    main_window.search_snapshot = main_window.capture()
    main_window.search_catalog_text = main_window.catalog.export_csv()
    main_window.apply_result(asdict(synthesize(main_window.project.requirements,
                                               main_window.project.profile, main_window.catalog)))
    app.processEvents()
    yield main_window
    main_window.dirty = False
    main_window.close()
    main_window.deleteLater()
    app.processEvents()


@pytest.mark.gui
def test_reorder_compare_filter_and_clear_selection(window):
    w = window
    original = w.selected
    selection = w.candidate_table.selectionModel()
    selection.select(w.candidate_table.model().index(1, 0), selection.SelectionFlag.Rows | selection.SelectionFlag.Select)
    chosen = {c.id for c in w.selected_candidates()}
    assert len(chosen) == 2 and w.compare_button.isEnabled()
    w.candidate_sort.setCurrentIndex(2)
    assert w.selected is original
    assert {c.id for c in w.selected_candidates()} == chosen
    assert [c.backlash_deg for c in w.visible_candidates] == sorted(c.backlash_deg for c in w.candidates)
    w.candidate_table.selectRow(2)
    assert w.ready_payload()["candidate"]["id"] == w.visible_candidates[2].id
    w.candidate_filter.setCurrentIndex(3)
    assert not w.visible_candidates and not w.selected and not w.compare_button.isEnabled()
    assert w.candidates and w.viewer.candidate is None and not w.export_button.isEnabled()
    w.candidate_filter.setCurrentIndex(0)
    assert w.selected is w.visible_candidates[0]
    w.candidate_table.clearSelection()
    assert w.selected is None and w.metrics["ratio"].text() == "—"


@pytest.mark.gui
def test_deferred_pages_sweep_and_report_search(window):
    w = window
    assert w.sweep is None and w._report_for is None
    w.nav.setCurrentRow(4)
    assert len(w.sweep["points"]) == 25
    w.sweep_load.setValue(80)
    w.sweep_points.setValue(12)
    assert w.sim_table.rowCount() == 12 and w.sim_plot.load == 80
    assert all(p["status"] == "Overload" for p in w.sweep["points"])
    assert w.ready_payload()["requirements"]["output_torque_nm"] == .025
    assert not w.dirty
    w.sweep_reset.click()
    assert w.sweep["test_load_nm"] == .025
    w.nav.setCurrentRow(3)
    assert w._report_for is w.selected
    w.report_query.setText("Ratio error")
    w.find_report_text()
    assert w.report_browser.textCursor().selectedText().casefold() == "ratio error"
    w.find_report_text(True)
    assert not w.report_match.text()
    w.report_query.setText("this is not a report entry")
    w.find_report_text()
    assert w.report_match.text() == "No matches"
    w.nav.setCurrentRow(0)
    w.candidate_table.selectRow(1)
    assert w.sweep is None and w._report_for is None
    w.nav.setCurrentRow(4)
    assert w.sweep["candidate_id"] == w.selected.id


@pytest.mark.gui
def test_worker_results_and_project_snapshot_follow_current_inputs(window):
    w = window
    selected = w.selected
    w.fields["output_rpm"].setValue(110)
    assert not w.stale_label.isHidden()
    assert not w.step_button.isEnabled() and not w.sim_export_button.isEnabled()
    w.viewer.animate(True)
    assert not w.viewer.timer.isActive()
    w.capture()
    assert not w.project.selected_id and w.project.design_snapshot is None
    w.apply_result({})  # A response to the earlier request must be ignored.
    assert w.selected is selected and "changed" in w.notice.text()
    w.fields["output_rpm"].setValue(100)
    assert w.export_button.isEnabled()
    w.apply_result(dict(candidates=[], evaluated=2, elapsed_s=.1, rejected={"Ratio error": 2}, explanations=[]))
    assert w.selected is None and w.rejection_table.item(0, 1).text() == "2"
    assert w.inspection.tabText(w.inspection.currentIndex()) == "Search details"
    assert not w.report_exports[0].isEnabled()
    w.reset_results()
    assert w.rejection_table.rowCount() == 0


@pytest.mark.gui
def test_camera_presets_and_focus_reuse_mesh_and_stop_hidden_playback(window):
    w = window
    mesh = dict(name="gear", vertices=[[0,0,0],[1,0,0],[0,1,0]], triangles=[[0,1,2]],
                center=[0,0,0], shaft=0, source="print", color=[.1,.5,.9])
    w.apply_preview(dict(candidate_id=w.selected.id, meshes=[mesh]))
    cache = w.viewer._mesh_cache
    w.focus_action.setChecked(True)
    assert w.requirements_scroll.isHidden() and w.inspection.isHidden()
    for action in w.camera_menu.actions():
        action.trigger()
        assert w.viewer._mesh_cache is cache and not w.viewer.grab().isNull()
    w.viewer.reduced_motion = False
    w.viewer.animate(True)
    assert w.viewer.timer.isActive()
    w.nav.setCurrentRow(1)
    assert not w.viewer.timer.isActive() and not w.focus_action.isChecked()


@pytest.mark.gui
def test_catalog_filter_sort_copy_and_recent_projects(window, monkeypatch):
    w = window
    w.nav.setCurrentRow(1)
    first = w.catalog_rows[0]
    monkeypatch.setattr(w.catalog, "rows", lambda: pytest.fail("Filter reread SQLite"))
    w.catalog_query.setText(first["sku"].lower() + " " + first["supplier"].upper())
    assert first in w.catalog_rows
    w.catalog_query.clear()
    w.catalog_table.sortByColumn(4, Qt.DescendingOrder)
    assert [r["teeth"] for r in w.catalog_rows] == sorted([r["teeth"] for r in w.catalog_rows], reverse=True)
    w.catalog_table.selectRow(0)
    w.catalog_table.setFocus()
    QApplication.processEvents()
    QTest.keySequence(w.catalog_table, QKeySequence.Copy)
    assert QApplication.clipboard().text().splitlines()[1].startswith(w.catalog_rows[0]["sku"] + "\t")
    w.remember_project()
    w.rebuild_recent()
    assert [a.text() for a in w.recent_menu.actions() if str(EXAMPLE) in a.text()] == [str(EXAMPLE)]
    w.recent_menu.actions()[-1].trigger()
    w.rebuild_recent()
    assert w.recent_menu.actions()[0].text() == "No Recent Projects"


@pytest.mark.gui
def test_keyboard_command_finder_and_study_field_navigation(window):
    from gearforge.engineering_ui import EngineeringStudyDialog
    editor = EngineeringStudyDialog(window)
    editor.show()
    commands = list(section_commands(editor.tabs))
    finder = CommandFinder(editor, commands)
    finder.show()
    finder.query.setText("does not exist")
    assert finder.matches.count() == 0
    QTest.keyClick(finder.query, Qt.Key_Return)
    assert finder.isVisible()
    finder.query.setText("study NAME")
    assert finder.matches.count() >= 1
    index = finder.matches.currentItem().data(Qt.UserRole)
    QTest.keyClick(finder.query, Qt.Key_Return)
    assert finder.result() == QDialog.Accepted
    editor.tabs.setCurrentIndex(editor.tabs.count()-1)
    commands[index][1]()
    assert editor.tabs.currentIndex() == 0
    editor.dirty = False
    editor.close()


@pytest.mark.gui
def test_failed_job_setup_does_not_lock_commands(window, monkeypatch):
    errors = []
    window.error = lambda e: errors.append(str(e))
    def fail(*args):
        raise OSError("Disk full")
    monkeypatch.setattr("gearforge.app.atomic_text", fail)
    window.generate()
    assert errors == ["Disk full"]
    assert window.job_temp is window.process is None
    assert window.command_actions["Generate designs"].isEnabled()
    assert window.job_row.isHidden()


@pytest.mark.gui
def test_find_command_activates_the_requested_workspace_field(window):
    window.nav.setCurrentRow(4)

    def choose():
        dialog = QApplication.activeModalWidget()
        dialog.query.setText("input speed")
        QTest.keyClick(dialog.query, Qt.Key_Return)

    QTimer.singleShot(0, choose)
    window.find_command.trigger()
    QApplication.processEvents()
    assert window.nav.currentRow() == 0
    assert window.focusWidget() is window.fields["input_rpm"]
