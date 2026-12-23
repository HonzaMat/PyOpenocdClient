# SPDX-FileCopyrightText: 2026 Jan Matyas <info@janmatyas.net>
# SPDX-License-Identifier: MIT

import time

import pytest

from py_openocd_client import (
    OcdCommandFailedError,
    OcdCommandTimeoutError,
    PyOpenocdClient,
)


def test_expr(openocd_process):
    with PyOpenocdClient() as ocd:
        result = ocd.cmd("expr {1 + 2 + 3}")
        assert result.retcode == 0
        assert result.out == "6"


def test_string_concat(openocd_process):
    with PyOpenocdClient() as ocd:
        result = ocd.cmd('string repeat "abc" 3')
        assert result.out == "abcabcabc"


def test_string_concat_whitespace(openocd_process):
    with PyOpenocdClient() as ocd:
        result = ocd.cmd('string repeat " abc " 3')
        assert result.out == " abc  abc  abc "


def test_string_concat_multiline(openocd_process):
    with PyOpenocdClient() as ocd:
        result = ocd.cmd('string repeat " abc\\n " 3')
        assert result.out == " abc\n  abc\n  abc\n "


def test_commands_with_special_chars(openocd_process):
    with PyOpenocdClient() as ocd:
        ocd.cmd('set S "\n\r\t{}{ \\"\'\\[]\\$var\\\\"')

        assert ocd.cmd("string length $S").out == "16"

        assert ocd.cmd('expr {[string index $S 0] eq "\\n"}').out == "1"
        assert ocd.cmd('expr {[string index $S 1] eq "\\r"}').out == "1"
        assert ocd.cmd('expr {[string index $S 2] eq "\\t"}').out == "1"
        assert ocd.cmd('expr {[string index $S 3] eq "\\{"}').out == "1"
        assert ocd.cmd('expr {[string index $S 4] eq "\\}"}').out == "1"
        assert ocd.cmd('expr {[string index $S 5] eq "\\{"}').out == "1"
        assert ocd.cmd('expr {[string index $S 6] eq " "}').out == "1"
        assert ocd.cmd('expr {[string index $S 7] eq "\\""}').out == "1"
        assert ocd.cmd('expr {[string index $S 8] eq "\'"}').out == "1"
        assert ocd.cmd('expr {[string index $S 9] eq "\\["}').out == "1"
        assert ocd.cmd('expr {[string index $S 10] eq "]"}').out == "1"
        assert ocd.cmd('expr {[string index $S 11] eq "\\$"}').out == "1"
        assert ocd.cmd('expr {[string index $S 12] eq "v"}').out == "1"
        assert ocd.cmd('expr {[string index $S 13] eq "a"}').out == "1"
        assert ocd.cmd('expr {[string index $S 14] eq "r"}').out == "1"
        assert ocd.cmd('expr {[string index $S 15] eq "\\\\"}').out == "1"


def test_echo(openocd_process):
    with PyOpenocdClient() as ocd:
        result = ocd.cmd("echo {some text}")
        assert result.retcode == 0
        assert result.out == ""  # because capture was not set


def test_echo_with_capture(openocd_process):
    with PyOpenocdClient() as ocd:
        result = ocd.cmd("echo {some text}", capture=True)
        assert result.retcode == 0

        # "echo" appends \n at the end
        assert result.out == "some text\n"


def test_echo_with_capture_whitespace(openocd_process):
    with PyOpenocdClient() as ocd:
        result = ocd.cmd('echo "  some text "', capture=True)
        assert result.retcode == 0

        # "echo" appends \n at the end
        assert result.out == "  some text \n"


def test_echo_with_capture_multiline(openocd_process):
    with PyOpenocdClient() as ocd:
        result = ocd.cmd('echo " \\nabc \\n d ef \\n  ghi  \\n "', capture=True)
        assert result.retcode == 0

        # "echo" appends \n at the end
        assert result.out == " \nabc \n d ef \n  ghi  \n \n"


def test_echo_with_capture_special_chars(openocd_process):
    with PyOpenocdClient() as ocd:
        result = ocd.cmd('echo "Special chars: {\\[\\$\\]]""', capture=True)
        assert result.retcode == 0

        # "echo" appends \n at the end
        assert result.out == 'Special chars: {[$]]"\n'


def test_failed_cmd(openocd_process):
    with PyOpenocdClient() as ocd:
        with pytest.raises(OcdCommandFailedError) as e:
            ocd.cmd("some_nonexistent_cmd some_arg")

        assert e.value.result.retcode != 0
        assert "invalid command" in e.value.result.out
        assert e.value.result.cmd == "some_nonexistent_cmd some_arg"


def test_failed_cmd_2(openocd_process):
    with PyOpenocdClient() as ocd:
        with pytest.raises(OcdCommandFailedError) as e:
            # Note:
            # Command `throw <err_code> <message>` is used here as it works reliably
            # across multiple jimtcl versions.
            #
            # The command `return -level 0 -code <err_code> <message>` is not used
            # because older versions of jimtcl seem to have problems with `-code`:
            # they would always return 2 and ignore the <err_code>.
            ocd.cmd("throw 77 {some error message}")

        assert e.value.result.retcode == 77
        assert e.value.result.out == "some error message"


def test_failed_cmd_negative_retcode(openocd_process):
    with PyOpenocdClient() as ocd:
        with pytest.raises(OcdCommandFailedError) as e:
            ocd.cmd("throw -200 {some error text}")

        assert e.value.result.retcode == -200
        assert e.value.result.out == "some error text"


def test_failed_cmd_dont_throw(openocd_process):
    with PyOpenocdClient() as ocd:
        result = ocd.cmd("some_bad_cmd", throw=False)

        assert result.retcode != 0
        assert "invalid command" in result.out


def test_assign_variable_and_read_by_echo(openocd_process):
    with PyOpenocdClient() as ocd:
        ocd.cmd("set MY_VARIALBLE 123456")
        result = ocd.cmd("echo $MY_VARIALBLE", capture=True)
        # "echo" appends \n at the end
        assert result.out == "123456\n"


def test_assign_variable_and_read_by_set(openocd_process):
    with PyOpenocdClient() as ocd:
        ocd.cmd("set MY_VARIALBLE 123456")
        # Tcl "set" without just one parameter displays the variable value.
        result = ocd.cmd("set MY_VARIALBLE")
        assert result.out == "123456"


def test_read_nonexistent_variable(openocd_process):
    with PyOpenocdClient() as ocd:
        with pytest.raises(OcdCommandFailedError) as e:
            ocd.cmd("set NONEXISTENT_VAR")
        assert e.value.result.retcode != 0
        assert "no such variable" in e.value.result.out


def test_version_manual(openocd_process):
    with PyOpenocdClient() as ocd:
        result = ocd.cmd("version")
        assert result.retcode == 0
        assert result.cmd == "version"
        assert "Open On-Chip Debugger" in result.out


def test_version(openocd_process):
    with PyOpenocdClient() as ocd:
        assert "Open On-Chip Debugger" in ocd.version()


def test_version_tuple(openocd_process):
    with PyOpenocdClient() as ocd:
        major, minor, patch = ocd.version_tuple()
        assert (major, minor, patch) >= (0, 10, 0)
        # Older OpenOCD versions than 0.10.0 are not tested.


def test_timeout_ok(openocd_process):
    with PyOpenocdClient() as ocd:
        ocd.cmd("sleep 1000", timeout=2.0)


def test_timeout_exceeded(openocd_process):
    with PyOpenocdClient() as ocd:
        with pytest.raises(OcdCommandTimeoutError) as e:
            ocd.cmd("sleep 2000", timeout=1.0)

        expected_raw_cmd = (
            'set CMD_RETCODE [ catch "sleep 2000" CMD_OUTPUT ] ; '
            'return "<$CMD_RETCODE,$CMD_OUTPUT>" ; '
        )
        assert e.value.raw_cmd == expected_raw_cmd
        assert e.value.timeout == 1.0

        # Timeout causes re-connection internally.
        # From the user perspective, we must remain connected.
        assert ocd.is_connected()

        # Commands must still work
        assert "Open On-Chip Debugger" in ocd.cmd("version").out


def test_exit(openocd_process):
    with PyOpenocdClient() as ocd:
        ocd.exit()
        assert not ocd.is_connected()


def _check_openocd_terminated(openocd_process, expected_exit_status):
    # Give OpenOCD some time to exit - avoid races.
    time.sleep(1.0)

    assert (
        openocd_process.poll() is not None
    ), "OpenOCD process did not terminate after shutdown command"

    assert (
        openocd_process.poll() == expected_exit_status
    ), "OpenOCD terminated with unexpected exit status"


@pytest.mark.parametrize("exit_code", [0, 1])
def test_shutdown(openocd_process, exit_code):
    # Exit code 0 or 1 is supported by all OpenOCD versions.
    with PyOpenocdClient() as ocd:
        ocd.shutdown(exit_code)
        assert not ocd.is_connected()
        _check_openocd_terminated(openocd_process, exit_code)


def test_shutdown_arbitrary_code(openocd_process, shutdown_supports_any_exit_status):
    # Arbitrary exit code is only supported by newer OpenOCD.
    with PyOpenocdClient() as ocd:

        if shutdown_supports_any_exit_status:
            ocd.shutdown(124)
            assert not ocd.is_connected()
            _check_openocd_terminated(openocd_process, 124)
        else:
            with pytest.raises(ValueError) as e:
                ocd.shutdown(124)
            assert "supports exit code 0 or 1 only" in str(e.value)

            # We must remain connected, commands must still work
            assert ocd.is_connected()
            ocd.cmd("version")
            assert ocd.is_connected()
