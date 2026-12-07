# CallSense AI

CallSense AI is an experimental speech recognition and inference engineering project focused on Hindi-English conversations.

The repository will grow through reproducible work on audio processing, ASR evaluation, streaming inference, and performance measurements. Results will be published with methods and limitations.

## Requirements

- Python 3.10 or newer

## Inspect a WAV file

Run:

```bash
python scripts/inspect_audio.py path/to/recording.wav
```

The inspector reports the sample rate, number of channels, frame count, sample width, duration, and peak amplitude of a 16-bit PCM WAV recording.

`peak_amplitude` is the largest absolute sample value across all channels, normalized to the range 0.0 to 1.0. Audio is read in chunks, so large files do not need to fit in memory.

Only 16-bit PCM is supported. Files with another sample width are rejected with an error.

## Score transcripts

Two scorers compare a model's transcript with a reference. Both use the standard library only, and their rules are defined in [docs/evaluation_protocol.md](docs/evaluation_protocol.md).

- `scripts/amount_scoring.py` reads the numbers in a transcript and reports the exact amount match rate, strict and lenient.
- `scripts/text_scoring.py` reports word error rate and character error rate, raw and normalized, with substitutions, deletions, and insertions, per clip and per corpus.
- `scripts/error_analysis.py` labels each word error by cause, for example the same word written in the other script.

The `benchmarks/` folder holds the scripts that ran speech recognition systems on the development clips and scored them. They need local audio, a local manifest, and in one case an API key, none of which are in this repository.

## Simulate streaming

```bash
python scripts/stream_simulator.py path/to/recording.wav --delay-ms 150
```

The simulator emits a 16 kHz mono 16-bit WAV file as 20 ms chunks in real time, collects them into 100 ms blocks in a separate consumer thread, and waits a fixed time per block in place of a speech model. It logs processing time, real-time factor, buffer occupancy, backlog, and latency for every block. No model, server, or user interface is involved. First results are in [docs/streaming_simulator.md](docs/streaming_simulator.md).

## Run the streaming server

```bash
python scripts/stream_clients.py --scenario all
```

This starts a local WebSocket server and streams two generated tones to it from two clients at the same time, under normal and overloaded conditions. Each client is its own session with a bounded queue and its own consumer. A full queue makes the server signal backpressure and stop reading that client; a session that falls too far behind is told so and closed, with an exact count of the audio that was accepted. No audio is dropped silently. To run the server on its own:

```bash
python scripts/stream_server.py --port 8765 --delay-ms 50
```

The server uses a fixed wait in place of a speech model, needs only the standard library, and listens on this machine only. The design, the message format, and results are in [docs/streaming_server.md](docs/streaming_server.md).

## Run tests

```bash
python -m unittest discover -s tests -v
```

Tests generate audio in temporary directories. No example recordings or external datasets are needed. Some streaming tests run in real time, so the whole suite takes about 20 seconds.

Two tests cross-check the WER and CER scorer against the `jiwer` library. They are skipped when `jiwer` is not installed. To run them:

```bash
pip install jiwer
```

## Data handling

Keep local recordings, dataset manifests, model weights, credentials, and generated artifacts outside version control. Only publish audio or annotations when licensing and consent allow it.

## Status

End of Week 1, 2026-12-01. The evaluation setup is in place and a first baseline exists. Everything is preliminary.

- **Summary:** [docs/baseline_week1.md](docs/baseline_week1.md) gives the baseline results, their limits, and the state of the manifests.
- **Rules:** [docs/evaluation_protocol.md](docs/evaluation_protocol.md) defines the manifests, transcript normalization, scoring, dataset selection, and the final test.
- **Results:** amount accuracy on synthetic speech in [docs/results_synthetic_batch1.md](docs/results_synthetic_batch1.md); WER and CER on real speech in [docs/results_real_speech_benchmark1.md](docs/results_real_speech_benchmark1.md) and [docs/results_real_speech_benchmark2.md](docs/results_real_speech_benchmark2.md).
- **Not done yet:** no real speech with monetary amounts has been scored, so the project's hypothesis is untested. No result is official, because no clip has been checked by two listeners.
- **Final test:** its sources are reserved and unopened. It is not locked.
- **Streaming:** Week 2 so far has a streaming simulator ([docs/streaming_simulator.md](docs/streaming_simulator.md)) and a local WebSocket server with separate sessions, backpressure, and overload handling ([docs/streaming_server.md](docs/streaming_server.md)). Both use a fixed wait in place of a model. No speech model is connected yet.
