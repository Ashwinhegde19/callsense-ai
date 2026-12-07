"""A local WebSocket server that takes streamed audio and simulates slow inference.

Each client connection is one session. A session has its own bounded queue and its own
consumer task, so sessions do not share audio or wait on each other.

- Audio comes in as binary messages: 16 kHz mono, signed 16-bit little-endian PCM, in
  20 ms chunks of 640 bytes. Only the last chunk of a stream may be shorter.
- The consumer collects chunks into 100 ms blocks and "processes" each block by waiting
  a fixed time, 50 ms by default. No speech model is run.
- Backpressure: when a session's queue is full, the server tells the client, stops
  reading that client's socket, and reads again once there is room. Nothing is dropped.
- Overload: when a session falls further behind real time than the allowed lag, the
  server says so, stops accepting audio, finishes the audio it has accepted, reports
  exactly how much that was, and closes the session with code 1013.
- End of stream: the client sends {"type": "end"}. The remaining partial block is
  processed, a final summary is sent, and the session is removed.

Messages are described in docs/streaming_server.md. Standard library only.

Usage, from the repository root:
    stream_server.py [--host 127.0.0.1] [--port 8765] [--delay-ms 50]
                     [--queue-chunks 50] [--max-lag-ms 2000] [--max-sessions 8]
"""

import argparse
import asyncio
import hashlib
import importlib.util
import itertools
import json
import logging
import sys
import time
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field
from pathlib import Path


def _load(name: str):
    """Load a sibling script as a module. The scripts folder is not a package."""
    if name in sys.modules:
        return sys.modules[name]
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parent / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


simulator = _load("stream_simulator")  # Day 1: block buffer, sizes and unit conversions
ws_protocol = _load("ws_protocol")

CHUNK_BYTES = simulator.samples_in(simulator.CHUNK_MS) * simulator.SAMPLE_WIDTH_BYTES  # 640
START_TIMEOUT_SECONDS = 5.0
LOG = logging.getLogger("stream_server")


@dataclass
class ServerConfig:
    host: str = "127.0.0.1"
    port: int = 8765  # 0 picks a free port
    delay_ms: float = 50.0  # simulated inference time per block
    queue_chunks: int = 50  # per-session queue limit: 50 chunks is one second of audio
    max_lag_ms: float | None = 2000.0  # None never rejects a session for being behind
    max_sessions: int = 8
    allow_client_delay: bool = True  # a client may ask for its own simulated delay; simulation only


class SessionError(Exception):
    """The client sent something the session cannot accept."""

    def __init__(self, message: str, code: int = ws_protocol.CLOSE_POLICY_VIOLATION) -> None:
        super().__init__(message)
        self.code = code


async def simulated_inference(block: bytes, delay_ms: float) -> None:
    """Stand in for a speech model: wait a fixed time, whatever the block holds."""
    await asyncio.sleep(delay_ms / 1000)


@dataclass
class Session:
    """Everything one client connection owns. Nothing here is shared between sessions."""

    session_id: str
    ws: "ws_protocol.WebSocket"
    delay_ms: float
    queue: asyncio.Queue
    buffer: "simulator.BlockBuffer" = field(default_factory=lambda: simulator.BlockBuffer())
    stop_reading: asyncio.Event = field(default_factory=asyncio.Event)
    digest: "hashlib._Hash" = field(default_factory=hashlib.sha256)
    status: str = "open"
    detail: str = ""
    opened_at: float = field(default_factory=time.perf_counter)
    first_chunk_at: float | None = None
    received_chunks: int = 0  # read from the socket
    accepted_chunks: int = 0  # placed in the queue
    accepted_samples: int = 0
    processed_samples: int = 0
    short_chunk_seen: bool = False
    ending: bool = False
    overloaded: bool = False
    backpressure: bool = False
    backpressure_since: float = 0.0
    backpressure_events: int = 0
    backpressure_ms: float = 0.0
    queue_max_chunks: int = 0
    lag_max_ms: float = 0.0
    records: list[dict] = field(default_factory=list)

    def summary(self) -> dict:
        records = self.records
        full = [r for r in records if r["samples"] == simulator.samples_in(simulator.BLOCK_MS)]

        def mean(values: list[float]) -> float:
            return sum(values) / len(values) if values else 0.0

        return {
            "session_id": self.session_id,
            "status": self.status,
            "detail": self.detail,
            "simulated_delay_ms": self.delay_ms,
            "accepted_chunks": self.accepted_chunks,
            "accepted_samples": self.accepted_samples,
            "processed_samples": self.processed_samples,
            "discarded_samples": self.accepted_samples - self.processed_samples,  # only after a disconnect or a failure
            "blocks": len(records),
            "last_block_samples": records[-1]["samples"] if records else 0,
            "sha256": self.digest.hexdigest(),  # of all processed audio, in order
            "queue_limit_chunks": self.queue.maxsize,
            "queue_max_chunks": self.queue_max_chunks,
            "backpressure_events": self.backpressure_events,
            "backpressure_ms": self.backpressure_ms,
            "lag_max_ms": self.lag_max_ms,
            "processing_ms_mean": mean([r["processing_ms"] for r in records]),
            "rtf_full_blocks_mean": mean([r["rtf"] for r in full]),
            "server_latency_ms_mean": mean([r["server_latency_ms"] for r in records]),
            "server_latency_ms_max": max((r["server_latency_ms"] for r in records), default=0.0),
            "duration_ms": 1000 * (time.perf_counter() - self.opened_at),
        }


class StreamServer:
    """Accept WebSocket clients and run one independent session for each."""

    def __init__(self, config: ServerConfig | None = None, process: Callable[[bytes, float], Awaitable[None]] = simulated_inference) -> None:
        self.config = config or ServerConfig()
        self._process = process
        self._server: asyncio.AbstractServer | None = None
        self._tasks: set[asyncio.Task] = set()
        self._ids = itertools.count(1)
        self.sessions: dict[str, Session] = {}  # open sessions only
        self.finished: list[dict] = []  # one summary per closed session
        self.refused = 0  # connections turned away because the server was full
        self.port = self.config.port

    async def start(self) -> None:
        self._server = await asyncio.start_server(self._on_connection, self.config.host, self.config.port)
        self.port = self._server.sockets[0].getsockname()[1]

    async def stop(self) -> None:
        """Stop listening and end every open session."""
        if self._server is not None:
            self._server.close()
        for task in list(self._tasks):
            task.cancel()
        await asyncio.gather(*self._tasks, return_exceptions=True)
        if self._server is not None:
            await self._server.wait_closed()

    async def __aenter__(self) -> "StreamServer":
        await self.start()
        return self

    async def __aexit__(self, *exc_info) -> None:
        await self.stop()

    # ---- one connection ----

    async def _on_connection(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
        task = asyncio.current_task()
        assert task is not None
        self._tasks.add(task)
        try:
            try:
                ws = await ws_protocol.accept(reader, writer)
            except ws_protocol.ProtocolError:
                return
            if len(self.sessions) >= self.config.max_sessions:
                self.refused += 1
                try:
                    await self._send(ws, {"type": "error", "reason": "server_full", "message": "Too many sessions. Try again later."})
                    await ws.close(ws_protocol.CLOSE_TRY_AGAIN_LATER, "server full")
                except ws_protocol.ConnectionClosed:
                    pass
                return
            session = Session(
                session_id=f"s{next(self._ids)}", ws=ws, delay_ms=self.config.delay_ms, queue=asyncio.Queue(maxsize=self.config.queue_chunks)
            )
            self.sessions[session.session_id] = session
            try:
                await self._run_session(session)
            except asyncio.CancelledError:
                session.status, session.detail = "server_stopped", "the server shut down"
                raise
            finally:
                # Cleanup happens here whatever ended the session.
                del self.sessions[session.session_id]
                summary = session.summary()
                self.finished.append(summary)
                LOG.info("session closed %s", json.dumps(summary))
                writer.close()
        finally:
            self._tasks.discard(task)

    async def _send(self, ws, message: dict) -> None:
        await ws.send_text(json.dumps(message))

    async def _run_session(self, session: Session) -> None:
        ws = session.ws
        tasks: list[asyncio.Task] = []
        try:
            await self._handshake(session)
            consumer = asyncio.create_task(self._consume(session))
            reader = asyncio.create_task(self._read(session))
            tasks += [consumer, reader]
            await asyncio.wait({reader, consumer}, return_when=asyncio.FIRST_COMPLETED)
            if not reader.done():  # the consumer stopped first, which only happens when it fails
                await consumer
            reason = await reader  # "end" or "overloaded"; raises if the client left or misbehaved

            # No more audio will be accepted. Let the consumer finish what was accepted.
            end_marker = asyncio.create_task(session.queue.put(None))
            tasks.append(end_marker)
            await asyncio.wait({end_marker, consumer}, return_when=asyncio.FIRST_COMPLETED)
            await consumer

            # A session that was told it is overloaded ends as overloaded, even if its "end" arrived at the same moment.
            session.status = "overloaded" if session.overloaded or reason != "end" else "completed"
            await self._send(ws, {"type": "done", **session.summary()})
            await ws.close(ws_protocol.CLOSE_NORMAL if session.status == "completed" else ws_protocol.CLOSE_TRY_AGAIN_LATER, session.status)
        except SessionError as error:
            session.status, session.detail = "rejected", str(error)
            await self._fail(session, error.code, str(error))
        except ws_protocol.ProtocolError as error:
            session.status, session.detail = "rejected", str(error)
            await self._fail(session, error.code, str(error))
        except ws_protocol.ConnectionClosed as error:
            # The client went away without ending the stream. Audio it had sent but
            # that was not processed yet is discarded, and the summary says how much.
            session.status, session.detail = "disconnected", f"close code {error.code}"
        except Exception as error:  # a fault in the server itself: end this session only
            session.status, session.detail = "failed", f"{type(error).__name__}: {error}"
            LOG.exception("session %s failed", session.session_id)
            await self._fail(session, 1011, "internal error")
        finally:
            for task in tasks:
                if not task.done():
                    task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)  # also collects their errors
            self._end_backpressure(session)

    async def _fail(self, session: Session, code: int, message: str) -> None:
        try:
            await self._send(session.ws, {"type": "error", "reason": "protocol", "message": message})
            await session.ws.close(code, message)
        except ws_protocol.ConnectionClosed:
            pass

    async def _handshake(self, session: Session) -> None:
        """The first message must describe the audio. Anything else ends the session."""
        try:
            message = await asyncio.wait_for(session.ws.receive(), START_TIMEOUT_SECONDS)
        except asyncio.TimeoutError:
            raise SessionError("No start message was received in time.") from None
        try:
            start = json.loads(message) if isinstance(message, str) else None
        except json.JSONDecodeError:
            start = None
        if not isinstance(start, dict) or start.get("type") != "start":
            raise SessionError('The first message must be {"type": "start", ...}.')
        wanted = {"sample_rate_hz": simulator.SAMPLE_RATE_HZ, "channels": 1, "sample_format": "s16le", "chunk_ms": simulator.CHUNK_MS}
        for name, value in wanted.items():
            if start.get(name) != value:
                raise SessionError(f"Unsupported audio: {name} must be {value!r}.", ws_protocol.CLOSE_UNSUPPORTED_DATA)
        if "simulated_delay_ms" in start:
            delay = start["simulated_delay_ms"]
            if not self.config.allow_client_delay or not isinstance(delay, (int, float)) or isinstance(delay, bool) or not 0 <= delay <= 1000:
                raise SessionError("simulated_delay_ms must be a number from 0 to 1000, and the server must allow it.")
            session.delay_ms = float(delay)
        await self._send(
            session.ws,
            {
                "type": "ready", "session_id": session.session_id, "chunk_ms": simulator.CHUNK_MS, "chunk_bytes": CHUNK_BYTES,
                "block_ms": simulator.BLOCK_MS, "queue_limit_chunks": session.queue.maxsize, "max_lag_ms": self.config.max_lag_ms,
                "simulated_delay_ms": session.delay_ms,
            },
        )

    # ---- producer side of the session: socket to queue ----

    async def _next_message(self, session: Session) -> str | bytes | None:
        """The next message from the client, or None once the session must stop reading."""
        receive = asyncio.create_task(session.ws.receive())
        stop = asyncio.create_task(session.stop_reading.wait())
        try:
            await asyncio.wait({receive, stop}, return_when=asyncio.FIRST_COMPLETED)
            if receive.done():
                return receive.result()
            return None
        finally:
            for task in (receive, stop):
                if not task.done():
                    task.cancel()
            await asyncio.gather(receive, stop, return_exceptions=True)

    async def _read(self, session: Session) -> str:
        while True:
            if session.stop_reading.is_set():
                return "overloaded"
            message = await self._next_message(session)
            if message is None:
                return "overloaded"
            if isinstance(message, str):
                try:
                    data = json.loads(message)
                except json.JSONDecodeError:
                    data = None
                if isinstance(data, dict) and data.get("type") == "end":
                    session.ending = True
                    return "end"
                raise SessionError('After "start", text messages must be {"type": "end"}.')
            if not message or len(message) > CHUNK_BYTES or len(message) % simulator.SAMPLE_WIDTH_BYTES:
                raise SessionError(f"An audio chunk must be 1 to {CHUNK_BYTES} bytes of whole 16-bit samples; got {len(message)} bytes.")
            if session.short_chunk_seen:
                raise SessionError("Only the last chunk of a stream may be shorter than 20 ms.")
            session.short_chunk_seen = len(message) < CHUNK_BYTES
            arrived = time.perf_counter()
            session.received_chunks += 1
            if session.first_chunk_at is None:
                session.first_chunk_at = arrived
            if session.queue.full():
                await self._begin_backpressure(session)
            await session.queue.put((message, arrived))  # waits for room; while it waits, the socket is not read
            session.accepted_chunks += 1
            session.accepted_samples += len(message) // simulator.SAMPLE_WIDTH_BYTES
            session.queue_max_chunks = max(session.queue_max_chunks, session.queue.qsize())

    async def _begin_backpressure(self, session: Session) -> None:
        if session.backpressure:
            return
        session.backpressure = True
        session.backpressure_since = time.perf_counter()
        session.backpressure_events += 1
        await self._send(session.ws, {"type": "backpressure", "state": "on", "queue_chunks": session.queue.qsize()})

    def _end_backpressure(self, session: Session) -> bool:
        if not session.backpressure:
            return False
        session.backpressure = False
        session.backpressure_ms += 1000 * (time.perf_counter() - session.backpressure_since)
        return True

    # ---- consumer side of the session: queue to simulated inference ----

    async def _consume(self, session: Session) -> None:
        block_samples = simulator.samples_in(simulator.BLOCK_MS)
        low_water = session.queue.maxsize // 2
        arrived = 0.0
        while True:
            item = await session.queue.get()
            if session.queue.qsize() <= low_water and self._end_backpressure(session):
                await self._send(session.ws, {"type": "backpressure", "state": "off", "queue_chunks": session.queue.qsize()})
            if item is None:
                blocks = [block for block in [session.buffer.flush()] if block]  # the final, shorter block
            else:
                chunk, arrived = item
                blocks = session.buffer.add(chunk)
            for block in blocks:
                samples = len(block) // simulator.SAMPLE_WIDTH_BYTES
                queue_chunks = session.queue.qsize()
                started = time.perf_counter()
                await self._process(block, session.delay_ms)
                finished = time.perf_counter()
                session.digest.update(block)
                session.processed_samples += samples
                audio_ms = simulator.to_ms(samples)
                assert session.first_chunk_at is not None
                # How far the processed audio is behind a live source that started with the first chunk.
                lag_ms = 1000 * (finished - session.first_chunk_at) - simulator.to_ms(session.processed_samples)
                session.lag_max_ms = max(session.lag_max_ms, lag_ms)
                record = {
                    "block": len(session.records),
                    "samples": samples,
                    "sha256": hashlib.sha256(block).hexdigest(),
                    "processing_ms": 1000 * (finished - started),
                    "rtf": 1000 * (finished - started) / audio_ms,
                    "queue_chunks": queue_chunks,  # waiting behind this block when its processing started
                    "queue_ms": queue_chunks * simulator.CHUNK_MS,
                    "backlog_ms": simulator.to_ms(session.accepted_samples - session.processed_samples),  # accepted, not yet processed
                    "server_latency_ms": 1000 * (finished - arrived),  # from the block's last chunk arriving to its result
                    "lag_ms": lag_ms,
                    "final": samples < block_samples or item is None,
                }
                session.records.append(record)
                await self._send(session.ws, {"type": "block", **record})
                limit = self.config.max_lag_ms
                if limit is not None and lag_ms > limit and not session.overloaded and not session.ending:
                    session.overloaded = True
                    session.stop_reading.set()
                    await self._send(
                        session.ws,
                        {
                            "type": "overload", "reason": "lag", "lag_ms": lag_ms, "max_lag_ms": limit,
                            "message": "The session is too far behind real time. No more audio is accepted; audio already accepted will be processed.",
                        },
                    )
            if item is None:
                return


def main() -> None:
    parser = argparse.ArgumentParser(description="Local WebSocket server with simulated inference delay")
    parser.add_argument("--host", default="127.0.0.1", help="Address to listen on (default 127.0.0.1, this machine only)")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--delay-ms", type=float, default=50.0, help="Simulated inference time per 100 ms block (default 50)")
    parser.add_argument("--queue-chunks", type=int, default=50, help="Per-session queue limit in 20 ms chunks (default 50)")
    parser.add_argument("--max-lag-ms", type=float, default=2000.0, help="Reject a session that falls this far behind; 0 never rejects (default 2000)")
    parser.add_argument("--max-sessions", type=int, default=8)
    arguments = parser.parse_args()
    if arguments.queue_chunks < 1 or arguments.max_sessions < 1:
        parser.error("--queue-chunks and --max-sessions must be at least 1")
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(message)s")
    config = ServerConfig(
        host=arguments.host, port=arguments.port, delay_ms=arguments.delay_ms, queue_chunks=arguments.queue_chunks,
        max_lag_ms=arguments.max_lag_ms or None, max_sessions=arguments.max_sessions,
    )

    async def serve() -> None:
        async with StreamServer(config) as server:
            LOG.info("listening on ws://%s:%s  delay %s ms  queue %s chunks  max lag %s ms", config.host, server.port, config.delay_ms, config.queue_chunks, config.max_lag_ms)
            await asyncio.Event().wait()

    try:
        asyncio.run(serve())
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
