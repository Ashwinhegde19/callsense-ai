"""Tests for the streaming WebSocket server and its simulated clients.

Everything runs on this machine: a server on a free local port, generated tones as
audio, and a fixed wait in place of a speech model. Most tests send audio as fast as
possible so that they finish quickly; the few that need real time use loose bounds.
"""

import asyncio
import hashlib
import importlib.util
import json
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
server_module = _load("stream_server")
clients = _load("stream_clients")

HOST = "127.0.0.1"
CHUNK = 640  # bytes in 20 ms
BLOCK_SAMPLES = 1600  # samples in 100 ms


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class ServerTestCase(unittest.IsolatedAsyncioTestCase):
    async def start(self, **settings) -> "server_module.StreamServer":
        settings.setdefault("delay_ms", 0)
        server = server_module.StreamServer(server_module.ServerConfig(port=0, **settings))
        await server.start()
        self.addAsyncCleanup(server.stop)
        return server

    async def run_client(self, server, audio: bytes, name: str = "client", **options) -> dict:
        options.setdefault("real_time", False)
        return await asyncio.wait_for(clients.run_client(HOST, server.port, name, audio, **options), 20)

    async def open(self, server, **changes):
        """Connect and send a start message. Returns the socket; the reply is not read."""
        socket = await ws.connect(HOST, server.port)
        self.addCleanup(socket.abort)
        await socket.send_text(json.dumps({**clients.START, **changes}))
        return socket

    async def messages_until_closed(self, socket) -> tuple[list[dict], int]:
        messages = []
        try:
            while True:
                messages.append(json.loads(await asyncio.wait_for(socket.receive(), 5)))
        except ws.ConnectionClosed as closed:
            return messages, closed.code

    async def wait_for_sessions(self, server, count: int) -> None:
        """The server removes a session a moment after the client sees the close."""
        for _ in range(200):
            if len(server.sessions) == count:
                return
            await asyncio.sleep(0.01)
        self.fail(f"expected {count} open sessions, found {len(server.sessions)}")

    async def wait_for_no_sessions(self, server) -> None:
        await self.wait_for_sessions(server, 0)


class SignalTests(unittest.TestCase):
    def test_tone_is_16_bit_pcm_of_the_requested_length(self):
        audio = clients.tone(440, 1601)
        self.assertEqual(len(audio), 3202)
        samples = [int.from_bytes(audio[n : n + 2], "little", signed=True) for n in range(0, len(audio), 2)]
        self.assertEqual(samples[0], 0)
        self.assertTrue(16000 < max(samples) <= 16384 and -16384 <= min(samples) < -16000)

    def test_the_two_test_signals_differ_and_end_off_the_boundaries(self):
        a, b = clients.SIGNAL_A, clients.SIGNAL_B
        self.assertNotEqual(clients.tone(a["frequency_hz"], 3200), clients.tone(b["frequency_hz"], 3200))
        for signal in (a, b):
            self.assertNotEqual(signal["samples"] % 320, 0)  # a short last chunk
            self.assertNotEqual(signal["samples"] % BLOCK_SAMPLES, 0)  # a short last block
        self.assertNotEqual(a["samples"], b["samples"])


class EndOfStreamTests(ServerTestCase):
    async def test_every_sample_is_processed_and_the_last_block_is_partial(self):
        server = await self.start()
        audio = clients.tone(440, 5 * BLOCK_SAMPLES + 2 * 320 + 77)  # 5 blocks, 2 chunks, and 77 samples
        result = await self.run_client(server, audio, keep_blocks=True)
        done = result["done"]
        self.assertEqual((result["status"], result["close_code"]), ("completed", ws.CLOSE_NORMAL))
        self.assertEqual(done["accepted_samples"], len(audio) // 2)
        self.assertEqual(done["processed_samples"], len(audio) // 2)
        self.assertEqual(done["discarded_samples"], 0)
        self.assertEqual((done["blocks"], done["last_block_samples"]), (6, 2 * 320 + 77))
        self.assertEqual(done["sha256"], digest(audio))
        self.assertTrue(result["audio_intact"])
        blocks = result["block_messages"]
        self.assertEqual([b["block"] for b in blocks], list(range(6)))
        self.assertEqual([b["samples"] for b in blocks], [BLOCK_SAMPLES] * 5 + [717])
        self.assertEqual([b["final"] for b in blocks], [False] * 5 + [True])
        for index, block in enumerate(blocks):
            self.assertEqual(block["sha256"], digest(audio[index * 3200 : (index + 1) * 3200]))

    async def test_audio_that_ends_on_a_block_boundary_has_no_extra_block(self):
        server = await self.start()
        audio = clients.tone(440, 3 * BLOCK_SAMPLES)
        done = (await self.run_client(server, audio))["done"]
        self.assertEqual((done["blocks"], done["last_block_samples"], done["processed_samples"]), (3, BLOCK_SAMPLES, 4800))

    async def test_audio_shorter_than_one_chunk_is_still_processed(self):
        server = await self.start()
        audio = clients.tone(440, 5)
        result = await self.run_client(server, audio)
        self.assertEqual((result["done"]["blocks"], result["done"]["processed_samples"]), (1, 5))
        self.assertTrue(result["audio_intact"])

    async def test_a_stream_with_no_audio_ends_cleanly(self):
        server = await self.start()
        result = await self.run_client(server, b"")
        self.assertEqual((result["status"], result["close_code"]), ("completed", ws.CLOSE_NORMAL))
        self.assertEqual((result["done"]["blocks"], result["done"]["processed_samples"]), (0, 0))

    async def test_the_session_is_removed_and_summarised_after_it_ends(self):
        server = await self.start()
        result = await self.run_client(server, clients.tone(440, 4000))
        await self.wait_for_no_sessions(server)
        self.assertEqual(len(server.finished), 1)
        summary = server.finished[0]
        self.assertEqual((summary["session_id"], summary["status"]), (result["session_id"], "completed"))
        self.assertEqual(summary["processed_samples"], 4000)

    async def test_the_ready_message_describes_the_session(self):
        server = await self.start(queue_chunks=7, max_lag_ms=1234.0)
        socket = await self.open(server, simulated_delay_ms=25)
        ready = json.loads(await socket.receive())
        self.assertEqual(ready["type"], "ready")
        self.assertEqual((ready["chunk_ms"], ready["chunk_bytes"], ready["block_ms"]), (20, 640, 100))
        self.assertEqual((ready["queue_limit_chunks"], ready["max_lag_ms"], ready["simulated_delay_ms"]), (7, 1234.0, 25.0))


class SessionIsolationTests(ServerTestCase):
    async def test_two_clients_at_once_each_get_only_their_own_audio(self):
        server = await self.start(delay_ms=2)
        audio_a = clients.tone(440, 20 * BLOCK_SAMPLES + 333)
        audio_b = clients.tone(880, 17 * BLOCK_SAMPLES + 901)
        a, b = await asyncio.gather(self.run_client(server, audio_a, "a"), self.run_client(server, audio_b, "b"))
        self.assertNotEqual(a["session_id"], b["session_id"])
        self.assertEqual(a["done"]["sha256"], digest(audio_a))
        self.assertEqual(b["done"]["sha256"], digest(audio_b))
        self.assertTrue(a["audio_intact"] and b["audio_intact"])
        self.assertEqual((a["done"]["blocks"], b["done"]["blocks"]), (21, 18))

    async def test_many_clients_at_once_are_kept_apart(self):
        server = await self.start(delay_ms=1)
        sounds = [clients.tone(300 + 110 * n, 6 * BLOCK_SAMPLES + 13 * n + 1) for n in range(6)]
        results = await asyncio.gather(*(self.run_client(server, sound, f"c{n}") for n, sound in enumerate(sounds)))
        self.assertEqual(len({r["session_id"] for r in results}), 6)
        for sound, result in zip(sounds, results):
            self.assertEqual(result["done"]["sha256"], digest(sound))
        await self.wait_for_no_sessions(server)

    async def test_a_slow_session_does_not_hold_up_a_fast_one(self):
        server = await self.start()
        slow = asyncio.create_task(self.run_client(server, clients.tone(440, 10 * BLOCK_SAMPLES), "slow", delay_ms=60))
        await asyncio.sleep(0.05)
        fast = await self.run_client(server, clients.tone(880, 10 * BLOCK_SAMPLES), "fast", delay_ms=0)
        self.assertEqual(fast["status"], "completed")
        self.assertFalse(slow.done())  # ten blocks at 60 ms need about 600 ms
        await self.wait_for_sessions(server, 1)
        self.assertFalse(slow.done())
        self.assertLess(fast["duration_ms"], 300)
        slow_result = await slow
        self.assertTrue(slow_result["audio_intact"])
        self.assertGreater(slow_result["duration_ms"], 500)

    async def test_each_session_uses_its_own_simulated_delay(self):
        server = await self.start(delay_ms=5)
        default, chosen = await asyncio.gather(
            self.run_client(server, clients.tone(440, 3 * BLOCK_SAMPLES), "default"),
            self.run_client(server, clients.tone(880, 3 * BLOCK_SAMPLES), "chosen", delay_ms=40),
        )
        self.assertEqual((default["done"]["simulated_delay_ms"], chosen["done"]["simulated_delay_ms"]), (5, 40))
        self.assertGreaterEqual(chosen["done"]["processing_ms_mean"], 39)
        self.assertLess(default["done"]["processing_ms_mean"], 30)


class BackpressureTests(ServerTestCase):
    async def test_the_queue_never_exceeds_its_limit_and_nothing_is_lost(self):
        # The client sends two seconds of audio at once and ignores backpressure messages.
        server = await self.start(delay_ms=25, queue_chunks=5, max_lag_ms=None)
        audio = clients.tone(440, 20 * BLOCK_SAMPLES + 123)
        result = await self.run_client(server, audio, cooperative=False, keep_blocks=True)
        done = result["done"]
        self.assertEqual(result["status"], "completed")
        self.assertEqual(done["queue_limit_chunks"], 5)
        self.assertEqual(done["queue_max_chunks"], 5)
        self.assertLessEqual(max(b["queue_chunks"] for b in result["block_messages"]), 5)
        self.assertGreaterEqual(done["backpressure_events"], 1)
        self.assertGreater(done["backpressure_ms"], 0)
        self.assertEqual(done["processed_samples"], len(audio) // 2)
        self.assertTrue(result["audio_intact"])

    async def test_a_client_that_obeys_backpressure_pauses_and_loses_nothing(self):
        server = await self.start(delay_ms=25, queue_chunks=5, max_lag_ms=None)
        audio = clients.tone(440, 20 * BLOCK_SAMPLES + 123)
        result = await self.run_client(server, audio, cooperative=True)
        self.assertGreaterEqual(result["backpressure_signals"], 1)
        self.assertEqual(result["backpressure_signals"], result["done"]["backpressure_events"])
        self.assertLessEqual(result["done"]["queue_max_chunks"], 5)
        self.assertEqual(result["samples_sent"], len(audio) // 2)
        self.assertTrue(result["audio_intact"])

    async def test_backpressure_is_announced_on_and_off(self):
        server = await self.start(delay_ms=10, queue_chunks=4, max_lag_ms=None)
        socket = await self.open(server)
        audio = clients.tone(440, 6 * BLOCK_SAMPLES)
        for start in range(0, len(audio), CHUNK):
            await socket.send_bytes(audio[start : start + CHUNK])
        await socket.send_text('{"type": "end"}')
        messages, code = await self.messages_until_closed(socket)
        states = [m["state"] for m in messages if m["type"] == "backpressure"]
        self.assertGreaterEqual(len(states), 2)
        self.assertEqual(states[0], "on")
        self.assertEqual(states, ["on", "off"] * (len(states) // 2) + ["on"] * (len(states) % 2))  # they alternate
        self.assertEqual(code, ws.CLOSE_NORMAL)
        self.assertEqual(messages[-1]["sha256"], digest(audio))

    async def test_a_fast_consumer_never_signals_backpressure(self):
        server = await self.start(queue_chunks=50)
        result = await self.run_client(server, clients.tone(440, 3200), real_time=True)
        self.assertEqual((result["backpressure_signals"], result["done"]["backpressure_events"]), (0, 0))


class OverloadTests(ServerTestCase):
    async def overloaded_run(self, cooperative: bool):
        # 150 ms of work per 100 ms block puts the session 50 ms further behind each block.
        server = await self.start(delay_ms=150, queue_chunks=10, max_lag_ms=120.0)
        audio = clients.tone(440, 60 * BLOCK_SAMPLES + 50)
        result = await self.run_client(server, audio, cooperative=cooperative)
        await self.wait_for_no_sessions(server)
        return server, audio, result

    async def test_a_session_too_far_behind_is_told_and_closed_with_1013(self):
        server, audio, result = await self.overloaded_run(cooperative=True)
        self.assertEqual((result["status"], result["close_code"]), ("overloaded", ws.CLOSE_TRY_AGAIN_LATER))
        notice = result["overload_notice"]
        self.assertIsNotNone(notice)
        self.assertGreater(notice["lag_ms"], notice["max_lag_ms"])
        self.assertEqual(notice["max_lag_ms"], 120.0)
        self.assertEqual(server.finished[0]["status"], "overloaded")

    async def test_accepted_audio_is_all_processed_and_the_rest_is_accounted_for(self):
        for cooperative in (True, False):
            with self.subTest(cooperative=cooperative):
                server, audio, result = await self.overloaded_run(cooperative)
                done = result["done"]
                accepted = done["accepted_samples"]
                self.assertGreater(accepted, 0)
                self.assertLess(accepted, len(audio) // 2)  # part of the stream was refused
                self.assertEqual(done["processed_samples"], accepted)  # nothing accepted was dropped
                self.assertEqual(done["discarded_samples"], 0)
                self.assertEqual(done["sha256"], digest(audio[: accepted * 2]))  # and it is the start of the stream, in order
                self.assertTrue(result["audio_intact"])
                self.assertEqual(result["samples_not_accepted"], len(audio) // 2 - accepted)

    async def test_no_lag_limit_means_no_rejection(self):
        server = await self.start(delay_ms=30, queue_chunks=10, max_lag_ms=None)
        audio = clients.tone(440, 12 * BLOCK_SAMPLES)
        result = await self.run_client(server, audio, real_time=True, delay_ms=130)
        self.assertEqual(result["status"], "completed")
        self.assertIsNone(result["overload_notice"])
        self.assertGreater(result["done"]["lag_max_ms"], 200)  # it did fall behind
        self.assertTrue(result["audio_intact"])

    async def test_a_full_server_refuses_new_sessions_and_recovers(self):
        server = await self.start(max_sessions=1)
        first = await self.open(server)
        self.assertEqual(json.loads(await first.receive())["type"], "ready")
        second = await ws.connect(HOST, server.port)
        self.addCleanup(second.abort)
        messages, code = await self.messages_until_closed(second)
        self.assertEqual((messages[0]["type"], messages[0]["reason"]), ("error", "server_full"))
        self.assertEqual(code, ws.CLOSE_TRY_AGAIN_LATER)
        self.assertEqual((server.refused, len(server.sessions)), (1, 1))
        await first.send_text('{"type": "end"}')
        await self.messages_until_closed(first)
        await self.wait_for_no_sessions(server)
        result = await self.run_client(server, clients.tone(440, 1600))
        self.assertEqual(result["status"], "completed")


class LatencyAndQueueTests(ServerTestCase):
    """These run in real time, so the bounds are loose."""

    async def test_a_consumer_that_keeps_up_has_low_steady_latency(self):
        server = await self.start(delay_ms=20)
        result = await self.run_client(server, clients.tone(440, 10 * BLOCK_SAMPLES), real_time=True, keep_blocks=True)
        self.assertGreaterEqual(result["latency_ms_mean"], 19)
        self.assertLess(result["latency_ms_mean"], 80)
        self.assertLess(result["done"]["rtf_full_blocks_mean"], 0.6)
        self.assertLess(result["done"]["lag_max_ms"], 150)
        self.assertLessEqual(result["done"]["queue_max_chunks"], 5)
        self.assertGreaterEqual(result["duration_ms"], 900)  # the client really paced itself

    async def test_a_consumer_that_is_too_slow_builds_a_queue_and_growing_latency(self):
        server = await self.start(delay_ms=150, max_lag_ms=None)
        result = await self.run_client(server, clients.tone(440, 12 * BLOCK_SAMPLES), real_time=True, keep_blocks=True)
        blocks = result["block_messages"]
        self.assertGreater(result["done"]["rtf_full_blocks_mean"], 1.4)
        self.assertGreater(blocks[7]["queue_chunks"], blocks[1]["queue_chunks"])  # the queue grows while audio arrives
        self.assertGreater(blocks[7]["lag_ms"], blocks[1]["lag_ms"] + 150)
        self.assertGreater(result["latency_ms_last"], result["latency_ms_first"] + 300)
        self.assertGreater(result["done"]["queue_max_chunks"], 10)
        self.assertTrue(result["audio_intact"])

    async def test_block_messages_carry_the_measurements(self):
        server = await self.start(delay_ms=10)
        result = await self.run_client(server, clients.tone(440, 2 * BLOCK_SAMPLES), keep_blocks=True)
        block = result["block_messages"][0]
        for name in ("processing_ms", "rtf", "queue_chunks", "queue_ms", "backlog_ms", "server_latency_ms", "lag_ms"):
            self.assertIn(name, block)
        self.assertGreaterEqual(block["processing_ms"], 9)
        self.assertAlmostEqual(block["rtf"], block["processing_ms"] / 100)
        self.assertEqual(block["queue_ms"], block["queue_chunks"] * 20)


class DisconnectionTests(ServerTestCase):
    async def test_a_client_that_vanishes_is_cleaned_up_and_its_loss_is_recorded(self):
        server = await self.start(delay_ms=50)
        socket = await self.open(server)
        audio = clients.tone(440, 12 * 320)
        for start in range(0, len(audio), CHUNK):
            await socket.send_bytes(audio[start : start + CHUNK])
        while json.loads(await socket.receive())["type"] != "block":  # wait until one block is done
            pass
        socket.abort()
        await self.wait_for_no_sessions(server)
        summary = server.finished[0]
        self.assertEqual(summary["status"], "disconnected")
        self.assertEqual(summary["accepted_samples"], 12 * 320)
        self.assertGreaterEqual(summary["processed_samples"], BLOCK_SAMPLES)
        self.assertEqual(summary["discarded_samples"], summary["accepted_samples"] - summary["processed_samples"])
        self.assertGreater(summary["discarded_samples"], 0)  # the 40 ms that never filled a block, at least

    async def test_a_disconnect_does_not_disturb_another_session(self):
        server = await self.start(delay_ms=20)
        audio = clients.tone(440, 15 * BLOCK_SAMPLES + 5)
        staying = asyncio.create_task(self.run_client(server, audio, "staying", real_time=True))
        leaving = await self.run_client(server, clients.tone(880, 15 * BLOCK_SAMPLES), "leaving", real_time=True, disconnect_after_ms=300)
        self.assertEqual(leaving["status"], "client_disconnected")
        self.assertLess(leaving["samples_sent"], 15 * BLOCK_SAMPLES)
        result = await staying
        self.assertEqual(result["status"], "completed")
        self.assertTrue(result["audio_intact"])
        await self.wait_for_no_sessions(server)
        self.assertEqual(sorted(s["status"] for s in server.finished), ["completed", "disconnected"])

    async def test_a_disconnect_during_backpressure_is_cleaned_up(self):
        server = await self.start(delay_ms=30, queue_chunks=3, max_lag_ms=None)
        socket = await self.open(server)
        audio = clients.tone(440, 30 * BLOCK_SAMPLES)
        for start in range(0, len(audio), CHUNK):
            await socket.send_bytes(audio[start : start + CHUNK])
        socket.abort()
        await self.wait_for_no_sessions(server)
        self.assertEqual(server.finished[0]["status"], "disconnected")

    async def test_stopping_the_server_ends_open_sessions(self):
        server = await self.start()
        socket = await self.open(server)
        self.assertEqual(json.loads(await socket.receive())["type"], "ready")
        await socket.send_bytes(clients.tone(440, 320))
        await asyncio.sleep(0.05)
        await server.stop()
        self.assertEqual(len(server.sessions), 0)
        self.assertEqual(server.finished[0]["status"], "server_stopped")
        with self.assertRaises(ws.ConnectionClosed):
            while True:
                await asyncio.wait_for(socket.receive(), 2)


class InvalidInputTests(ServerTestCase):
    async def rejected(self, server, socket) -> tuple[dict, int]:
        messages, code = await self.messages_until_closed(socket)
        await self.wait_for_no_sessions(server)
        self.assertEqual(server.finished[-1]["status"], "rejected")
        return messages[-1], code

    async def test_the_first_message_must_be_a_start_message(self):
        server = await self.start()
        for first in ('{"type": "end"}', "not json", b"\x00\x00"):
            with self.subTest(first=first):
                socket = await ws.connect(HOST, server.port)
                self.addCleanup(socket.abort)
                await (socket.send_text(first) if isinstance(first, str) else socket.send_bytes(first))
                error, code = await self.rejected(server, socket)
                self.assertEqual((error["type"], code), ("error", ws.CLOSE_POLICY_VIOLATION))

    async def test_other_audio_formats_are_refused(self):
        server = await self.start()
        for change in ({"sample_rate_hz": 8000}, {"channels": 2}, {"sample_format": "f32le"}, {"chunk_ms": 10}):
            with self.subTest(change=change):
                error, code = await self.rejected(server, await self.open(server, **change))
                self.assertEqual(code, ws.CLOSE_UNSUPPORTED_DATA)
                self.assertIn(next(iter(change)), error["message"])

    async def test_a_client_delay_must_be_valid_and_allowed(self):
        server = await self.start()
        for value in (-1, 1001, "50", True):
            with self.subTest(value=value):
                _, code = await self.rejected(server, await self.open(server, simulated_delay_ms=value))
                self.assertEqual(code, ws.CLOSE_POLICY_VIOLATION)
        strict = await self.start(allow_client_delay=False)
        _, code = await self.rejected(strict, await self.open(strict, simulated_delay_ms=50))
        self.assertEqual(code, ws.CLOSE_POLICY_VIOLATION)

    async def test_badly_sized_chunks_end_the_session(self):
        server = await self.start()
        cases = {"too long": [bytes(642)], "odd length": [bytes(641)], "empty": [b""], "audio after a short chunk": [bytes(320), bytes(640)]}
        for name, chunks in cases.items():
            with self.subTest(name):
                socket = await self.open(server)
                for chunk in chunks:
                    await socket.send_bytes(chunk)
                error, code = await self.rejected(server, socket)
                self.assertEqual((error["type"], code), ("error", ws.CLOSE_POLICY_VIOLATION))

    async def test_an_unknown_text_message_ends_the_session(self):
        server = await self.start()
        socket = await self.open(server)
        await socket.send_text('{"type": "pause"}')
        _, code = await self.rejected(server, socket)
        self.assertEqual(code, ws.CLOSE_POLICY_VIOLATION)

    async def test_a_client_that_never_starts_is_timed_out(self):
        original = server_module.START_TIMEOUT_SECONDS
        server_module.START_TIMEOUT_SECONDS = 0.05
        self.addCleanup(setattr, server_module, "START_TIMEOUT_SECONDS", original)
        server = await self.start()
        socket = await ws.connect(HOST, server.port)
        self.addCleanup(socket.abort)
        _, code = await self.rejected(server, socket)
        self.assertEqual(code, ws.CLOSE_POLICY_VIOLATION)

    async def test_a_bad_session_does_not_affect_a_good_one(self):
        server = await self.start(delay_ms=10)
        audio = clients.tone(440, 8 * BLOCK_SAMPLES + 9)
        good = asyncio.create_task(self.run_client(server, audio, real_time=True))
        bad = await self.open(server)
        await bad.send_bytes(bytes(642))
        await self.messages_until_closed(bad)
        result = await good
        self.assertTrue(result["audio_intact"])
        self.assertEqual(result["status"], "completed")


class FailureTests(ServerTestCase):
    async def test_a_failure_while_processing_ends_only_that_session(self):
        async def process(block: bytes, delay_ms: float) -> None:
            if delay_ms == 999:
                raise RuntimeError("simulated model failure")

        server = server_module.StreamServer(server_module.ServerConfig(port=0, delay_ms=0), process=process)
        await server.start()
        self.addAsyncCleanup(server.stop)
        with self.assertLogs("stream_server", level="ERROR"):
            failing, working = await asyncio.gather(
                self.run_client(server, clients.tone(440, 3 * BLOCK_SAMPLES), "failing", delay_ms=999),
                self.run_client(server, clients.tone(880, 3 * BLOCK_SAMPLES), "working"),
            )
        self.assertEqual(failing["close_code"], 1011)
        self.assertIsNone(failing["done"])
        self.assertEqual(working["status"], "completed")
        self.assertTrue(working["audio_intact"])
        await self.wait_for_no_sessions(server)
        self.assertEqual(sorted(s["status"] for s in server.finished), ["completed", "failed"])


class ScenarioTests(unittest.TestCase):
    def test_the_scenarios_cover_normal_overload_isolation_and_disconnection(self):
        self.assertEqual(set(clients.SCENARIOS), {"normal", "overload-wait", "overload-reject", "isolation", "disconnect"})
        self.assertEqual([c["delay_ms"] for c in clients.SCENARIOS["normal"]["clients"]], [50, 50])
        self.assertEqual([c["delay_ms"] for c in clients.SCENARIOS["overload-reject"]["clients"]], [150, 150])
        self.assertIsNone(clients.SCENARIOS["overload-wait"]["max_lag_ms"])


if __name__ == "__main__":
    unittest.main()
