"""Tests for the audio streaming simulator, using generated audio only."""

import importlib.util
import random
import struct
import sys
import tempfile
import threading
import time
import unittest
import wave
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "stream_simulator.py"
SPEC = importlib.util.spec_from_file_location("stream_simulator", SCRIPT)
assert SPEC is not None and SPEC.loader is not None
simulator = importlib.util.module_from_spec(SPEC)
sys.modules["stream_simulator"] = simulator  # dataclasses look the module up by name
SPEC.loader.exec_module(simulator)

CHUNK = simulator.samples_in(simulator.CHUNK_MS)  # 320 samples
BLOCK = simulator.samples_in(simulator.BLOCK_MS)  # 1600 samples


def pcm(samples: int, seed: int = 7) -> bytes:
    """Random 16-bit samples, so that lost, repeated or reordered audio changes the bytes."""
    rng = random.Random(seed)
    return struct.pack(f"<{samples}h", *(rng.randint(-32768, 32767) for _ in range(samples)))


def chunks_of(audio: bytes, samples: int = CHUNK) -> list[bytes]:
    size = samples * 2
    return [audio[start : start + size] for start in range(0, len(audio), size)]


class WavTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)

    def make_wav(self, audio: bytes, sample_rate: int = 16_000, channels: int = 1, sample_width: int = 2) -> Path:
        path = self.root / "audio.wav"
        with wave.open(str(path), "wb") as wav_file:
            wav_file.setnchannels(channels)
            wav_file.setsampwidth(sample_width)
            wav_file.setframerate(sample_rate)
            wav_file.writeframes(audio)
        return path


class ReadChunksTests(WavTestCase):
    def test_chunks_are_20_ms(self) -> None:
        self.assertEqual((CHUNK, BLOCK), (320, 1600))
        chunks = list(simulator.read_chunks(self.make_wav(pcm(16_000))))
        self.assertEqual(len(chunks), 50)
        self.assertTrue(all(len(chunk) == CHUNK * 2 for chunk in chunks))

    def test_last_chunk_is_shorter_and_nothing_is_lost(self) -> None:
        audio = pcm(3 * CHUNK + 123)
        chunks = list(simulator.read_chunks(self.make_wav(audio)))
        self.assertEqual([len(chunk) // 2 for chunk in chunks], [CHUNK, CHUNK, CHUNK, 123])
        self.assertEqual(b"".join(chunks), audio)

    def test_empty_file_has_no_chunks(self) -> None:
        self.assertEqual(list(simulator.read_chunks(self.make_wav(b""))), [])

    def test_other_formats_are_rejected(self) -> None:
        for settings in ({"sample_rate": 8_000}, {"channels": 2}, {"sample_width": 1}):
            with self.assertRaises(ValueError, msg=str(settings)):
                list(simulator.read_chunks(self.make_wav(pcm(1_600), **settings)))

    def test_missing_file(self) -> None:
        with self.assertRaises(OSError):
            list(simulator.read_chunks(self.root / "missing.wav"))


class BlockBufferTests(unittest.TestCase):
    def test_five_chunks_make_one_block(self) -> None:
        buffer = simulator.BlockBuffer()
        audio = pcm(BLOCK)
        chunks = chunks_of(audio)
        for chunk in chunks[:4]:
            self.assertEqual(buffer.add(chunk), [])
        self.assertEqual(buffer.pending_samples, 4 * CHUNK)
        self.assertEqual(buffer.add(chunks[4]), [audio])
        self.assertEqual(buffer.pending_samples, 0)
        self.assertIsNone(buffer.flush())

    def test_flush_returns_the_remainder_once(self) -> None:
        buffer = simulator.BlockBuffer()
        audio = pcm(BLOCK + 2 * CHUNK + 5)
        blocks = [block for chunk in chunks_of(audio) for block in buffer.add(chunk)]
        self.assertEqual(blocks, [audio[: BLOCK * 2]])
        self.assertEqual(buffer.pending_samples, 2 * CHUNK + 5)
        self.assertEqual(buffer.flush(), audio[BLOCK * 2 :])
        self.assertIsNone(buffer.flush())

    def test_a_large_chunk_gives_several_blocks(self) -> None:
        buffer = simulator.BlockBuffer()
        audio = pcm(2 * BLOCK + 10)
        self.assertEqual(buffer.add(audio), [audio[: BLOCK * 2], audio[BLOCK * 2 : BLOCK * 4]])
        self.assertEqual(buffer.pending_samples, 10)

    def test_any_chunk_sizes_keep_every_sample_in_order(self) -> None:
        rng = random.Random(3)
        for _ in range(50):
            audio = pcm(rng.randint(0, 3 * BLOCK), seed=rng.randint(0, 999))
            buffer = simulator.BlockBuffer()
            blocks, position = [], 0
            while position < len(audio):
                size = 2 * rng.randint(1, 700)
                blocks.extend(buffer.add(audio[position : position + size]))
                position += size
            self.assertTrue(all(len(block) == BLOCK * 2 for block in blocks))
            blocks.extend(block for block in [buffer.flush()] if block)
            self.assertEqual(b"".join(blocks), audio)

    def test_half_a_sample_is_rejected(self) -> None:
        with self.assertRaises(ValueError):
            simulator.BlockBuffer().add(b"\x00\x01\x02")


class SimulatorWithoutWaitingTests(unittest.TestCase):
    """The producer emits as fast as it can, so these tests do not depend on timing."""

    def run_stream(self, audio: bytes, process=None):
        seen: list[bytes] = []
        stream = simulator.StreamSimulator(iter(chunks_of(audio)), process or seen.append, real_time=False)
        return stream.run(), stream, seen

    def test_every_sample_is_processed_once_and_in_order(self) -> None:
        audio = pcm(4 * BLOCK + 3 * CHUNK + 77)
        summary, stream, seen = self.run_stream(audio)
        self.assertEqual(b"".join(seen), audio)
        self.assertEqual([len(block) // 2 for block in seen], [BLOCK] * 4 + [3 * CHUNK + 77])
        self.assertEqual(summary["samples_emitted"], len(audio) // 2)
        self.assertEqual(summary["samples_processed"], len(audio) // 2)
        self.assertTrue(summary["no_samples_lost"])
        self.assertEqual(summary["chunks_emitted"], 24)
        self.assertEqual(summary["blocks_processed"], 5)

    def test_records_describe_each_block(self) -> None:
        audio = pcm(2 * BLOCK + CHUNK)
        summary, stream, _ = self.run_stream(audio)
        records = stream.records
        self.assertEqual([record.block for record in records], [0, 1, 2])
        self.assertEqual([record.samples for record in records], [BLOCK, BLOCK, CHUNK])
        self.assertEqual([record.audio_ms for record in records], [100.0, 100.0, 20.0])
        self.assertEqual(summary["last_block_ms"], 20.0)
        self.assertAlmostEqual(summary["audio_ms"], 220.0)
        for record in records:
            self.assertGreaterEqual(record.finished_ms, record.started_ms)
            self.assertGreaterEqual(record.started_ms, record.ready_ms)
            self.assertAlmostEqual(record.processing_ms, record.finished_ms - record.started_ms)
            self.assertAlmostEqual(record.rtf, record.processing_ms / record.audio_ms)
            self.assertAlmostEqual(record.latency_ms, record.finished_ms - record.ready_ms)
            self.assertGreaterEqual(record.buffer_ms, 0.0)
            self.assertGreaterEqual(record.backlog_ms, 0.0)
        self.assertEqual(records[-1].backlog_ms, 0.0)  # nothing is left when the last block is done

    def test_exact_multiple_of_a_block_has_no_short_block(self) -> None:
        summary, stream, seen = self.run_stream(pcm(3 * BLOCK))
        self.assertEqual([len(block) // 2 for block in seen], [BLOCK] * 3)
        self.assertEqual(summary["last_block_ms"], 100.0)

    def test_audio_shorter_than_one_block(self) -> None:
        audio = pcm(CHUNK + 9)
        summary, stream, seen = self.run_stream(audio)
        self.assertEqual(seen, [audio])
        self.assertTrue(summary["no_samples_lost"])

    def test_empty_stream(self) -> None:
        summary, stream, seen = self.run_stream(b"")
        self.assertEqual(seen, [])
        self.assertEqual((summary["blocks_processed"], summary["samples_processed"], summary["rtf_overall"]), (0, 0, 0.0))
        self.assertTrue(summary["no_samples_lost"])

    def test_producer_and_consumer_are_separate_threads(self) -> None:
        names = {"consumer": set(), "producer": set()}

        def source():
            for chunk in chunks_of(pcm(2 * BLOCK)):
                names["producer"].add(threading.current_thread().name)
                yield chunk

        stream = simulator.StreamSimulator(source(), lambda block: names["consumer"].add(threading.current_thread().name), real_time=False)
        stream.run()
        self.assertEqual(names, {"consumer": {"consumer"}, "producer": {"producer"}})

    def test_a_failing_consumer_is_reported(self) -> None:
        def fail(block: bytes) -> None:
            raise RuntimeError("model failed")

        with self.assertRaises(RuntimeError):
            self.run_stream(pcm(2 * BLOCK), process=fail)

    def test_a_failing_source_is_reported(self) -> None:
        def source():
            yield pcm(CHUNK)
            raise OSError("read failed")

        with self.assertRaises(OSError):
            simulator.StreamSimulator(source(), lambda block: None, real_time=False).run()

    def test_buffer_grows_behind_a_slow_consumer(self) -> None:
        # Everything is emitted at once and each block takes 5 ms, so audio piles up behind the first blocks.
        summary, stream, _ = self.run_stream(pcm(6 * BLOCK), process=simulator.sleep_for(5))
        self.assertGreater(stream.records[0].buffer_ms, 0.0)
        self.assertEqual(stream.records[-1].buffer_ms, 0.0)
        self.assertGreater(summary["backlog_ms_max"], 100.0)


class RealTimeTests(WavTestCase):
    """Short real-time runs. Bounds are loose, because the machine running the tests may be busy."""

    def test_chunks_are_emitted_at_real_time_intervals(self) -> None:
        path = self.make_wav(pcm(15 * CHUNK))  # 300 ms: the last chunk is due at 280 ms
        started = time.perf_counter()
        summary, records = simulator.simulate(path, delay_ms=1)
        elapsed_ms = 1000 * (time.perf_counter() - started)
        self.assertGreaterEqual(summary["source_finished_ms"], 280.0)
        self.assertLess(summary["source_finished_ms"], 480.0)
        self.assertGreaterEqual(elapsed_ms, 280.0)
        self.assertGreaterEqual(summary["emit_lateness_ms_mean"], 0.0)
        self.assertLess(summary["emit_lateness_ms_mean"], 20.0)
        self.assertEqual(summary["simulated_delay_ms"], 1)
        # A block is ready when its fifth chunk is emitted: at 80 ms, 180 ms and 280 ms.
        for record, due_ms in zip(records, (80.0, 180.0, 280.0)):
            self.assertGreaterEqual(record.ready_ms, due_ms)
            self.assertLess(record.ready_ms, due_ms + 100.0)

    def test_fast_consumer_keeps_up(self) -> None:
        path = self.make_wav(pcm(5 * BLOCK + 2 * CHUNK))
        summary, records = simulator.simulate(path, delay_ms=20)
        self.assertTrue(summary["no_samples_lost"])
        self.assertEqual(summary["blocks_processed"], 6)
        self.assertEqual(summary["last_block_ms"], 40.0)
        self.assertLess(summary["rtf_full_blocks_mean"], 0.6)
        self.assertGreaterEqual(summary["rtf_full_blocks_mean"], 0.2)
        self.assertLess(summary["backlog_ms_max"], 200.0)

    def test_slow_consumer_falls_behind(self) -> None:
        path = self.make_wav(pcm(5 * BLOCK + 2 * CHUNK))
        summary, records = simulator.simulate(path, delay_ms=150)
        self.assertTrue(summary["no_samples_lost"])
        self.assertEqual(summary["samples_processed"], 5 * BLOCK + 2 * CHUNK)
        self.assertGreaterEqual(summary["rtf_full_blocks_mean"], 1.5)
        self.assertLess(summary["rtf_full_blocks_mean"], 2.5)
        full = [record for record in records if record.samples == BLOCK]
        self.assertGreater(full[-1].latency_ms, full[0].latency_ms + 100.0)
        self.assertGreater(summary["backlog_ms_when_source_ended"], 100.0)
        self.assertGreater(summary["consumer_finished_ms"], summary["source_finished_ms"])
        self.assertEqual(records[-1].backlog_ms, 0.0)


if __name__ == "__main__":
    unittest.main()
