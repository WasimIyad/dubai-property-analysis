"""check(number, your_function, *inputs) compares your answer with the reference one."""
import sys

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from src.data import ROOT, load_transactions

sys.path.insert(0, str(ROOT / "solutions"))
import solutions  # noqa: E402


def check(number, func, *inputs):
    """Print the verdict and return True when the answer is right."""
    copies = [x.copy() for x in inputs]
    try:
        got = func(*copies)
        if got is None:
            print(f"Exercise {number}: not attempted yet.")
            return False
        want = getattr(solutions, f"ex{number}")(*[x.copy() for x in inputs])
        if number >= 10:
            _check_plot(got, want)
            plt.close(want.figure)
        elif isinstance(want, pd.DataFrame):
            pd.testing.assert_frame_equal(got, want, check_dtype=False, check_like=True, check_names=False)
            if number in (7, 9):
                assert list(got.index) == list(want.index), "Rows are in the wrong order."
        else:
            got, want = np.asarray(got), np.asarray(want)
            assert got.shape == want.shape, f"Shape is {got.shape}, expected {want.shape}."
            if want.dtype.kind == "f":
                assert np.allclose(got, want), "Some values differ."
            else:
                assert (got == want).all(), "Some values differ."
    except Exception as error:  # any failure should read as feedback, not stop the notebook
        print(f"Exercise {number}: not yet. {type(error).__name__}: {str(error)[:400]}")
        return False
    print(f"Exercise {number}: correct!")
    return True


def _check_plot(got, want):
    assert isinstance(got, plt.Axes), "Return the Axes object (ax)."
    assert got.has_data() or got.patches, "The chart is empty."
    assert got.get_title(), "Add a title."
    assert got.get_ylabel() or got.get_xlabel(), "Label your axes."
    if want.get_legend():
        assert got.get_legend(), "Add a legend."
        assert len(got.get_lines()) >= len(want.get_lines()), "Draw one line per column."


def prepared(stage):
    """Correct input for a notebook, so an unfinished earlier exercise never blocks you."""
    df = load_transactions()
    if stage == "raw":
        return df
    df = solutions.ex3(solutions.ex2(solutions.ex1(df)))
    if stage == "clean":
        return df
    df["PRICE_SQM"] = solutions.ex4(df["TRANS_VALUE"].to_numpy(), df["ACTUAL_AREA"].to_numpy())
    df = df[solutions.ex5(df["PRICE_SQM"].to_numpy())].copy()
    df["MONTH"] = df["INSTANCE_DATE"].dt.month
    return df
