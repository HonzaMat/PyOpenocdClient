.. SPDX-FileCopyrightText: 2026 Jan Matyas <info@janmatyas.net>
   SPDX-License-Identifier: MIT

.. _console_utility:

Console utility "openocd_cmd"
=============================

.. versionadded:: 0.2.0

The PyOpenocdClient package includes a console utility called ``openocd_cmd``.

This console program can be used to send Tcl commands to OpenOCD from command-line,
shell scripts or other non-Python programs.


Installing "openocd_cmd"
------------------------

The recommended approach is to install PyOpenocdClient using the `pipx`_ or `uv`_ tools:

.. code-block:: bash

    $ pipx install PyOpenocdClient

    # or

    $ uv tool install PyOpenocdClient

Either of these tools will install PyOpenocdClient into a standalone virtual
environment. They also make the ``openocd_cmd`` utility available on the command
line:

.. code-block:: bash

    $ openocd_cmd --help

Further documentation for ``openocd_cmd`` can be found in :ref:`console_utility`.

.. _pipx: https://pipx.pypa.io/
.. _uv: https://docs.astral.sh/uv/


Synopsis
--------

.. code-block:: text

   usage: openocd_cmd [-h] [--host HOST] [--port PORT] [--timeout TIMEOUT] command

   Command-line utility that sends a single Tcl command to OpenOCD
   through its Tcl-RPC interface.

   positional arguments:
     command            The Tcl command to send to OpenOCD

   options:
     -h, --help         show this help message and exit
     --host HOST        Hostname or address of the machine where OpenOCD is running (default: 127.0.0.1)
     --port PORT        OpenOCD's Tcl-RPC server port number (default: 6666)
     --timeout TIMEOUT  Timeout for the command execution in seconds (default: 5.0)


Examples of use
---------------

.. code-block:: bash

   $ openocd_cmd --host 127.0.0.1 --port 6666 version
   Open On-Chip Debugger 0.12.0+dev-02634-g390b9d731 (2026-08-29-14:15)

   $ openocd_cmd --host 127.0.0.1 --port 6666 "reset halt ; reg pc"
   pc (/32): 0x08001234


Exit code of openocd_cmd
------------------------

If the Tcl command is executed successfully, the ``openocd_cmd`` utility exits with code 0.

If an error occurs, the utility exits with a non-zero code, as shown in the
table below.

+-----------------------------------------+----------------------------------------+
| Situation                               | Exit code of ``openocd_cmd``           |
+=========================================+========================================+
| Tcl command was executed and succeeded. | 0                                      |
+-----------------------------------------+----------------------------------------+
| Tcl command was executed and failed.    | Exit code in range 1..90               |
+-----------------------------------------+----------------------------------------+
| Connection failure                      | 91                                     |
+-----------------------------------------+----------------------------------------+
| Invalid response from OpenOCD           | 92                                     |
+-----------------------------------------+----------------------------------------+
| Command timeout                         | 93                                     |
+-----------------------------------------+----------------------------------------+

.. versionchanged:: 0.3.0

   The return code for failed Tcl commands is retained (and propagated as the exit code)
   if it is in the range 1..90. Tcl return codes outside of that range are replaced
   by a different exit code that fits into the range.


Output of openocd_cmd
---------------------

All textual output of the Tcl command is written to stdout.

Any error messages coming from the ``openocd_cmd`` tool itself are written to stderr.
This keeps them separate from the command output.


Alternative invocation
----------------------

The ``openocd_cmd`` utility can be invoked also via ``python3 -m py_openocd_client.cli``
command, which serves as an alias.

The following two commands are therefore equivalent:

.. code-block:: bash

   $ openocd_cmd --host 127.0.0.1 --port 6666 "reset halt"

   $ python3 -m py_openocd_client.cli --host 127.0.0.1 --port 6666 "reset halt"

