##############################################
# Programmer: Adrien Dumont
# Class: ENSC 201-01, Fall 2026
# Programming Assignment #6
# 11/3/26
#
# Description: Lake Arthur water-quality data processor. Reads sensor data
# from LakeArthur.csv, asks the user which numeric measurement column to
# analyze, skips missing measurements (blank entries and the broken
# sensor's placeholder error codes), calculates summary statistics
# (count, mean, min, max, population standard deviation), and writes the
# results to summary_report.txt.
#
# Notes: Written with help from Claude (Anthropic AI assistant).
##############################################
import csv
import math
import os

# build paths from this script's folder so the program works no matter
# which directory it is run from
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILENAME = os.path.join(SCRIPT_DIR, "LakeArthur.csv")
REPORT_FILENAME = os.path.join(SCRIPT_DIR, "summary_report.txt")

# placeholder error codes the broken sensor wrote in place of real
# measurements (-1310.72 in most columns, -131.072 in the COND column)
ERROR_CODES = [-1310.72, -131.072]


def read_sensor_data(filename):
    """Reads the sensor data file into a header list and a list of rows.

    Args:
        filename (str): name of the CSV file to read

    Returns:
        list: the column names from the header row
        list: the data rows, each a list of strings (one per column)

    Notes:
        The csv module is used because the Notes column contains commas
        inside quoted text, which would break a simple split(","). The
        "utf-8-sig" encoding removes the hidden byte-order mark at the start
        of the file so the first column name reads correctly.
    """
    infile = open(filename, "r", encoding="utf-8-sig")
    reader = csv.reader(infile)

    header = next(reader)
    rows = []
    for row in reader:
        rows.append(row)

    infile.close()
    return header, rows


def get_numeric_columns(header):
    """Gets the names of the columns that contain numeric measurements.

    Args:
        header (list): the column names from the header row

    Returns:
        list: the column names, excluding Date/Time (first) and Notes (last)
    """
    return header[1:len(header) - 1]


def user_numeric_measurement(header):
    """Displays the numeric measurement columns and asks the user to choose
    one, reprompting until a valid choice is entered.

    Args:
        header (list): the column names from the header row

    Returns:
        int: the index (in the full header) of the column the user chose

    Notes:
        Assumes the user enters a whole number (non-numeric input is not
        handled).
    """
    numeric_columns = get_numeric_columns(header)

    print("Numeric measurement columns:")
    for i in range(len(numeric_columns)):
        print(f"{i + 1}. {numeric_columns[i]}")

    choice = int(input("Choose a column to analyze (number): "))

    # keep asking until the choice is one of the listed columns
    while choice < 1 or choice > len(numeric_columns):
        print(f"Error: please enter a number from 1 to "
              f"{len(numeric_columns)}.")
        choice = int(input("Choose a column to analyze (number): "))

    # menu numbers start at 1 and skip the Date/Time column at index 0,
    # so menu number N is header index N
    return choice


def extract_numeric_values(rows, column_index):
    """Extracts the valid numeric values from one column of the data,
    skipping missing or invalid measurements.

    Args:
        rows (list): the data rows, each a list of strings
        column_index (int): index of the column to extract

    Returns:
        list: the column's values converted to floats, with missing
            (blank), invalid (non-numeric), and placeholder error-code
            entries left out
    """
    values = []

    for row in rows:
        entry = row[column_index].strip()
        # missing measurements are stored as blank entries in the file
        if entry != "":
            try:
                value = float(entry)
                # skip the broken sensor's placeholder error codes
                if value not in ERROR_CODES:
                    values.append(value)
            except ValueError:
                pass  # skip any invalid (non-numeric) measurement

    return values


def calculate_data(values):
    """Calculates summary statistics for a list of numbers.

    Args:
        values (list): the numeric values to summarize

    Returns:
        int: the count of values
        float: the mean
        float: the minimum
        float: the maximum
        float: the population standard deviation

    Notes:
        Pre-condition: values contains at least one number.
    """
    count = len(values)
    mean = sum(values) / count
    minimum = min(values)
    maximum = max(values)

    # population standard deviation divides by count (not count - 1)
    squared_diff_total = 0
    for value in values:
        squared_diff_total = squared_diff_total + (value - mean) ** 2
    std_dev = math.sqrt(squared_diff_total / count)

    return count, mean, minimum, maximum, std_dev


def summarize(filename, column_name, count, mean, minimum, maximum,
              std_dev):
    """Writes a summary report of the statistics to a file.

    Args:
        filename (str): name of the report file to write
        column_name (str): name of the column that was analyzed
        count (int): the number of valid measurements
        mean (float): the mean of the measurements
        minimum (float): the minimum measurement
        maximum (float): the maximum measurement
        std_dev (float): the population standard deviation
    """
    outfile = open(filename, "w")

    outfile.write("Lake Arthur Water-Quality Summary Report\n")
    outfile.write("========================================\n")
    outfile.write(f"Measurement column: {column_name}\n")
    outfile.write(f"Count (valid measurements): {count}\n")
    outfile.write(f"Mean: {mean:.2f}\n")
    outfile.write(f"Minimum: {minimum:.2f}\n")
    outfile.write(f"Maximum: {maximum:.2f}\n")
    outfile.write(f"Standard deviation (population): {std_dev:.2f}\n")

    outfile.close()


def main():
    """Runs the Lake Arthur water-quality analysis: reads the data, asks the
    user for a column, calculates statistics, and writes the report.
    """
    print("=== Lake Arthur Water-Quality Analysis ===\n")
    header, rows = read_sensor_data(DATA_FILENAME)
    print(f"Read {len(rows)} rows from {DATA_FILENAME}\n")

    column_index = user_numeric_measurement(header)
    column_name = header[column_index]

    values = extract_numeric_values(rows, column_index)
    skipped = len(rows) - len(values)

    if len(values) == 0:
        print(f"No valid measurements found for {column_name}.")
    else:
        count, mean, minimum, maximum, std_dev = calculate_data(values)
        summarize(REPORT_FILENAME, column_name, count, mean, minimum,
                  maximum, std_dev)
        print(f"\nAnalyzed {column_name}: {count} valid measurements "
              f"({skipped} missing skipped)")
        print(f"Summary written to {REPORT_FILENAME}")


if __name__ == "__main__":
    main()
