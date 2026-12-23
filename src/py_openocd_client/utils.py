# SPDX-FileCopyrightText: 2026 Jan Matyas <info@janmatyas.net>
# SPDX-License-Identifier: MIT


# Escaping table for characters that have a special meaning
# in Tcl double-quoted words.
_TCL_ESCAPE_MAP = {
    # '$' must be escaped (variable substitution).
    "$": "\\$",
    # '[' must be escaped (command subsitution).
    "[": "\\[",
    # '"' must be escaped (delimiter of double-quoted strings).
    '"': '\\"',
    # '\' itself must be escaped.
    "\\": "\\\\",
    # Braces '{' and '}' must be escaped because the double-quoted word
    # can itself be nested inside a brace-enclosed word.
    "{": "\\{",
    "}": "\\}",
    # The below whitespace charaters need not be escaped, but still escape them
    # for robustness and easier reading of the resulting strings.
    "\t": "\\t",
    "\n": "\\n",
    "\r": "\\r",
}

_TCL_ESCAPE_TABLE = str.maketrans(_TCL_ESCAPE_MAP)

# ';' would become a command delimiter, so must be quoted.
# ']' would prematurily close any enclosing command subsitution [...],
# so it must be quoted, too.
_TCL_SPECIAL_CHARS = list(_TCL_ESCAPE_MAP.keys()) + [";", "]"]


def _contains_whitespace(s: str) -> bool:
    return any(char.isspace() for char in s)


def _contains_tcl_special_char(s: str) -> bool:
    return any(char in _TCL_SPECIAL_CHARS for char in s)


def needs_tcl_escaping(s: str) -> bool:
    return _contains_whitespace(s) or _contains_tcl_special_char(s)


def _tcl_double_quoted(s: str) -> str:
    return '"' + s.translate(_TCL_ESCAPE_TABLE) + '"'


def tcl_escape_str(s: str) -> str:
    """
    Escape the provided string for safe use in Tcl code - if needed.

    Strings that need escaping are wrapped in double quotes (Tcl double-quoted word)
    and characters with special meaning are escaped by backslashes.

    Strings that don't need escaping are left as is.

    Note: This just one possible strategy for escaping. Other approaches exist.
    """

    # Special case: empty string
    if s == "":
        return '""'

    return _tcl_double_quoted(s) if needs_tcl_escaping(s) else s
