"""Compatibility wrapper for the Re=2000 backward-facing-step study."""

from run_step_reynolds_study import DEFAULT_CASES, run_step_case_group


def run_high_re_step():
    run_step_case_group(2000, DEFAULT_CASES[2000])


if __name__ == "__main__":
    run_high_re_step()
