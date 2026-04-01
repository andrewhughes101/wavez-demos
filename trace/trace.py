#!/usr/bin/env python3
"""
Python script to format CICS Auxiliary Trace using DFHTU760
Equivalent to the FMTAUXT JCL
"""

import argparse
import os
import re
import tempfile
from pathlib import Path

from zoautil_py import mvscmd, ztypes


def filter_trace(trace_content, pattern, case_sensitive=True, context_lines=0):
    """
    Filter trace content by pattern

    Args:
        trace_content: The trace content to filter
        pattern: Regular expression pattern or plain text to search for
        case_sensitive: Whether the search should be case-sensitive (default: True)
        context_lines: Number of lines to show before and after each match (default: 0)

    Returns:
        Filtered trace content with matching lines
    """
    lines = trace_content.split('\n')
    matching_lines = []

    # Compile regex pattern
    flags = 0 if case_sensitive else re.IGNORECASE
    try:
        regex = re.compile(pattern, flags)
    except re.error as e:
        print(f"Invalid regex pattern: {e}")
        return ""

    # Find matching lines
    for i, line in enumerate(lines):
        if regex.search(line):
            # Calculate context range
            start = max(0, i - context_lines)
            end = min(len(lines), i + context_lines + 1)

            # Add context lines
            for j in range(start, end):
                line_marker = ">>> " if j == i else "    "
                matching_lines.append(f"{line_marker}{j+1:6d}: {lines[j]}")

            # Add separator if context lines are used
            if context_lines > 0 and i < len(lines) - 1:
                matching_lines.append("-" * 80)

    if not matching_lines:
        return "No matches found."

    return "\n".join(matching_lines)


def format_cics_trace(filter_pattern=None, case_sensitive=True, context_lines=0):
    """
    Format CICS auxiliary trace dataset

    Args:
        filter_pattern: Optional regex pattern to filter trace output
        case_sensitive: Whether pattern matching should be case-sensitive
        context_lines: Number of context lines to show around matches
    """

    # Define datasets
    sdfhload = "CTS630.CICS760.SDFHLOAD"
    sdfhlink = "CTS630.CICS760.SDFHLINK"
    dfhauxt = "HUGHEA.REGIONS.IYK2ZPZ1.DFHAUXT"

    # Create temporary file for SYSIN parameters
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt', encoding="cp1047") as sysin:
        sysin.write("ALL\n")
        sysin_path = sysin.name

    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.txt') as sysout:
        sysout_path = sysout.name

    try:
        # Build the MVS command
        # Note: DFHTU760 expects DD statements, so we use mvscmd to execute

        # Execute using mvscmd
        result = mvscmd.execute(
            pgm="DFHTU760",
            verbose=True,
            args="",
            dds=[
                ztypes.DDStatement("STEPLIB", [ztypes.DatasetDefinition(sdfhload), ztypes.DatasetDefinition(sdfhlink)]),
                ztypes.DDStatement("DFHAUXT", ztypes.DatasetDefinition(dfhauxt)),
                ztypes.DDStatement("DFHAXPRT", ztypes.FileDefinition(sysout_path)),
                ztypes.DDStatement("DFHAXPRM", ztypes.FileDefinition(sysin_path)),
            ]
        )

        # Print output
        print(result.stdout_response)

        # Check return code
        if result.rc == 0:
            print(f"\nTrace formatting completed successfully (RC={result.rc})")
            trace = Path(sysout_path).read_text(encoding="cp1047")

            # Apply filter if pattern provided
            if filter_pattern:
                print(f"\nFiltering trace with pattern: {filter_pattern}")
                print(f"Case sensitive: {case_sensitive}, Context lines: {context_lines}\n")
                filtered_trace = filter_trace(trace, filter_pattern, case_sensitive, context_lines)
                print(filtered_trace)
            else:
                print(trace)
        else:
            print(f"\nTrace formatting failed with RC={result.rc}")
            if result.stderr_response:
                print(f"Error: {result.stderr_response}")

        return result.rc

    finally:
        # Clean up temporary file
        if os.path.exists(sysin_path):
            os.remove(sysin_path)
        if os.path.exists(sysout_path):
            os.remove(sysout_path)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Format CICS Auxiliary Trace and optionally filter by pattern",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Format trace without filtering
  python trace.py

  # Filter for lines containing "ERROR"
  python trace.py --filter "ERROR"

  # Case-insensitive search for "transaction"
  python trace.py --filter "transaction" --ignore-case

  # Search with regex pattern and show 2 lines of context
  python trace.py --filter "TASK-[0-9]+" --context 2

  # Search for multiple patterns (OR logic)
  python trace.py --filter "ERROR|WARNING|ABEND"
        """
    )

    parser.add_argument(
        '--filter', '-f',
        dest='filter_pattern',
        help='Regular expression pattern to filter trace output'
    )

    parser.add_argument(
        '--ignore-case', '-i',
        action='store_false',
        dest='case_sensitive',
        help='Make pattern matching case-insensitive'
    )

    parser.add_argument(
        '--context', '-c',
        type=int,
        default=0,
        dest='context_lines',
        help='Number of lines to show before and after each match (default: 0)'
    )

    args = parser.parse_args()

    rc = format_cics_trace(
        filter_pattern=args.filter_pattern,
        case_sensitive=args.case_sensitive,
        context_lines=args.context_lines
    )
    exit(rc)
