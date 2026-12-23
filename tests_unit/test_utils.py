# SPDX-FileCopyrightText: 2026 Jan Matyas <info@janmatyas.net>
# SPDX-License-Identifier: MIT

from py_openocd_client.utils import tcl_escape_str


def test_tcl_escape_str() -> None:
    assert tcl_escape_str("") == '""'
    assert tcl_escape_str("abc") == 'abc'
    assert tcl_escape_str("two words") == '"two words"'
    assert tcl_escape_str("cmd1;cmd2") == '"cmd1;cmd2"'
    assert tcl_escape_str("\\") == '"\\\\"'
    assert tcl_escape_str("abc\n \t [] $var") == '"abc\\n \\t \\[] \\$var"'
    assert tcl_escape_str('quoted "word"') == '"quoted \\"word\\""'
    assert tcl_escape_str('opening brace: {') == '"opening brace: \\{"'
