##############################################
# Programmer: Adrien Dumont
# Class: ENSC 201-01, Fall 2026
# Programming Assignment #6
# 11/3/26
#
# Description: Unit tests for water_analysis.py. Tests get_numeric_columns(),
# extract_numeric_values(), and calculate_data() using small datasets with
# known expected results. Run with: pytest -v
#
# Floating-point results are compared with np.isclose(), because floats are
# not stored exactly and == can fail on values that are effectively equal.
#
# Notes: Written with help from Claude (Anthropic AI assistant).
##############################################
import numpy as np

from water_analysis import (get_numeric_columns, extract_numeric_values,
                            calculate_data)

# small sample in the same layout as LakeArthur.csv (BATT has blanks)
SAMPLE_HEADER = ["Date/Time(PST)", "BATT(V)", "pH(units)", "Temp(C)",
                 "Notes"]
SAMPLE_ROWS = [
    ["2/1/21 4:00", "10.6", "9.08", "4.57", "sensor note"],
    ["2/1/21 3:00", "", "9.01", "4.54", ""],
    ["2/1/21 2:00", "", "8.97", "4.49", ""],
    ["2/1/21 1:00", "12.4", "8.97", "4.49", ""],
]


#################################################
# get_numeric_columns() TESTS
#################################################
def test_get_numeric_columns_excludes_date_and_notes():
    """Tests that the Date/Time and Notes columns are left out."""
    assert get_numeric_columns(SAMPLE_HEADER) == ["BATT(V)", "pH(units)",
                                                  "Temp(C)"]


def test_get_numeric_columns_single_measurement():
    """Tests a header with only one measurement column."""
    assert get_numeric_columns(["Date", "pH", "Notes"]) == ["pH"]


#################################################
# extract_numeric_values() TESTS
#################################################
def test_extract_numeric_values_correct_column():
    """Tests that the values come from the requested column."""
    assert np.allclose(extract_numeric_values(SAMPLE_ROWS, 2),
                       [9.08, 9.01, 8.97, 8.97])


def test_extract_numeric_values_another_column():
    """Tests extracting a different column from the same rows."""
    assert np.allclose(extract_numeric_values(SAMPLE_ROWS, 3),
                       [4.57, 4.54, 4.49, 4.49])


def test_extract_numeric_values_skips_missing():
    """Tests that blank (missing) measurements are skipped."""
    assert np.allclose(extract_numeric_values(SAMPLE_ROWS, 1), [10.6, 12.4])


def test_extract_numeric_values_skips_invalid():
    """Tests that whitespace-only and non-numeric entries are skipped."""
    rows = [["d1", "5.0"], ["d2", "  "], ["d3", "N/A"], ["d4", "7"]]
    assert np.allclose(extract_numeric_values(rows, 1), [5.0, 7.0])


def test_extract_numeric_values_skips_error_codes():
    """Tests that the broken sensor's placeholder error codes are skipped."""
    rows = [["d1", "8.5"], ["d2", "-1310.72"], ["d3", "-131.072"],
            ["d4", "9.0"]]
    assert np.allclose(extract_numeric_values(rows, 1), [8.5, 9.0])


def test_extract_numeric_values_all_missing():
    """Tests that a column with no valid values gives an empty list."""
    rows = [["d1", ""], ["d2", ""]]
    assert extract_numeric_values(rows, 1) == []


def test_extract_numeric_values_returns_floats():
    """Tests that the extracted strings are converted to floats."""
    values = extract_numeric_values([["d1", "3"]], 1)
    assert isinstance(values[0], float)


#################################################
# calculate_data() TESTS
#################################################
def test_calculate_data_common_case():
    """Tests a textbook dataset whose population std dev is exactly 2."""
    count, mean, minimum, maximum, std_dev = calculate_data(
        [2, 4, 4, 4, 5, 5, 7, 9])
    assert count == 8
    assert np.isclose(mean, 5.0)
    assert np.isclose(minimum, 2.0)
    assert np.isclose(maximum, 9.0)
    assert np.isclose(std_dev, 2.0)


def test_calculate_data_single_value():
    """Tests one value: mean, min, and max equal it and std dev is 0."""
    count, mean, minimum, maximum, std_dev = calculate_data([4.5])
    assert count == 1
    assert np.isclose(mean, 4.5)
    assert np.isclose(minimum, 4.5)
    assert np.isclose(maximum, 4.5)
    assert np.isclose(std_dev, 0.0)


def test_calculate_data_identical_values():
    """Tests that identical values have a std dev of 0."""
    count, mean, minimum, maximum, std_dev = calculate_data([3, 3, 3])
    assert count == 3
    assert np.isclose(mean, 3.0)
    assert np.isclose(std_dev, 0.0)


def test_calculate_data_decimals_and_negatives():
    """Tests decimal and negative values: mean of [-1.5, 0.5, 2.5] is 0.5,
    and the std dev is sqrt((4 + 0 + 4) / 3) = sqrt(8/3).
    """
    count, mean, minimum, maximum, std_dev = calculate_data([-1.5, 0.5, 2.5])
    assert count == 3
    assert np.isclose(mean, 0.5)
    assert np.isclose(minimum, -1.5)
    assert np.isclose(maximum, 2.5)
    assert np.isclose(std_dev, np.sqrt(8 / 3))


def test_calculate_data_after_extraction():
    """Tests extraction and statistics together on the sample BATT column:
    [10.6, 12.4] has mean 11.5 and population std dev 0.9.
    """
    values = extract_numeric_values(SAMPLE_ROWS, 1)
    count, mean, minimum, maximum, std_dev = calculate_data(values)
    assert count == 2
    assert np.isclose(mean, 11.5)
    assert np.isclose(minimum, 10.6)
    assert np.isclose(maximum, 12.4)
    assert np.isclose(std_dev, 0.9)
