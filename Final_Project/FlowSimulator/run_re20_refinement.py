"""Compatibility wrapper for the Re=20 backward-facing-step refinement study."""

from run_step_reynolds_study import DEFAULT_CASES, run_step_case_group


def run_re20_refinement():
    run_step_case_group(20, DEFAULT_CASES[20])


if __name__ == "__main__":
    run_re20_refinement()
