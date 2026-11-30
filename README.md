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

## Run tests

```bash
python -m unittest discover -s tests -v
```

Tests generate audio in temporary directories. No example recordings or external datasets are needed.

Two tests cross-check the WER and CER scorer against the `jiwer` library. They are skipped when `jiwer` is not installed. To run them:

```bash
pip install jiwer
```

## Data handling

Keep local recordings, dataset manifests, model weights, credentials, and generated artifacts outside version control. Only publish audio or annotations when licensing and consent allow it.

## Status

Audio inspection and transcript scoring are available. First results on synthetic clips are in [docs/results_synthetic_batch1.md](docs/results_synthetic_batch1.md); they are preliminary. No benchmark on real speech has been run, and streaming is not implemented yet.
