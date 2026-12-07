"""Tests for the small WebSocket implementation in scripts/ws_protocol.py.

Known byte sequences come from the examples in RFC 6455. Connection tests use a real
socket on this machine only.
"""

import asyncio
import importlib.util
import struct
import sys
import unittest
from pathlib import Path


def _load(name: str):
    if name in sys.modules:
        return sys.modules[name]
    path = Path(__file__).resolve().parents[1] / "scripts" / f"{name}.py"
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


ws = _load("ws_protocol")


def reader_with(data: bytes) -> asyncio.StreamReader:
    reader = asyncio.StreamReader()
    reader.feed_data(data)
    reader.feed_eof()
    return reader


class FrameTests(unittest.IsolatedAsyncioTestCase):
    def test_accept_key_matches_the_rfc_example(self):
        self.assertEqual(ws.accept_key("dGhlIHNhbXBsZSBub25jZQ=="), "s3pPLMBiTxaQ9kYGzzhZRbK+xOo=")

    def test_unmasked_text_frame_matches_the_rfc_example(self):
        self.assertEqual(ws.encode_frame(ws.OP_TEXT, b"Hello"), bytes.fromhex("810548656c6c6f"))

    def test_masked_text_frame_matches_the_rfc_example(self):
        frame = ws.encode_frame(ws.OP_TEXT, b"Hello", mask=bytes.fromhex("37fa213d"))
        self.assertEqual(frame, bytes.fromhex("818537fa213d7f9f4d5158"))

    def test_masking_twice_gives_the_data_back(self):
        data, mask = bytes(range(256)) * 3 + b"xyz", b"\x01\x02\x03\x04"
        self.assertNotEqual(ws.apply_mask(data, mask), data)
        self.assertEqual(ws.apply_mask(ws.apply_mask(data, mask), mask), data)
        self.assertEqual(ws.apply_mask(b"", mask), b"")

    def test_length_is_encoded_in_the_shortest_form(self):
        for size, header in [(0, 2), (125, 2), (126, 4), (65535, 4), (65536, 10)]:
            self.assertEqual(len(ws.encode_frame(ws.OP_BINARY, bytes(size))), header + size, size)
        self.assertEqual(ws.encode_frame(ws.OP_BINARY, bytes(126))[1:4], b"\x7e" + struct.pack("!H", 126))
        self.assertEqual(ws.encode_frame(ws.OP_BINARY, bytes(65536))[1:10], b"\x7f" + struct.pack("!Q", 65536))

    async def test_frames_of_every_length_form_survive_a_round_trip(self):
        for size in (0, 1, 125, 126, 640, 65535, 65536):
            payload = bytes(n % 251 for n in range(size))
            for mask in (None, b"\xde\xad\xbe\xef"):
                frame = ws.encode_frame(ws.OP_BINARY, payload, mask)
                self.assertEqual(await ws.read_frame(reader_with(frame), expect_masked=mask is not None), (True, ws.OP_BINARY, payload))

    async def test_fin_bit_is_reported(self):
        frame = ws.encode_frame(ws.OP_TEXT, b"par", fin=False)
        self.assertEqual(await ws.read_frame(reader_with(frame), expect_masked=False), (False, ws.OP_TEXT, b"par"))

    async def test_invalid_frames_are_rejected(self):
        cases = {
            "reserved bit": bytes([0x80 | 0x40 | ws.OP_TEXT, 0]),
            "unknown opcode": bytes([0x80 | 0x3, 0]),
            "fragmented control frame": ws.encode_frame(ws.OP_PING, b"", fin=False),
            "long control frame": ws.encode_frame(ws.OP_PING, bytes(126)),
            "server frame that is masked": ws.encode_frame(ws.OP_TEXT, b"x", mask=b"abcd"),
        }
        for name, frame in cases.items():
            with self.assertRaises(ws.ProtocolError, msg=name):
                await ws.read_frame(reader_with(frame), expect_masked=False)
        with self.assertRaises(ws.ProtocolError, msg="client frame that is not masked"):
            await ws.read_frame(reader_with(ws.encode_frame(ws.OP_TEXT, b"x")), expect_masked=True)

    async def test_a_frame_over_the_size_limit_is_rejected_before_it_is_read(self):
        frame = ws.encode_frame(ws.OP_BINARY, bytes(2000))
        with self.assertRaises(ws.ProtocolError) as caught:
            await ws.read_frame(reader_with(frame[:10]), expect_masked=False, max_bytes=1000)
        self.assertEqual(caught.exception.code, ws.CLOSE_TOO_BIG)


class ConnectionTests(unittest.IsolatedAsyncioTestCase):
    """A client and a server talking over a local socket."""

    async def asyncSetUp(self):
        self.accepted: asyncio.Queue = asyncio.Queue()
        self.handlers: set[asyncio.Task] = set()

        async def on_connection(reader, writer):
            self.handlers.add(asyncio.current_task())
            try:
                self.accepted.put_nowait(await ws.accept(reader, writer))
            except ws.ProtocolError as error:
                self.accepted.put_nowait(error)

        self.server = await asyncio.start_server(on_connection, "127.0.0.1", 0)
        self.port = self.server.sockets[0].getsockname()[1]
        self.sockets: list = []

    async def asyncTearDown(self):
        for socket in self.sockets:
            socket.abort()
        self.server.close()
        await self.server.wait_closed()

    async def pair(self):
        client = await ws.connect("127.0.0.1", self.port)
        server = await asyncio.wait_for(self.accepted.get(), 2)
        self.sockets += [client, server]
        return client, server

    async def test_text_and_binary_messages_go_both_ways(self):
        client, server = await self.pair()
        await client.send_text("नमस्ते hello")
        await client.send_bytes(bytes(range(256)) * 3)
        self.assertEqual(await server.receive(), "नमस्ते hello")
        self.assertEqual(await server.receive(), bytes(range(256)) * 3)
        await server.send_text("ok")
        await server.send_bytes(b"\x00\x01")
        self.assertEqual(await client.receive(), "ok")
        self.assertEqual(await client.receive(), b"\x00\x01")

    async def test_a_large_message_arrives_whole(self):
        client, server = await self.pair()
        payload = bytes(n % 256 for n in range(70_000))
        await client.send_bytes(payload)
        self.assertEqual(await server.receive(), payload)

    async def test_a_fragmented_message_is_put_back_together(self):
        client, server = await self.pair()
        mask = b"\x11\x22\x33\x44"
        client._writer.write(
            ws.encode_frame(ws.OP_TEXT, b"one ", mask, fin=False)
            + ws.encode_frame(ws.OP_PING, b"between", mask)  # control frames may come between fragments
            + ws.encode_frame(ws.OP_CONTINUATION, b"two ", mask, fin=False)
            + ws.encode_frame(ws.OP_CONTINUATION, b"three", mask)
        )
        self.assertEqual(await server.receive(), "one two three")

    async def test_a_ping_is_answered_with_a_pong_carrying_the_same_data(self):
        client, server = await self.pair()
        await client.ping(b"are you there")
        await client.send_text("after")
        self.assertEqual(await server.receive(), "after")  # the ping is handled on the way
        self.assertEqual(await ws.read_frame(client._reader, expect_masked=False), (True, ws.OP_PONG, b"are you there"))

    async def test_close_carries_its_code_and_reason_and_is_answered(self):
        client, server = await self.pair()
        closing = asyncio.create_task(server.close(ws.CLOSE_TRY_AGAIN_LATER, "busy"))
        with self.assertRaises(ws.ConnectionClosed) as caught:
            await client.receive()
        self.assertEqual((caught.exception.code, caught.exception.reason), (ws.CLOSE_TRY_AGAIN_LATER, "busy"))
        await asyncio.wait_for(closing, 2)  # returns because the client answered the close
        self.assertTrue(server._close_received)
        with self.assertRaises(ws.ConnectionClosed):
            await client.send_text("too late")

    async def test_a_dropped_connection_is_reported_as_1006(self):
        client, server = await self.pair()
        client.abort()
        with self.assertRaises(ws.ConnectionClosed) as caught:
            await server.receive()
        self.assertEqual(caught.exception.code, ws.CLOSE_ABNORMAL)

    async def test_invalid_utf8_text_is_a_protocol_error(self):
        client, server = await self.pair()
        client._writer.write(ws.encode_frame(ws.OP_TEXT, b"\xff\xfe", b"abcd"))
        with self.assertRaises(ws.ProtocolError) as caught:
            await server.receive()
        self.assertEqual(caught.exception.code, ws.CLOSE_INVALID_DATA)

    async def test_a_continuation_without_a_start_is_a_protocol_error(self):
        client, server = await self.pair()
        client._writer.write(ws.encode_frame(ws.OP_CONTINUATION, b"x", b"abcd"))
        with self.assertRaises(ws.ProtocolError):
            await server.receive()

    async def test_a_plain_http_request_gets_400(self):
        reader, writer = await asyncio.open_connection("127.0.0.1", self.port)
        writer.write(b"GET / HTTP/1.1\r\nHost: localhost\r\n\r\n")
        response = await asyncio.wait_for(reader.read(), 2)
        writer.close()
        self.assertTrue(response.startswith(b"HTTP/1.1 400 "))
        self.assertIsInstance(await self.accepted.get(), ws.ProtocolError)

    async def test_the_client_refuses_a_server_with_the_wrong_accept_key(self):
        async def impostor(reader, writer):
            await reader.readuntil(b"\r\n\r\n")
            writer.write(b"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: wrong\r\n\r\n")
            await writer.drain()
            writer.close()

        server = await asyncio.start_server(impostor, "127.0.0.1", 0)
        try:
            with self.assertRaises(ws.ProtocolError):
                await ws.connect("127.0.0.1", server.sockets[0].getsockname()[1])
        finally:
            server.close()
            await server.wait_closed()


if __name__ == "__main__":
    unittest.main()
