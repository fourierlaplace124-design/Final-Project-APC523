"""
Run backward-facing-step FDM studies for one or more Reynolds numbers.

Low and high Reynolds number cases share the same geometry and workflow.  The
case table below controls only Reynolds number, grids, final time, convection
scheme, and output directory.
"""

import csv
from pathlib import Path

from analyze_re20_refinement import build_re20_analysis
from batch_experiment import BatchExperimentManager


PROJECT_DIR = Path(__file__).resolve().parent
HOMEWORK_DIR = PROJECT_DIR.parent.parent

DEFAULT_CASES = {
    20: {
        "output_dir": HOMEWORK_DIR / "experiment_results_step",
        "max_time": 80.0,
        "spatial_scheme": "central",
        "force_rerun": True,
        "grids": [
            (80, 32),
            (120, 48),
            (160, 64),
            (200, 80),
            (240, 96),
            (280, 112),
            (320, 128),
        ],
        "rebuild_re20_analysis": True,
    },
    2000: {
        "output_dir": HOMEWORK_DIR / "experiment_results_step_re2000",
        "max_time": 10.0,
        "spatial_scheme": "upwind",
        "force_rerun": False,
        "grids": [
            (80, 32),
            (120, 48),
            (160, 64),
            (200, 80),
        ],
        "rebuild_re20_analysis": False,
    },
}


def _load_existing_rows(summary_file):
    if not summary_file.exists():
        return []
    with summary_file.open(newline="") as f:
        return list(csv.DictReader(f))


def _write_summary(summary_file, rows):
    fieldnames = sorted({key for row in rows for key in row.keys()})
    with summary_file.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def _case_key(row):
    return (str(row.get("reynolds")), str(row.get("nx")), str(row.get("ny")))


def run_step_case_group(reynolds_number, config):
    output_dir = Path(config["output_dir"])
    summary_file = output_dir / "summary_all_cases.csv"
    existing_rows = _load_existing_rows(summary_file)
    existing_keys = {_case_key(row) for row in existing_rows}
    force_rerun = config.get("force_rerun", False)

    manager = BatchExperimentManager(
        output_dir=str(output_dir),
        enable_fvm_baseline=False,
    )

    for nx, ny in config["grids"]:
        key = (str(reynolds_number), str(nx), str(ny))
        if key in existing_keys and not force_rerun:
            print(f"Skipping existing case Re{reynolds_number}_N{nx}x{ny}")
            continue
        if key in existing_keys and force_rerun:
            print(f"Rerunning existing case Re{reynolds_number}_N{nx}x{ny}")
            existing_rows = [row for row in existing_rows if _case_key(row) != key]
            existing_keys = {_case_key(row) for row in existing_rows}

        result = manager.run_single_case(
            reynolds_number=reynolds_number,
            nx=nx,
            ny=ny,
            max_time=config["max_time"],
            fvm_baseline=None,
            spatial_scheme=config["spatial_scheme"],
        )
        result["spatial_scheme"] = config["spatial_scheme"]
        existing_rows.append(result)
        _write_summary(summary_file, existing_rows)

        if config.get("rebuild_re20_analysis", False):
            build_re20_analysis(
                summary_file=summary_file,
                output_dir=output_dir / "re20_analysis",
            )

    _write_summary(summary_file, existing_rows)
    if config.get("rebuild_re20_analysis", False):
        build_re20_analysis(
            summary_file=summary_file,
            output_dir=output_dir / "re20_analysis",
        )
    print(f"Summary written to {summary_file}")


def run_step_reynolds_study(reynolds_numbers=(20, 2000), case_configs=None):
    case_configs = DEFAULT_CASES if case_configs is None else case_configs
    for reynolds_number in reynolds_numbers:
        if reynolds_number not in case_configs:
            raise ValueError(f"No step-flow case config for Re={reynolds_number}")
        run_step_case_group(reynolds_number, case_configs[reynolds_number])


if __name__ == "__main__":
    run_step_reynolds_study()
