.. SPDX-FileCopyrightText: 2026 Jan Matyas <info@janmatyas.net>
   SPDX-License-Identifier: MIT

Installation
============

PyOpenocdClient can be installed and used in two ways:

- as a Python package from other Python programs,
- as a standalone command-line tool.


Installing PyOpenocdClient as a Python package
----------------------------------------------

Install the PyOpenocdClient via Pip from the official PyPI package index:

.. code-block:: bash

    $ python3 -m pip install PyOpenocdClient

The package should preferably be installed to the virtual environment
of your project. If you manage your dependencies using `poetry`, `uv`
or a similar tool, use that tool instead of `pip` to add PyOpenocdClient to your project.

After the installation, you can start using PyOpenocdClient from your Python programs.
See :ref:`quickstart_for_python` for further information.


Installing PyOpenocdClient as a command-line tool
-------------------------------------------------

The PyOpenocdClient package contains a command-line utility called ``openocd_cmd``
which allows you to send Tcl commands to OpenOCD directly from command line
or from non-Python programs.

The recommended approach to is install PyOpenocdClient via `pipx`_ or `uv`_ tools:

.. code-block:: bash

    $ pipx install PyOpenocdClient

    # or

    $ uv tool install PyOpenocdClient

Either of these tools will ensure that PyOpenocdClient gets installed
into a standalone virtual environment and that the ``openocd_cmd`` utility becomes
accessible in the command line:

.. code-block:: bash

    $ openocd_cmd --help

Further documentation for ``openocd_cmd`` can be found in :ref:`console_utility`.

.. _pipx: https://pipx.pypa.io/
.. _uv: https://docs.astral.sh/uv/