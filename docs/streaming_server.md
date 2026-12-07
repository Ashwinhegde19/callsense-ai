# Streaming server: sessions, backpressure, and overload

Week 2, Day 2. Run on 2026-12-03.

This document describes a local WebSocket server that receives streamed audio from several clients at once, and what it measured with two simulated clients. **No speech model is involved.** The "model" is a fixed wait per block. Nothing leaves this machine: no external service, no paid compute, no recorded speech.

## Why

[Day 1](streaming_simulator.md) showed what happens when one consumer is slower than the audio: an unlimited buffer grows and the delay grows with it. A real service has many callers and limited memory, so it needs three things the Day 1 simulator did not have:

- separate sessions that cannot disturb each other,
- a limit on how much audio it holds per session,
- a clear answer, sent to the client, when a session cannot keep up.

## Architecture

```
 Client A (440 Hz tone)                 Server, one asyncio event loop
 20 ms chunks, real time                +--------------------------------------------------+
        |                               |  Session s1                                      |
        |  WebSocket, binary PCM  --->  |  reader task -> bounded queue -> consumer task   |
        |  <--- JSON: block results,    |                 (50 chunks)      100 ms blocks   |
        |       backpressure, overload, |                                  simulated wait  |
        |       done                    +--------------------------------------------------+
                                        +--------------------------------------------------+
 Client B (880 Hz tone)                 |  Session s2                                      |
        |  WebSocket, binary PCM  --->  |  reader task -> bounded queue -> consumer task   |
        |  <--- JSON                    |                                                  |
                                        +--------------------------------------------------+
```

Each connection is one session. A session owns its socket, its queue, its block buffer, its consumer task, and its counters. Sessions share nothing except the event loop.

| Part | File | What it does |
| --- | --- | --- |
| WebSocket layer | `scripts/ws_protocol.py` | Handshake, text and binary messages, ping and pong, close codes (RFC 6455). Standard library only. |
| Server | `scripts/stream_server.py` | Sessions, queues, consumers, backpressure, overload, end of stream, cleanup. |
| Clients and scenarios | `scripts/stream_clients.py` | Generates tones, streams them, checks every result, runs the scenarios below. |

**Reused from Day 1** (`scripts/stream_simulator.py`): the audio sizes and unit conversions, and `BlockBuffer`, which collects 20 ms chunks into 100 ms blocks and returns the remainder at the end. The Day 1 threads and unlimited queue are not reused; the server uses asyncio tasks and a bounded queue per session.

## Audio and messages

Audio is 16 kHz, mono, signed 16-bit little-endian PCM. A chunk is 20 ms: 320 samples, 640 bytes. A block is 100 ms: 5 chunks.

| Direction | Message | Meaning |
| --- | --- | --- |
| Client to server | `{"type": "start", "sample_rate_hz": 16000, "channels": 1, "sample_format": "s16le", "chunk_ms": 20}` | Must come first. Any other format is refused. An optional `simulated_delay_ms` sets this session's wait per block. |
| Server to client | `{"type": "ready", "session_id": ...}` | The session is open. Also gives the queue limit and the lag limit. |
| Client to server | binary, 640 bytes | One chunk. Only the last chunk of a stream may be shorter. |
| Server to client | `{"type": "block", ...}` | One block was processed: its number, size, SHA-256 hash, processing time, RTF, queue length, backlog, latency, and lag. |
| Server to client | `{"type": "backpressure", "state": "on" or "off"}` | The session's queue is full, or has room again. |
| Server to client | `{"type": "overload", "lag_ms": ..., "max_lag_ms": ...}` | The session is too far behind. No more audio is accepted. |
| Client to server | `{"type": "end"}` | End of the stream. |
| Server to client | `{"type": "done", ...}` | Final summary: samples accepted and processed, blocks, the hash of all processed audio, queue and timing figures. |
| Server to client | `{"type": "error", ...}` | The session was refused or broke a rule. |

Close codes: 1000 for a completed stream, 1013 ("try again later") for an overloaded session or a full server, 1008 or 1003 for invalid input, 1011 for a fault inside the server.

## Backpressure and overload

No audio is dropped silently. There are two steps.

**Step 1, backpressure.** Each session's queue holds at most 50 chunks, which is one second of audio. When a chunk arrives and the queue is full, the server:

1. sends `backpressure: on`,
2. stops reading that client's socket until the queue has room,
3. sends `backpressure: off` when the queue is half empty.

A client that obeys the message pauses and keeps its unsent audio. A client that ignores it is slowed anyway, because the connection stops taking its data. Either way every chunk is eventually queued and processed. The cost is delay, which moves from the server to the client.

**Step 2, overload.** Waiting forever is no use for live speech. The server measures each session's **lag**: how far the processed audio is behind a live source that started with the first chunk. When the lag passes the limit (2 seconds by default), the server:

1. sends `overload` with the measured lag,
2. accepts no more audio from that session,
3. still processes every chunk it had already accepted,
4. sends `done` with the exact number of samples accepted and processed,
5. closes with code 1013.

The client therefore knows exactly where the server stopped and which audio was never taken. The lag limit can be turned off, which leaves backpressure alone.

A server that already has its maximum number of sessions (8 by default) refuses a new connection with an `error` message and code 1013.

## End of stream, disconnection, cleanup

- **End of stream.** After `end`, the consumer finishes the queue, processes what is left in the block buffer as a final shorter block, and the server sends `done` and closes with 1000.
- **Disconnection.** If a client vanishes without `end`, its consumer is stopped. Audio it had sent that was not yet processed is discarded, and the session summary in the server log records how many samples that was. The client cannot be told, because it is gone.
- **Cleanup.** However a session ends, its tasks are cancelled and collected, it is removed from the server's list of open sessions, and one summary line is logged.
- **Faults.** If processing raises an error, only that session ends, with code 1011.

## Run it

Both commands run from the repository root and need Python 3.10 or newer, nothing else.

Run all scenarios with a server started for each one (about one minute):

```bash
python scripts/stream_clients.py --scenario all --json outputs/streaming_day2/results.json
```

Scenarios: `normal`, `overload-wait`, `overload-reject`, `isolation`, `disconnect`.

Or start a server and connect to it from another terminal:

```bash
python scripts/stream_server.py --port 8765 --delay-ms 50
```

```bash
python scripts/stream_clients.py --connect 127.0.0.1:8765 --scenario normal
```

Server options: `--delay-ms` (wait per block), `--queue-chunks` (queue limit), `--max-lag-ms` (0 turns the limit off), `--max-sessions`. The server listens on this machine only unless `--host` says otherwise. It has no encryption and no login, so it should not be exposed to a network.

Run the tests:

```bash
python -m unittest tests.test_ws_protocol tests.test_stream_server -v
```

## Results

**Audio.** Two generated sine tones, so that one session's audio cannot be mistaken for the other's. Client A: 440 Hz, 10.07 seconds, 161,120 samples. Client B: 880 Hz, 9.53 seconds, 152,480 samples. Neither length ends on a chunk or block boundary: A ends with a 70 ms block and B with a 30 ms block.

**Setup.** Both clients run at the same time against one server, sending 20 ms chunks in real time. Queue limit 50 chunks. A laptop (AMD Ryzen 7 3700U), Python 3.14, Linux. Every scenario was run three times; the table shows the first run. The runs agreed to within a few milliseconds, except where noted.

**Latency** here is measured by the client: from the moment the last chunk of a block was due to be sent, to the moment the block's result arrived. It includes any time the client spent waiting to send.

### Normal and overloaded conditions

Both clients use the same delay in each column. Where the two clients differ, both values are given as A and B.

| Measure | Normal: 50 ms per block | Overloaded, backpressure only: 150 ms, no lag limit | Overloaded, 2 s lag limit: 150 ms |
| --- | --- | --- | --- |
| Outcome | Completed, code 1000 | Completed, code 1000 | Rejected as overloaded, code 1013 |
| RTF, full blocks | 0.51 | 1.51 | 1.51 |
| Audio sent by client | All | All | 4.64 s of 10.07 s (A) and of 9.53 s (B) |
| Audio accepted by server | All | All | 4.64 s |
| Audio processed by server | All | All | 4.64 s, all that was accepted |
| Blocks, and last block | 101, 70 ms (A); 96, 30 ms (B) | Same | 47, 40 ms |
| Processed audio identical to sent audio | Yes | Yes | Yes, for the accepted part |
| Latency, mean | 54 ms | 2,717 ms (A), 2,590 ms (B) | 1,334 ms |
| Latency, 95th percentile | 54 ms | 5,020 ms (A), 4,764 ms (B) | 2,409 ms |
| Latency, maximum | 55 ms (A), 66 ms (B) | 5,295 ms (A), 5,080 ms (B) | 2,572 ms |
| Latency of first and last block | 55 and 53 ms (A) | 155 and 5,295 ms (A) | 154 and 2,572 ms |
| Latency inside the server, maximum | 52 ms (A), 62 ms (B) | 1,663 ms | 1,663 ms |
| Queue, maximum | 2 chunks | 50 chunks, the limit | 50 chunks, the limit |
| Backpressure, times and total | Never | 6 times, 11.6 s (A) and 10.8 s (B) | 3 times, 3.5 s |
| A chunk was sent late by, maximum | 3 ms | 3,756 ms | 1,042 ms |
| Lag, maximum | 41 ms (A), 54 ms (B) | 5,283 ms (A), 5,069 ms (B) | 2,550 ms |
| Overload notice | None | None | At 5.83 s, lag 2,028 ms |
| Time to finish | 10.1 s (A), 9.6 s (B) | 15.4 s (A), 14.6 s (B) | 7.2 s |
| Accepted audio discarded | None | None | None |
| Sessions left open | 0 | 0 | 0 |

In the third run of the lag-limit scenario, both clients had sent 4.94 s when the notice arrived and the server had accepted 4.82 s. The 0.12 s in between was sent but never accepted; the `done` message told each client so. The amount depends on where the client is in a backpressure pause when the limit is reached.

### Isolation: a fast and a slow session at the same time

Client A at 50 ms per block and client B at 150 ms per block, on the same server.

| Measure | A, 50 ms | B, 150 ms |
| --- | --- | --- |
| Outcome | Completed, code 1000 | Rejected as overloaded at 5.83 s, code 1013 |
| Audio processed | 10.07 s, all of it | 4.64 s, all that was accepted |
| Processed audio identical to sent audio | Yes | Yes, for the accepted part |
| Latency, mean and maximum | 53 ms and 55 ms | 1,333 ms and 2,568 ms |
| Queue, maximum | 2 chunks | 50 chunks |
| Backpressure | Never | 3 times, 3.5 s |

A's figures are within a millisecond or two of the normal scenario.

### Disconnection

Both clients at 50 ms per block. Client B drops its connection after 3 seconds without warning.

| Measure | A | B |
| --- | --- | --- |
| Outcome | Completed, code 1000 | Disconnected; the server saw code 1006 |
| Audio sent | 10.07 s | 3.00 s |
| Audio accepted and processed | 10.07 s and 10.07 s | 3.00 s and 2.90 s |
| Accepted audio discarded | None | 0.10 s, the block being processed when the client left |
| Latency, mean and maximum | 53 ms and 56 ms | 54 ms and 56 ms, until it left |
| Sessions left open | 0 | 0 |

## What the results show

- **At 50 ms per block, two sessions run as one did on Day 1.** RTF 0.5, about 54 ms from audio to result, at most 2 chunks waiting, no backpressure.
- **The queue limit holds.** At 150 ms per block the queue reached 50 chunks and never passed it. On Day 1 the same load built a buffer that only stopped growing when the audio ended.
- **Backpressure moves the delay; it does not remove it.** With no lag limit, delay inside the server stopped at about 1.7 seconds: one second of queue at RTF 1.5, plus one block. The rest waited at the client, which sent chunks up to 3.8 seconds late. The last result still arrived 5.3 seconds behind, about the same as an unlimited buffer would give for 10 seconds of audio at RTF 1.5.
- **The lag limit turns a growing delay into a clear refusal.** Each block at RTF 1.5 adds 50 ms of lag, so 2 seconds is reached after about 40 blocks. The notice came at 5.83 seconds. The server then finished the audio it held and closed at 7.2 seconds, instead of running to 15.4.
- **Nothing was dropped silently.** In every completed or rejected session, processed samples equal accepted samples, each block's hash matched the client's own audio, and the hash of all processed audio matched. Audio that was not accepted was reported as not accepted.
- **Sessions are isolated.** A fast session next to an overloaded one, or next to one that vanished, had the same latency as with a well-behaved neighbour, and received only its own audio.
- **Sessions are cleaned up.** After every scenario the server had no open sessions.
- **A short final block can wait briefly.** B's last, 30 ms block arrived while the block before it was still being processed, so it took about 10 ms longer (66 ms).

## Limitations

- **A wait is not a model.** The delay is constant and uses no processor time, so sessions do not compete. A real model on one GPU or CPU makes sessions slow each other down, which is exactly what this simulation cannot show. The isolation result means the server code keeps sessions apart; it says nothing about shared model capacity.
- **The delay ignores block length.** A final 30 ms block takes the same 50 ms as a full block.
- **The WebSocket layer is home-made.** It was written so that the project needs no extra packages. It has no encryption, no compression, and no protection against hostile clients beyond size limits. A real service should use a maintained library.
- **One process, one machine.** Client and server share a laptop and a loopback connection, so there is no network delay, loss, or jitter.
- **Two clients, ten seconds, three runs.** The maximum of 8 sessions was only tested for correctness, not for timing.
- **The lag rule is simple.** A real system could instead process larger blocks, skip silence, or lower quality before refusing a caller. None of that is modelled.
- **After a refusal the client just stops.** It does not reconnect or resend the audio that was not accepted.
- **A vanished client loses its unprocessed audio.** That is recorded on the server but cannot be reported to the client.
- **No recognition.** There is no speech model, no partial transcripts, no voice detection, and no user interface.

## Tests

55 tests, using generated tones and local connections only. They take about 15 seconds, because some run in real time.

`tests/test_ws_protocol.py`, 19 tests:

- **Frames:** the examples from RFC 6455 (handshake key, masked and unmasked "Hello"), every length form, masking, and rejection of invalid frames.
- **Connections:** text and binary both ways, a 70,000 byte message, fragmented messages, ping and pong, close codes and reasons, a dropped connection, invalid text, and a refused handshake.

`tests/test_stream_server.py`, 36 tests:

- **End of stream:** every sample processed once and in order, a partial final block, audio shorter than one chunk, an empty stream, and removal of the session.
- **Session isolation:** two and six clients at once each get back only their own audio; a slow session does not hold up a fast one; each session uses its own delay.
- **Audio integrity:** the hash of every block and of the whole stream is compared with the client's own audio in all of these tests.
- **Queue growth and backpressure:** the queue never passes its limit, with a client that obeys backpressure and with one that ignores it; "on" and "off" alternate; a fast consumer never signals.
- **Overload:** a session past the lag limit is told, finishes its accepted audio, reports exact counts, and closes with 1013; no limit means no refusal; a full server refuses new sessions and recovers.
- **Latency:** a consumer that keeps up has low, steady latency; a slow one shows a growing queue, lag, and latency. Loose bounds, because a busy machine changes the timing.
- **Disconnection:** a client that vanishes is cleaned up and its lost audio is recorded, also during backpressure; another session is not disturbed; stopping the server ends open sessions.
- **Invalid input:** a missing or wrong start message, other audio formats, badly sized chunks, unknown messages, and a client that never starts each end that session only.
- **Faults:** an error during processing ends only the session it happened in.

## Files

- Tracked: `scripts/ws_protocol.py`, `scripts/stream_server.py`, `scripts/stream_clients.py`, `tests/test_ws_protocol.py`, `tests/test_stream_server.py`.
- Local only, in `outputs/streaming_day2/`: the full results of the three runs.
