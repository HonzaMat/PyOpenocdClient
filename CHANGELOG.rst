.. SPDX-FileCopyrightText: 2026 Jan Matyas <info@janmatyas.net>
   SPDX-License-Identifier: MIT

Changelog for PyOpenocdClient
=============================

Release 0.3.0 (Dec 23, 2026)
----------------------------

* openocd_cmd: When using a Tcl command error code as the exit code
  of the ``openocd_cmd`` utility, squeeze it into a safe, well-defined range of 1..90. (`#67`_)
* Fix: Ensure all bytes of a command are always sent. (`#68`_)
* Fix: Close the socket when ``connect()`` is unsuccessful. (`#68`_)
* Add a new ``timeout`` parameter to the ``connect()`` method. (`#68`_)
* Fix: When composing Tcl command (e.g. via ``catch`` or ``capture``), escape the nested command. (`#71`_)
* Fix: Escape user-provided string values before they are used as Tcl command parameters. (`#71`_)
* Fix: Disallow special characters ``\x00`` (null) and ``\x1a`` (command delimiter) in user-provided commands. (`#71`_)
* Fix: Correctly handle potential spaces in register names passed to ``get_reg()``. (`#71`_)
* Change the order of the fields in ``OcdCommandResult``. (`#72`_)
* Don't print ``raw_cmd`` in ``OcdCommandResult.repr()``. (`#72`_)

.. _#67: https://github.com/HonzaMat/PyOpenocdClient/pull/67
.. _#68: https://github.com/HonzaMat/PyOpenocdClient/pull/68
.. _#71: https://github.com/HonzaMat/PyOpenocdClient/pull/71
.. _#72: https://github.com/HonzaMat/PyOpenocdClient/pull/72

Release 0.2.0 (Sep 28, 2026)
----------------------------

* Drop support for Python 3.9 and older (`#46`_)
* Create new exception ``OcdEmptyResponseError``. (`#49`_)
* Improve ``shutdown()`` method to better check the OpenOCD's "shutdown" command result. (`#49`_)
* Deprecate property ``OcdInvalidResponseError.out``. (`#49`_)
* Add new argument ``exit_code`` to the ``shutdown()`` method. (`#51`_)
* Add ``openocd_cmd`` command-line utility that can be used from non-Python
  programs (shell scripts or similar). (`#53`_)
* Advertise typing information (py.typed) per PEP 561 (`#55`_)

.. _#46: https://github.com/HonzaMat/PyOpenocdClient/pull/46
.. _#49: https://github.com/HonzaMat/PyOpenocdClient/pull/49
.. _#51: https://github.com/HonzaMat/PyOpenocdClient/pull/51
.. _#53: https://github.com/HonzaMat/PyOpenocdClient/pull/53
.. _#55: https://github.com/HonzaMat/PyOpenocdClient/pull/55

Release 0.1.2 (Apr 04, 2026)
----------------------------

* Fix: Proper exception if OpenOCD closes the connection (`#37`_)
* Diligent handling of socket exceptions (`#38`_)
* Workaround for excessive whitespace trimming in 'return' in older OpenOCD versions (`#42`_)

.. _#37: https://github.com/HonzaMat/PyOpenocdClient/pull/37
.. _#38: https://github.com/HonzaMat/PyOpenocdClient/pull/38
.. _#42: https://github.com/HonzaMat/PyOpenocdClient/pull/42

Release 0.1.1 (Oct 06, 2025)
----------------------------

* Fix PyOpenocdClient.shutdown() call (`#32`_)
* Fix integration tests related to whitespace (`#33`_)

.. _#32: https://github.com/HonzaMat/PyOpenocdClient/pull/32
.. _#33: https://github.com/HonzaMat/PyOpenocdClient/pull/33

Release 0.1.0 (Sep 06, 2024)
----------------------------

* Initial release.
