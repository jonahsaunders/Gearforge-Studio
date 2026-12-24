"""Measure desktop work on the current checkout using temporary user data.

Run with QT_QPA_PLATFORM=offscreen and PYTHONPATH=src. Add --cad to build a
real preview, or --preview FILE to reuse a local build_preview JSON result.
The measured times exclude CAD construction, disk I/O and startup.
"""
import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
from statistics import median
import tempfile
from time import perf_counter, process_time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    options = parser.add_mutually_exclusive_group()
    options.add_argument("--cad", action="store_true")
    options.add_argument("--preview", type=Path)
    args = parser.parse_args()
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from gearforge.app import MainWindow
    from gearforge.engine import synthesize
    from gearforge.geometry import build_preview

    app = QApplication.instance() or QApplication([])
    measurements = {}

    def measure(name, func, runs):
        samples = []
        cpu_samples = []
        for i in range(runs):
            start = perf_counter()
            cpu = process_time()
            result = func(i)
            cpu_samples.append(1000 * (process_time() - cpu))
            samples.append(1000 * (perf_counter() - start))
        measurements[name] = {"elapsed": round(median(samples), 2), "cpu": round(median(cpu_samples), 2)}
        return result

    with tempfile.TemporaryDirectory() as folder:
        window = MainWindow(folder)
        window.resize(1450, 980)
        window.show()
        app.processEvents()
        try:
            project = window.project
            result = measure("search_ms", lambda _: synthesize(project.requirements, project.profile, window.catalog), 3)
            measurements["evaluated"] = result.evaluated
            window.search_catalog_text = window.catalog.export_csv()
            window.search_snapshot = window.capture()
            window.apply_result(asdict(result))
            app.processEvents()
            measure("select_row_ms", lambda i: window.candidate_table.selectRow(i+1), 12)
            window.candidate_table.selectRow(0)
            window.viewer.setFixedSize(840, 400)
            app.processEvents()

            def render(i):
                window.viewer.phase = i / 7
                window.viewer.grab()

            measure("layout_frame_ms", render, 9)
            if args.preview or args.cad:
                preview = (json.loads(args.preview.read_text(encoding="utf-8")) if args.preview
                           else build_preview(**window.ready_payload()))
                if preview["candidate_id"] != window.selected.id:
                    raise ValueError("Preview does not match this build's default design")
                window.viewer.set_meshes(preview["meshes"])
                measurements["triangles"] = sum(len(m["triangles"]) for m in window.viewer.meshes)
                measure("cad_frame_ms", render, 9)

            header, row = window.catalog.export_csv().splitlines()[:2]
            sku = row.split(",")[0]
            records = [row.replace(sku, f"GEAR-{i:05d}", 1) for i in range(5000)]
            window.catalog.import_csv("\n".join([header, *records]))
            window.refresh_catalog()
            measure("catalog_filter_ms", lambda i: window.catalog_query.setText("GEAR-00" if i % 2 else "GEAR-0"), 6)
        finally:
            window.dirty = False
            window.close()
    print(json.dumps(measurements, indent=2))


if __name__ == "__main__":
    main()
