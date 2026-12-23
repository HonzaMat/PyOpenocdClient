.. SPDX-FileCopyrightText: 2026 Jan Matyas <info@janmatyas.net>
   SPDX-License-Identifier: MIT

Installation
============

PyOpenocdClient can be installed and used in two ways:

- as a Python package from other Python programs,
- as a standalone command-line tool.


Installing PyOpenocdClient as a Python package
----------------------------------------------

Install PyOpenocdClient via pip from the official PyPI package index:

.. code-block:: bash

    $ python3 -m pip install PyOpenocdClient

The package should preferably be installed to the virtual environment
of your project. If you manage your dependencies using ``poetry``, ``uv``
or a similar tool, use that tool instead of ``pip`` to add PyOpenocdClient to your project.

After the installation, you can start using PyOpenocdClient from your Python programs.
See :ref:`quickstart_for_python` for further information.


Installing PyOpenocdClient as a command-line tool
-------------------------------------------------

For installation and use of the ``openocd_cmd`` tool that is shipped
with PyOpenocdClient, please see the section :ref:`console_utility`.
