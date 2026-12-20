# SPDX-FileCopyrightText: 2026 Jan Matyas <info@janmatyas.net>
# SPDX-License-Identifier: MIT

import argparse
import sys

from .client import PyOpenocdClient
from .errors import OcdCommandTimeoutError, OcdConnectionError, OcdInvalidResponseError

_DEFAULT_HOST = "127.0.0.1"
_DEFAULT_PORT = 6666
_DEFAULT_TIMEOUT = 5.0

_EXIT_CODE_CONNECTION_ERROR = 91
_EXIT_CODE_INVALID_RESPONSE = 92
_EXIT_CODE_COMMAND_TIMEOUT = 93

# Squeeze all error codes into the below range.
# The reason is to:
# - Avoid collision with the codes above that have a different meaning.
# - Prevent code 256 (or its multiples) from being re-interpreted as 0 by OSes
#   that only take the low 8 bits of the exit code.
_EXIT_CODE_COMMAND_ERROR_MIN = 1
_EXIT_CODE_COMMAND_ERROR_MAX = 90


def retcode_to_exit_code(retcode: int) -> int:
    if retcode == 0:
        return 0

    if retcode < _EXIT_CODE_COMMAND_ERROR_MIN:
        return _EXIT_CODE_COMMAND_ERROR_MIN

    if retcode > _EXIT_CODE_COMMAND_ERROR_MAX:
        return _EXIT_CODE_COMMAND_ERROR_MAX

    return retcode


def eprint(s: str) -> None:
    print("error: " + s, file=sys.stderr)


def parse_args() -> argparse.Namespace:
    desc = (
        "Command-line utility that sends a single Tcl command to OpenOCD\n"
        "through its Tcl-RPC interface."
    )
    epilog = (
        "If the Tcl command completes successfully, this tool exits with code 0.\n"
        "Connection errors or command execution errors cause it to exit with\n"
        "a non-zero code.\n\n"
        "All the output of the Tcl command is written to stdout.\n"
        "Any error messages coming from this tool are written to stderr."
    )
    parser = argparse.ArgumentParser(
        description=desc,
        epilog=epilog,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )

    # Use setattr() instead of assignment to not trigger mypy errors on older python
    # where "color" does not exist.
    setattr(parser, "color", False)  # noqa: B010

    parser.add_argument(
        "--host",
        default=_DEFAULT_HOST,
        help=(
            "Hostname or address of the machine where OpenOCD is running "
            f"(default: {_DEFAULT_HOST})"
        ),
    )
    parser.add_argument(
        "--port",
        type=int,
        default=_DEFAULT_PORT,
        help=f"OpenOCD's Tcl-RPC server port number (default: {_DEFAULT_PORT})",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=_DEFAULT_TIMEOUT,
        help=(
            "Timeout for the command execution in seconds "
            f"(default: {_DEFAULT_TIMEOUT:.1f})"
        ),
    )
    parser.add_argument(
        "command",
        help="The Tcl command to send to OpenOCD",
    )

    return parser.parse_args()


def main() -> int:
    args = parse_args()

    try:
        with PyOpenocdClient(args.host, args.port) as ocd:
            ocd.set_default_timeout(args.timeout)
            result = ocd.cmd(args.command, throw=False)
            print(result.out)

            if result.retcode != 0:
                eprint(
                    f"The Tcl command has failed (Tcl return code: {result.retcode})."
                )
            return retcode_to_exit_code(result.retcode)

    except OcdConnectionError as e:
        eprint(str(e))
        return _EXIT_CODE_CONNECTION_ERROR

    except OcdInvalidResponseError as e:
        eprint("OpenOCD responded unexpectedly: " + str(e))
        return _EXIT_CODE_INVALID_RESPONSE

    except OcdCommandTimeoutError as e:
        eprint(
            f"Timeout: The Tcl command did not complete within {e.timeout:.1f} seconds."
        )
        return _EXIT_CODE_COMMAND_TIMEOUT


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
