"""
Build Re=20 solution-verification tables from experiment_results.

The finest available Re=20 grid is used as the numerical reference.  This is
solution verification, not a true-error estimate.
"""

import csv
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent
HOMEWORK_DIR = PROJECT_DIR.parent.parent
DEFAULT_OUTPUT_DIR = HOMEWORK_DIR / "experiment_results_step"


def _as_bool(value):
    return str(value).strip().lower() == "true"


def _status(row):
    if _as_bool(row.get("diverged", False)):
        return "diverged"
    if _as_bool(row.get("converged", False)):
        return "converged"
    return "not_converged"


def _relative_error(value, reference):
    if abs(reference) < 1e-14:
        return ""
    return abs(value - reference) / abs(reference)


def load_re20_rows(summary_file):
    rows = []
    with summary_file.open(newline="") as f:
        for row in csv.DictReader(f):
            if str(row.get("reynolds")) == "20":
                rows.append(row)
    rows.sort(key=lambda r: (int(float(r["nx"])), int(float(r["ny"]))))
    return rows


def build_re20_analysis(
    summary_file=None,
    output_dir=None,
):
    if summary_file is None:
        summary_file = DEFAULT_OUTPUT_DIR / "summary_all_cases.csv"
    if output_dir is None:
        output_dir = DEFAULT_OUTPUT_DIR / "re20_analysis"

    summary_file = Path(summary_file)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    rows = load_re20_rows(summary_file)
    if not rows:
        raise ValueError(f"No Re=20 rows found in {summary_file}")

    reference = rows[-1]
    reference_grid = f"{reference['nx']}x{reference['ny']}"
    quantities = ["C_d", "max_u", "max_v", "max_p"]

    residual_rows = []
    error_rows = []

    for row in rows:
        residual_rows.append({
            "grid": f"{row['nx']}x{row['ny']}",
            "h": max(float(row["dx"]), float(row["dy"])),
            "final_time": float(row["final_time"]),
            "final_steps": int(float(row["final_steps"])),
            "final_residual": float(row["final_residual"]),
            "status": _status(row),
        })

        if len(rows) < 2 or row is reference:
            continue

        error_row = {"grid": f"{row['nx']}x{row['ny']}"}
        for quantity in quantities:
            value = float(row[quantity])
            ref_value = float(reference[quantity])
            error_row[f"{quantity}_relative_error"] = _relative_error(value, ref_value)
        error_rows.append(error_row)

    residual_csv = output_dir / "re20_residuals.csv"
    with residual_csv.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=residual_rows[0].keys())
        writer.writeheader()
        writer.writerows(residual_rows)

    errors_csv = output_dir / "re20_finest_grid_errors.csv"
    if error_rows:
        with errors_csv.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=error_rows[0].keys())
            writer.writeheader()
            writer.writerows(error_rows)
    else:
        with errors_csv.open("w", newline="") as f:
            f.write("grid,C_d_relative_error,max_u_relative_error,max_v_relative_error,max_p_relative_error\n")

    markdown_file = output_dir / "re20_solution_verification.md"
    lines = [
        "# Re=20 Solution Verification",
        "",
        f"Numerical reference: finest available FDM grid `{reference_grid}`.",
        "",
        "## Residual History Summary",
        "",
        "| Grid | h | Final time | Steps | Final residual | Status |",
        "|---:|---:|---:|---:|---:|---|",
    ]

    for row in residual_rows:
        lines.append(
            f"| {row['grid']} | {row['h']:.3e} | {row['final_time']:.3f} | "
            f"{row['final_steps']} | {row['final_residual']:.3e} | {row['status']} |"
        )

    lines.extend([
        "",
        "## Relative Difference From Finest Grid",
        "",
        "| Grid | Cd error | max_u error | max_v error | max_p error |",
        "|---:|---:|---:|---:|---:|",
    ])

    if error_rows:
        for row in error_rows:
            lines.append(
                f"| {row['grid']} | {100 * row['C_d_relative_error']:.2f}% | "
                f"{100 * row['max_u_relative_error']:.2f}% | "
                f"{100 * row['max_v_relative_error']:.2f}% | "
                f"{100 * row['max_p_relative_error']:.2f}% |"
            )
    else:
        lines.append("| - | - | - | - | - |")

    lines.extend([
        "",
        "## Interpretation",
        "",
        "The Re=20 cases are steady, laminar backward-facing-step simulations. "
        "Because no analytical solution is available, the finest available FDM "
        "grid is used as a numerical reference rather than an exact solution. "
        "The reported differences therefore estimate solution sensitivity to "
        "grid refinement, not true error. If the residuals remain above the "
        "requested tolerance, the listed errors include both discretization "
        "error and incomplete iterative convergence error.",
        "",
    ])

    markdown_file.write_text("\n".join(lines))

    print(f"Wrote {markdown_file}")
    print(f"Wrote {residual_csv}")
    print(f"Wrote {errors_csv}")
    return {
        "markdown": markdown_file,
        "residual_csv": residual_csv,
        "errors_csv": errors_csv,
        "reference_grid": reference_grid,
        "n_rows": len(rows),
    }


if __name__ == "__main__":
    build_re20_analysis()
