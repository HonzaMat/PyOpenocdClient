# SPDX-FileCopyrightText: 2026 Jan Matyas <info@janmatyas.net>
# SPDX-License-Identifier: MIT


_TCL_ESCAPE_TABLE = str.maketrans(
    {
        "$": "\\$",
        "[": "\\[",
        "\t": "\\t",
        "\n": "\\n",
        "\r": "\\r",
        "\"": "\\\"",
        "\\": "\\\\",
    }
)

def tcl_escape_str(s: str) -> str:
    """
    Escape a provided string so that it can be safely used in Tcl code.

    The string is wrapped in double quotes. Characters that have special meaning
    in Tcl double-quoted words are escaped as necessary.

    Note: This just one possible strategy for escaping. Other approaches exist.
    """

    return '"' + s.translate(_TCL_ESCAPE_TABLE) + '"'
