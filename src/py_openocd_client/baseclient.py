# SPDX-FileCopyrightText: 2026 Jan Matyas <info@janmatyas.net>
# SPDX-License-Identifier: MIT

import select
import socket
import time
from contextlib import suppress

from .errors import OcdCommandTimeoutError, OcdConnectionError


class _PyOpenocdBaseClient:
    """
    Internal class that implements the Tcl command exchange with OpenOCD.

    .. warning::
        This class is not intended for direct use.
        Its API is not guaranteed to remain stable between releases.

        The stable API of :py:class:`py_openocd_client.PyOpenocdClient`
        shall be used instead.

    """

    # Character that delimits commands and responses
    COMMAND_DELIMITER = b"\x1a"

    # Maximum response size (in bytes) - safety limit
    MAX_RESPONSE_SIZE = 8 * 1024 * 1024

    # Timeout for sending commands
    SEND_TIMEOUT = 3.0

    # Default timeout for receiving responses. Can be overriden by the user.
    DEFAULT_RECV_TIMEOUT = 5.0

    # Maximum wait time for one poll of the network socket while waiting
    # for command response.
    RECV_POLL_TIMEOUT = 1.0

    # Maximum number of bytes to receive in one go (in one recv() operation)
    RECV_BLOCK_SIZE = 2048

    # Character set used for decoding of responses from OpenOCD
    CHARSET = "utf-8"

    def __init__(self, host: str, port: int) -> None:
        if not (1 <= port <= 65535):
            raise ValueError("Incorrect TCP port. Expecting number in range 1 - 65535.")

        self._host: str = host
        self._port: int = port
        self._socket: socket.socket | None = None
        self._default_recv_timeout: float = self.DEFAULT_RECV_TIMEOUT

    def connect(self, timeout: float = 5.0) -> None:
        if self.is_connected():
            raise OcdConnectionError("Already connected")

        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            s.settimeout(timeout)
            s.connect((self._host, self._port))
            s.settimeout(None)
        except TimeoutError as e:
            with suppress(OSError):
                s.close()
            raise OcdConnectionError(
                "Timed out when trying to connect to OpenOCD "
                f"at {self._host}, port {self._port} (exceeded {timeout:.1f} sec)"
            ) from e
        except OSError as e:
            with suppress(OSError):
                s.close()
            raise OcdConnectionError(
                f"Could not connect to OpenOCD at {self._host}, port {self._port}"
            ) from e

        # Connection established
        self._socket = s

        try:
            s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, True)
        except OSError as e:
            self._close_socket()
            raise OcdConnectionError("Could not set TCP_NODELAY for the socket") from e

    def disconnect(self) -> None:
        if not self.is_connected():
            # Already disconnected, nothing to do.
            # Don't consider this to be an error.
            return

        self._close_socket(disconnect_nicely=True)

    def reconnect(self) -> None:
        self.disconnect()
        self.connect()

    def is_connected(self) -> bool:
        return self._socket is not None

    def set_default_timeout(self, timeout: float) -> None:
        if timeout <= 0:
            raise ValueError("Timeout must be greater than zero")
        self._default_recv_timeout = timeout

    def _check_connection_before_command(self) -> None:
        assert self._socket is not None
        rd, _, _ = select.select([self._socket], [], [], 0)  # Don't block, just poll

        if len(rd) == 0:
            # The socket is not ready for recv() now, which is the expected state.
            # Success.
            return

        # The socket is ready for recv(). This is unexpected at this point
        # and always means an error. Try receive from the socket to find out
        # what happened:
        try:
            recvd_data = self._socket.recv(128)
        except OSError as e:
            # This is unlikely to happen: It would mean that the socket is ready
            # for recv() but then recv() failed.
            raise OcdConnectionError(
                "Connection to OpenOCD broken for an unknown reason"
            ) from e

        if len(recvd_data) == 0:
            # Empty received data means that the connection got closed by OpenOCD
            # in the meanwhile.
            raise OcdConnectionError("Connection closed by OpenOCD")
        else:
            # It looks like OpenOCD sent us some extra, unsolicited bytes (without us
            # sending any command to OpenOCD). This is a violation of the communication
            # protocol.
            raise OcdConnectionError(
                "Received unexpected bytes from OpenOCD before "
                "the command was even sent."
            )

    def _do_send_cmd(self, raw_cmd: str) -> None:
        assert self.is_connected()
        assert self._socket is not None

        # Perform basic connection check before sending a command.
        # Note that this is merely a safety/correctness check which itself
        # does not guarantee that the subsequent send() and recv() calls
        # will succeed.
        self._check_connection_before_command()

        data = raw_cmd.encode(self.CHARSET) + self.COMMAND_DELIMITER

        try:
            self._socket.settimeout(self.SEND_TIMEOUT)
        except OSError as e:
            raise OcdConnectionError(
                "Could not send a command to OpenOCD, failed to set socket timeout"
            ) from e

        try:
            self._socket.sendall(data)
        except OSError as e:
            raise OcdConnectionError(
                "Could not send a command to OpenOCD, socket error occurred"
            ) from e

    def _do_recv_response(self, raw_cmd: str, timeout: float | None = None) -> str:
        assert self.is_connected()
        assert self._socket is not None

        recv_data = b""
        effective_timeout = (
            timeout if timeout is not None else self._default_recv_timeout
        )

        # FIXME: The receive timeout is imprecise - it is always rounded up
        # to the nearest whole second (due to RECV_POLL_TIMEOUT).
        try:
            self._socket.settimeout(self.RECV_POLL_TIMEOUT)
        except OSError as e:
            raise OcdConnectionError(
                "Could not receive a response from OpenOCD, "
                "failed to set socket timeout"
            ) from e

        time_start = time.time()
        while time.time() < (time_start + effective_timeout):
            try:
                d = self._socket.recv(self.RECV_BLOCK_SIZE)
            except TimeoutError:
                continue
            except OSError as e:
                raise OcdConnectionError(
                    "Could not receive a response from OpenOCD, socket error occurred"
                ) from e

            if d == b"":
                raise OcdConnectionError("Connection closed by OpenOCD")

            recv_data += d
            if len(recv_data) > self.MAX_RESPONSE_SIZE:
                raise OcdConnectionError(
                    "Received too big response "
                    f"(exceeding {self.MAX_RESPONSE_SIZE} bytes)"
                )

            if self.COMMAND_DELIMITER in recv_data:
                # Safety check: the command delimiter must be the last received byte
                if recv_data.find(self.COMMAND_DELIMITER) != len(recv_data) - 1:
                    raise OcdConnectionError(
                        "Received extra unexpected byte(s) after the command "
                        "response delimiter!"
                    )

                # We have received all bytes of the response.
                # Drop the delimiter & decode the rest of the bytes into a string.
                recv_data = recv_data[:-1]
                return recv_data.decode(self.CHARSET)

        # Timed out
        msg = (
            "Did not receive the complete command response "
            f"within {effective_timeout} seconds."
        )
        raise OcdCommandTimeoutError(msg, raw_cmd, effective_timeout)

    def raw_cmd(self, raw_cmd: str, timeout: float | None = None) -> str:
        null_char = "\x00"
        cmd_delim_char = self.COMMAND_DELIMITER.decode()
        self._check_illegal_char(raw_cmd, null_char, "null")
        self._check_illegal_char(raw_cmd, cmd_delim_char, "command delimiter")

        if (timeout is not None) and (timeout <= 0):
            raise ValueError(
                "Timeout must be positive float number "
                "(or None to use the default timeout)"
            )

        if not self.is_connected():
            raise OcdConnectionError("Not connected")

        try:
            self._do_send_cmd(raw_cmd)
            return self._do_recv_response(raw_cmd, timeout=timeout)
        except OcdCommandTimeoutError:
            # Timeout -> reconnect. This is essential to avoid any
            # late-arriving data to be interpreted as a response to
            # the next command.
            self.reconnect()
            raise
        except OcdConnectionError:
            # Connection error -> disconnect.
            self._close_socket()
            raise

    def _close_socket(self, disconnect_nicely: bool = False) -> None:
        """
        Disconnect and close the socket.

        Ignore any errors in the process because there is not much we can do.
        """

        assert self._socket is not None

        if disconnect_nicely:
            # shutdown() causes "nice" TCP disconnection via TCP FIN flags
            # as opposed to TCP RST.
            with suppress(OSError):
                self._socket.shutdown(socket.SHUT_RDWR)

        with suppress(OSError):
            self._socket.close()

        self._socket = None

    @staticmethod
    def _check_illegal_char(cmd: str, c: str, char_name: str) -> None:
        assert len(c) == 1

        ord_num = ord(c)
        esc_seq = f'\\\\x{ord_num:02x}'

        if c in cmd:
            raise ValueError(
                f"Illegal {char_name} character (ASCII code {ord_num}) found "
                f"in the command. Please use the Tcl escape sequence \"{esc_seq}\" "
                "instead. "
            )
