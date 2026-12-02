"""Simulate streaming a WAV file to a slow consumer, and measure how far it falls behind.

A producer thread reads a 16 kHz mono 16-bit PCM WAV file and emits 20 ms chunks at
real-time intervals, as a microphone or a phone line would. A separate consumer thread
collects the chunks into 100 ms blocks and "processes" each block by sleeping for a
fixed time, which stands in for a speech model. No model is run.

For every block the consumer logs the processing time, the real-time factor (RTF), the
audio waiting in the buffer behind it, and the backlog of audio not yet processed. At the end of the file the last chunk and
the last block may be shorter than the others. They are still emitted and processed, so
every sample that was read is processed exactly once.

Standard library only.

Usage, from the repository root:
    stream_simulator.py FILE [--delay-ms 50] [--log blocks.jsonl]
"""

import argparse
import hashlib
import json
import queue
import threading
import time
import wave
from collections.abc import Callable, Iterator
from dataclasses import asdict, dataclass
from pathlib import Path

SAMPLE_RATE_HZ = 16_000
SAMPLE_WIDTH_BYTES = 2
CHUNK_MS = 20
BLOCK_MS = 100


def samples_in(milliseconds: int) -> int:
    """Number of samples in a whole number of milliseconds of 16 kHz audio."""
    return SAMPLE_RATE_HZ * milliseconds // 1000


def to_ms(samples: int) -> float:
    """Length of a number of samples, in milliseconds."""
    return 1000 * samples / SAMPLE_RATE_HZ


def read_chunks(path: str | Path, chunk_ms: int = CHUNK_MS) -> Iterator[bytes]:
    """Yield the audio of a WAV file as chunks of chunk_ms. The last may be shorter.

    Only 16 kHz mono 16-bit PCM is accepted. The file is read chunk by chunk, so memory
    use does not grow with its length.
    """
    with wave.open(str(path), "rb") as wav_file:
        found = (wav_file.getframerate(), wav_file.getnchannels(), wav_file.getsampwidth())
        if found != (SAMPLE_RATE_HZ, 1, SAMPLE_WIDTH_BYTES):
            raise ValueError(f"Expected 16 kHz mono 16-bit PCM, found {found[0]} Hz, {found[1]} channel(s), {found[2] * 8}-bit")
        while True:
            chunk = wav_file.readframes(samples_in(chunk_ms))
            if not chunk:
                return
            yield chunk


class BlockBuffer:
    """Collect chunks of audio and hand them back as fixed-size blocks.

    Nothing is dropped: audio that does not fill a block stays in the buffer until more
    arrives, or until flush() returns it as a final, shorter block.
    """

    def __init__(self, block_ms: int = BLOCK_MS) -> None:
        self._block_bytes = samples_in(block_ms) * SAMPLE_WIDTH_BYTES
        self._pending = bytearray()

    @property
    def pending_samples(self) -> int:
        """Samples held that do not yet fill a block."""
        return len(self._pending) // SAMPLE_WIDTH_BYTES

    def add(self, chunk: bytes) -> list[bytes]:
        """Add a chunk and return every full block now available, oldest first."""
        if len(chunk) % SAMPLE_WIDTH_BYTES:
            raise ValueError("A chunk must hold whole 16-bit samples")
        self._pending.extend(chunk)
        blocks = []
        while len(self._pending) >= self._block_bytes:
            blocks.append(bytes(self._pending[: self._block_bytes]))
            del self._pending[: self._block_bytes]
        return blocks

    def flush(self) -> bytes | None:
        """Return the audio left over as one short block, or None if there is none."""
        if not self._pending:
            return None
        block = bytes(self._pending)
        self._pending.clear()
        return block


@dataclass
class BlockRecord:
    """What happened to one processing block. Times are milliseconds from the stream start."""

    block: int
    samples: int
    audio_ms: float
    ready_ms: float  # when the block's last chunk was emitted
    started_ms: float  # when processing began
    finished_ms: float  # when processing ended
    processing_ms: float  # finished minus started
    rtf: float  # processing time divided by the block's audio length
    buffer_ms: float  # audio still waiting behind this block when its processing started; 0 means caught up
    backlog_ms: float  # audio emitted but not yet processed when this block finished
    latency_ms: float  # finished minus ready: how long the audio waited for its result


def sleep_for(milliseconds: float) -> Callable[[bytes], None]:
    """A stand-in for a model: wait a fixed time for every block, whatever its length."""

    def process(block: bytes) -> None:
        time.sleep(milliseconds / 1000)

    return process


class StreamSimulator:
    """Run one producer and one consumer over one stream of chunks.

    The producer and the consumer share only a queue and a count of emitted samples.
    The queue has no size limit: a slow consumer makes it grow, and nothing is dropped.
    """

    def __init__(
        self,
        chunks: Iterator[bytes],
        process: Callable[[bytes], None],
        chunk_ms: int = CHUNK_MS,
        block_ms: int = BLOCK_MS,
        real_time: bool = True,
    ) -> None:
        self._chunks = chunks
        self._process = process
        self._chunk_ms = chunk_ms
        self._block_ms = block_ms
        self._real_time = real_time  # False emits chunks without waiting, for fast tests
        self._queue: queue.Queue[tuple[bytes, float] | None] = queue.Queue()
        self._lock = threading.Lock()
        self._emitted_samples = 0
        self._processed_samples = 0
        self._errors: list[BaseException] = []
        self._start = 0.0
        self.records: list[BlockRecord] = []
        self.chunks_emitted = 0
        self.emit_lateness_ms: list[float] = []
        self.source_finished_ms = 0.0
        self.backlog_ms_when_source_ended = 0.0
        self.emitted_digest = hashlib.sha256()
        self.processed_digest = hashlib.sha256()

    def _now_ms(self) -> float:
        return 1000 * (time.perf_counter() - self._start)

    def _produce(self) -> None:
        try:
            for index, chunk in enumerate(self._chunks):
                due_ms = index * self._chunk_ms  # scheduled against the start, so lateness does not add up
                if self._real_time:
                    wait_ms = due_ms - self._now_ms()
                    if wait_ms > 0:
                        time.sleep(wait_ms / 1000)
                emitted_ms = self._now_ms()
                self.emit_lateness_ms.append(emitted_ms - due_ms)
                self.emitted_digest.update(chunk)
                with self._lock:
                    self._emitted_samples += len(chunk) // SAMPLE_WIDTH_BYTES
                    self.chunks_emitted += 1
                self._queue.put((chunk, emitted_ms))
        except BaseException as error:  # reported by run(), after the consumer has stopped
            self._errors.append(error)
        finally:
            self.source_finished_ms = self._now_ms()
            with self._lock:  # a block still being processed counts as not processed
                self.backlog_ms_when_source_ended = to_ms(self._emitted_samples - self._processed_samples)
            self._queue.put(None)  # end of stream

    def _consume(self) -> None:
        try:
            buffer = BlockBuffer(self._block_ms)
            taken_samples = 0  # samples handed to processing so far
            ready_ms = 0.0
            while True:
                item = self._queue.get()
                if item is None:
                    blocks = [block for block in [buffer.flush()] if block]
                else:
                    chunk, ready_ms = item
                    blocks = buffer.add(chunk)
                for block in blocks:
                    samples = len(block) // SAMPLE_WIDTH_BYTES
                    taken_samples += samples
                    with self._lock:
                        buffer_samples = self._emitted_samples - taken_samples
                    started_ms = self._now_ms()
                    self._process(block)
                    finished_ms = self._now_ms()
                    self.processed_digest.update(block)
                    with self._lock:
                        self._processed_samples += samples
                        backlog_samples = self._emitted_samples - self._processed_samples
                    audio_ms = to_ms(samples)
                    self.records.append(
                        BlockRecord(
                            block=len(self.records), samples=samples, audio_ms=audio_ms, ready_ms=ready_ms, started_ms=started_ms,
                            finished_ms=finished_ms, processing_ms=finished_ms - started_ms, rtf=(finished_ms - started_ms) / audio_ms,
                            buffer_ms=to_ms(buffer_samples), backlog_ms=to_ms(backlog_samples), latency_ms=finished_ms - ready_ms,
                        )
                    )
                if item is None:
                    return
        except BaseException as error:
            self._errors.append(error)

    def run(self) -> dict:
        """Stream every chunk, wait for the consumer to finish, and return a summary."""
        self._start = time.perf_counter()
        producer = threading.Thread(target=self._produce, name="producer")
        consumer = threading.Thread(target=self._consume, name="consumer")
        consumer.start()
        producer.start()
        producer.join()
        consumer.join()
        if self._errors:
            raise self._errors[0]
        return self.summary()

    def summary(self) -> dict:
        """Totals for the run. Times are in milliseconds."""
        records = self.records
        audio_ms = sum(record.audio_ms for record in records)
        processing_ms = sum(record.processing_ms for record in records)

        def mean(values: list[float]) -> float:
            return sum(values) / len(values) if values else 0.0

        return {
            "chunk_ms": self._chunk_ms,
            "block_ms": self._block_ms,
            "chunks_emitted": self.chunks_emitted,
            "blocks_processed": len(records),
            "samples_emitted": self._emitted_samples,
            "samples_processed": sum(record.samples for record in records),
            "no_samples_lost": self.emitted_digest.hexdigest() == self.processed_digest.hexdigest(),
            "audio_ms": audio_ms,
            "last_block_ms": records[-1].audio_ms if records else 0.0,
            "source_finished_ms": self.source_finished_ms,
            "consumer_finished_ms": records[-1].finished_ms if records else 0.0,
            "processing_ms_mean": mean([record.processing_ms for record in records]),
            "processing_ms_max": max((record.processing_ms for record in records), default=0.0),
            "rtf_overall": processing_ms / audio_ms if audio_ms else 0.0,  # all processing time over all audio
            "rtf_full_blocks_mean": mean([record.rtf for record in records if record.samples == samples_in(self._block_ms)]),
            "buffer_ms_mean": mean([record.buffer_ms for record in records]),
            "buffer_ms_max": max((record.buffer_ms for record in records), default=0.0),
            "backlog_ms_mean": mean([record.backlog_ms for record in records]),
            "backlog_ms_max": max((record.backlog_ms for record in records), default=0.0),
            "backlog_ms_when_source_ended": self.backlog_ms_when_source_ended,
            "latency_ms_mean": mean([record.latency_ms for record in records]),
            "latency_ms_max": max((record.latency_ms for record in records), default=0.0),
            "emit_lateness_ms_mean": mean(self.emit_lateness_ms),
            "emit_lateness_ms_max": max(self.emit_lateness_ms, default=0.0),
        }


def simulate(path: str | Path, delay_ms: float, real_time: bool = True) -> tuple[dict, list[BlockRecord]]:
    """Stream one WAV file to a consumer that takes delay_ms per block."""
    simulator = StreamSimulator(read_chunks(path), sleep_for(delay_ms), real_time=real_time)
    summary = simulator.run()
    summary["simulated_delay_ms"] = delay_ms
    return summary, simulator.records


def main() -> None:
    parser = argparse.ArgumentParser(description="Stream a 16 kHz mono 16-bit WAV file to a simulated slow consumer")
    parser.add_argument("file", type=Path, help="Path to a WAV file")
    parser.add_argument("--delay-ms", type=float, default=50.0, help="Simulated processing time per block (default 50)")
    parser.add_argument("--log", type=Path, help="Write one JSON line per block to this file")
    arguments = parser.parse_args()
    try:
        summary, records = simulate(arguments.file, arguments.delay_ms)
    except (OSError, EOFError, ValueError, wave.Error) as error:
        parser.exit(1, f"Unable to stream WAV file: {error}\n")

    print(f"{'block':>5} {'audio_ms':>8} {'proc_ms':>8} {'rtf':>6} {'buffer_ms':>9} {'backlog_ms':>10} {'latency_ms':>10}")
    for record in records:
        print(
            f"{record.block:>5} {record.audio_ms:>8.1f} {record.processing_ms:>8.1f} {record.rtf:>6.2f} "
            f"{record.buffer_ms:>9.1f} {record.backlog_ms:>10.1f} {record.latency_ms:>10.1f}"
        )
    if arguments.log:
        with arguments.log.open("w", encoding="utf-8") as log_file:
            for record in records:
                log_file.write(json.dumps(asdict(record)) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
