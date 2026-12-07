"""A small WebSocket implementation (RFC 6455) on asyncio streams.

It covers what the streaming server and its test clients need: the opening handshake,
text and binary messages, fragmented messages, ping and pong, and the closing handshake.
It does not do TLS, extensions such as compression, or subprotocols.

It exists so that the project's streaming code runs with the standard library only. A
production service should use a maintained WebSocket library instead.
"""

import asyncio
import base64
import hashlib
import os
import struct

_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
OP_CONTINUATION, OP_TEXT, OP_BINARY, OP_CLOSE, OP_PING, OP_PONG = 0x0, 0x1, 0x2, 0x8, 0x9, 0xA
MAX_MESSAGE_BYTES = 1 << 20  # one megabyte; an audio chunk is 640 bytes
MAX_HANDSHAKE_BYTES = 8192

CLOSE_NORMAL = 1000
CLOSE_PROTOCOL_ERROR = 1002
CLOSE_UNSUPPORTED_DATA = 1003
CLOSE_ABNORMAL = 1006  # never sent: reported when the connection ends without a close frame
CLOSE_INVALID_DATA = 1007
CLOSE_POLICY_VIOLATION = 1008
CLOSE_TOO_BIG = 1009
CLOSE_TRY_AGAIN_LATER = 1013


class ProtocolError(Exception):
    """The other side broke the WebSocket protocol."""

    def __init__(self, message: str, code: int = CLOSE_PROTOCOL_ERROR) -> None:
        super().__init__(message)
        self.code = code


class ConnectionClosed(Exception):
    """The connection is closed. code is 1006 when it ended without a close frame."""

    def __init__(self, code: int, reason: str = "") -> None:
        super().__init__(f"connection closed ({code}{': ' + reason if reason else ''})")
        self.code = code
        self.reason = reason


def accept_key(key: str) -> str:
    """The Sec-WebSocket-Accept value that answers a Sec-WebSocket-Key."""
    return base64.b64encode(hashlib.sha1((key + _GUID).encode("ascii")).digest()).decode("ascii")


def apply_mask(data: bytes, mask: bytes) -> bytes:
    """XOR data with a 4-byte mask, repeated. Applying it twice gives the data back."""
    if not data:
        return data
    length = len(data)
    key = (mask * (length // 4 + 1))[:length]
    return (int.from_bytes(data, "big") ^ int.from_bytes(key, "big")).to_bytes(length, "big")


def encode_frame(opcode: int, payload: bytes = b"", mask: bytes | None = None, fin: bool = True) -> bytes:
    """Build one frame. A client passes a 4-byte mask; a server passes None."""
    head = bytes([(0x80 if fin else 0) | opcode])
    masked = 0x80 if mask is not None else 0
    length = len(payload)
    if length < 126:
        head += bytes([masked | length])
    elif length < 1 << 16:
        head += bytes([masked | 126]) + struct.pack("!H", length)
    else:
        head += bytes([masked | 127]) + struct.pack("!Q", length)
    if mask is None:
        return head + payload
    return head + mask + apply_mask(payload, mask)


async def read_frame(reader: asyncio.StreamReader, expect_masked: bool, max_bytes: int = MAX_MESSAGE_BYTES) -> tuple[bool, int, bytes]:
    """Read one frame and return (fin, opcode, payload), unmasked."""
    first, second = await reader.readexactly(2)
    if first & 0x70:
        raise ProtocolError("reserved bits are set; extensions are not supported")
    fin, opcode = bool(first & 0x80), first & 0x0F
    masked, length = bool(second & 0x80), second & 0x7F
    if opcode not in (OP_CONTINUATION, OP_TEXT, OP_BINARY, OP_CLOSE, OP_PING, OP_PONG):
        raise ProtocolError(f"unknown opcode {opcode}")
    if opcode >= OP_CLOSE and (not fin or length > 125):
        raise ProtocolError("control frames must be short and unfragmented")
    if masked != expect_masked:
        raise ProtocolError("client frames must be masked and server frames must not be")
    if length == 126:
        (length,) = struct.unpack("!H", await reader.readexactly(2))
    elif length == 127:
        (length,) = struct.unpack("!Q", await reader.readexactly(8))
    if length > max_bytes:
        raise ProtocolError("frame is too large", CLOSE_TOO_BIG)
    mask = await reader.readexactly(4) if masked else None
    payload = await reader.readexactly(length)
    return fin, opcode, apply_mask(payload, mask) if mask else payload


class WebSocket:
    """One open WebSocket connection. Only one task may call receive() at a time."""

    def __init__(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter, is_client: bool) -> None:
        self._reader = reader
        self._writer = writer
        self._is_client = is_client
        self._send_lock = asyncio.Lock()  # frames from different tasks must not interleave
        self._close_sent = False
        self._close_received = False

    async def _send_frame(self, opcode: int, payload: bytes = b"") -> None:
        async with self._send_lock:
            if self._close_sent:
                raise ConnectionClosed(CLOSE_NORMAL, "close already sent")
            if opcode == OP_CLOSE:
                self._close_sent = True
            self._writer.write(encode_frame(opcode, payload, os.urandom(4) if self._is_client else None))
            try:
                await self._writer.drain()  # waits while the other side is not reading
            except (ConnectionError, OSError) as error:
                raise ConnectionClosed(CLOSE_ABNORMAL, "connection lost") from error

    async def send_text(self, text: str) -> None:
        await self._send_frame(OP_TEXT, text.encode("utf-8"))

    async def send_bytes(self, data: bytes) -> None:
        await self._send_frame(OP_BINARY, data)

    async def ping(self, data: bytes = b"") -> None:
        await self._send_frame(OP_PING, data)

    async def receive(self) -> str | bytes:
        """Wait for the next message: str for text, bytes for binary.

        Raises ConnectionClosed when the other side closes or the connection is lost,
        and ProtocolError when it sends something invalid.
        """
        opcode_of_message, parts, size = None, [], 0
        while True:
            try:
                fin, opcode, payload = await read_frame(self._reader, expect_masked=not self._is_client)
            except (asyncio.IncompleteReadError, ConnectionError, OSError) as error:
                raise ConnectionClosed(CLOSE_ABNORMAL, "connection lost") from error
            if opcode == OP_PING:
                try:
                    await self._send_frame(OP_PONG, payload)
                except ConnectionClosed:
                    pass
                continue
            if opcode == OP_PONG:
                continue
            if opcode == OP_CLOSE:
                self._close_received = True
                code = struct.unpack("!H", payload[:2])[0] if len(payload) >= 2 else 1005
                reason = payload[2:].decode("utf-8", errors="replace")
                if not self._close_sent:
                    try:
                        await self._send_frame(OP_CLOSE, payload[:2])
                    except ConnectionClosed:
                        pass
                raise ConnectionClosed(code, reason)
            if opcode == OP_CONTINUATION:
                if opcode_of_message is None:
                    raise ProtocolError("continuation frame without a message to continue")
            elif opcode_of_message is not None:
                raise ProtocolError("new message started before the last one finished")
            else:
                opcode_of_message = opcode
            parts.append(payload)
            size += len(payload)
            if size > MAX_MESSAGE_BYTES:
                raise ProtocolError("message is too large", CLOSE_TOO_BIG)
            if fin:
                data = b"".join(parts)
                if opcode_of_message == OP_BINARY:
                    return data
                try:
                    return data.decode("utf-8")
                except UnicodeDecodeError as error:
                    raise ProtocolError("text message is not valid UTF-8", CLOSE_INVALID_DATA) from error

    async def close(self, code: int = CLOSE_NORMAL, reason: str = "", timeout: float = 1.0) -> None:
        """Send a close frame, wait briefly for the answer, and close the socket."""
        if not self._close_sent:
            try:
                await self._send_frame(OP_CLOSE, struct.pack("!H", code) + reason.encode("utf-8")[:123])
            except ConnectionClosed:
                pass
        if not self._close_received:
            try:
                await asyncio.wait_for(self._read_until_closed(), timeout)
            except (asyncio.TimeoutError, ProtocolError):
                pass
        await self._close_socket()

    async def _read_until_closed(self) -> None:
        try:
            while True:
                await self.receive()
        except ConnectionClosed:
            return

    async def _close_socket(self) -> None:
        self._writer.close()
        try:
            await self._writer.wait_closed()
        except (ConnectionError, OSError):
            pass

    def abort(self) -> None:
        """Drop the connection at once, without a close frame. Used to simulate a client that vanishes."""
        self._close_sent = True
        self._writer.transport.abort()


async def _read_headers(reader: asyncio.StreamReader) -> tuple[str, dict[str, str]]:
    try:
        raw = await reader.readuntil(b"\r\n\r\n")
    except (asyncio.IncompleteReadError, asyncio.LimitOverrunError, ConnectionError, OSError) as error:
        raise ProtocolError("handshake was not completed") from error
    if len(raw) > MAX_HANDSHAKE_BYTES:
        raise ProtocolError("handshake is too large")
    lines = raw.decode("latin-1").split("\r\n")
    headers = {}
    for line in lines[1:]:
        if ":" in line:
            name, value = line.split(":", 1)
            headers[name.strip().lower()] = value.strip()
    return lines[0], headers


async def accept(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> WebSocket:
    """Server side: answer the opening handshake of a new connection."""
    try:
        request_line, headers = await _read_headers(reader)
        key = headers.get("sec-websocket-key", "")
        if (
            not request_line.startswith("GET ")
            or headers.get("upgrade", "").lower() != "websocket"
            or "upgrade" not in headers.get("connection", "").lower()
            or headers.get("sec-websocket-version") != "13"
            or len(base64.b64decode(key, validate=True)) != 16
        ):
            raise ProtocolError("not a WebSocket version 13 handshake")
    except (ProtocolError, ValueError) as error:
        writer.write(b"HTTP/1.1 400 Bad Request\r\nConnection: close\r\nContent-Length: 0\r\n\r\n")
        try:
            await writer.drain()
        except (ConnectionError, OSError):
            pass
        writer.close()
        raise ProtocolError(str(error)) from error
    writer.write(
        ("HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n" f"Sec-WebSocket-Accept: {accept_key(key)}\r\n\r\n").encode("ascii")
    )
    await writer.drain()
    return WebSocket(reader, writer, is_client=False)


async def connect(host: str, port: int, path: str = "/") -> WebSocket:
    """Client side: open a connection and perform the opening handshake."""
    reader, writer = await asyncio.open_connection(host, port)
    key = base64.b64encode(os.urandom(16)).decode("ascii")
    writer.write(
        (
            f"GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        ).encode("ascii")
    )
    await writer.drain()
    try:
        status_line, headers = await _read_headers(reader)
        if " 101 " not in status_line + " " or headers.get("sec-websocket-accept") != accept_key(key):
            raise ProtocolError(f"server refused the handshake: {status_line}")
    except ProtocolError:
        writer.close()
        raise
    return WebSocket(reader, writer, is_client=True)
