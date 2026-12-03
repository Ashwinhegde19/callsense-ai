"""Command line for the synthetic speech pipeline.

Run from the repository root with the project's virtual environment:
    .venv/bin/python research/synthetic_speech/run_pipeline.py <command> [options]

Nothing here schedules itself. `daily` refuses to run until a person has reviewed the pilot and
run `enable-daily`, and `enable-daily` refuses while the licence for the intended use is not cleared.
"""

from __future__ import annotations

import argparse
import json
import os
import sys

from . import licensing, manifest, report, variants
from .budget import Budget
from .config import PROVIDERS, Settings
from .localasr import LocalAsr
from .providers import make_provider
from .runner import Halt, Runner
from .store import Store, utc_day, utc_now


def _names(value: str) -> list[str]:
    names = [n for n, c in PROVIDERS.items() if c.enabled] if value == "all" else [n.strip() for n in value.split(",")]
    for name in names:
        if name not in PROVIDERS:
            raise SystemExit(f"unknown provider {name!r}; choose from {sorted(PROVIDERS)} or 'all'")
        if not PROVIDERS[name].enabled:
            raise SystemExit(f"provider {name!r} is disabled: {PROVIDERS[name].disabled_reason}")
    return names


def _runner(settings: Settings, store: Store, name: str, licence: dict, local: bool) -> Runner:
    cfg = PROVIDERS[name]
    provider = make_provider(cfg, os.environ.get(cfg.api_key_env), timeout=settings.request_timeout_s)
    local_asr = LocalAsr(settings.local_asr_model, settings.local_asr_dir) if local and settings.local_asr_enabled else None
    return Runner(settings, store, provider, Budget(store, name, cfg.quota), licence, local_asr)


def _print(obj) -> None:
    print(json.dumps(obj, ensure_ascii=False, indent=1, default=str))


def cmd_check(args, settings, store, licence) -> int:
    out = {"licence": {use: e["status"] for use, e in licence["uses"].items()}, "providers": {}}
    for name in _names(args.provider):
        runner = _runner(settings, store, name, licence, False)
        cfg = PROVIDERS[name]
        entry = {"api_key_env": cfg.api_key_env, "key_present": bool(os.environ.get(cfg.api_key_env)), "price": runner.provider.check_free(),
                 "halt_or_alert": runner.halt_reason(), "requests_today": store.requests_used(name, utc_day())}
        if entry["key_present"]:
            try:
                entry["account"] = runner.provider.account()
            except Exception as error:  # report, do not crash the check
                entry["account_error"] = str(error)[:300]
        out["providers"][name] = entry
    _print(out)
    return 0


def _run(args, settings, store, licence, mode: str) -> int:
    code = 0
    for name in _names(args.provider):
        if mode == "daily" and not store.get(f"daily_enabled:{name}"):
            print(f"{name}: daily generation is not enabled. Review the pilot, then run enable-daily.", file=sys.stderr)
            code = 2
            continue
        runner = _runner(settings, store, name, licence, not args.no_local)
        try:
            summary = runner.run(mode, max_new=args.max_clips, plan_new=mode != "resume")
        except Halt as error:
            print(f"{name}: stopped before any request: {error}", file=sys.stderr)
            code = 2
            continue
        except licensing.NotPermitted as error:
            print(f"{name}: not permitted: {error}", file=sys.stderr)
            code = 2
            continue
        _print({k: summary.get(k) for k in ("run_id", "provider", "mode", "stopped_because", "planned", "queue", "stages", "budget_before",
                                            "budget_after", "requests_this_run", "cost_check")})
        code = code or (0 if summary["stopped_because"] == "finished" or summary["stopped_because"].startswith("budget") else 2)
    _, path = report.write(store, settings, licence)
    manifest.write(store, settings)
    print(f"report: {path}")
    return code


def cmd_review_pilot(args, settings, store, licence) -> int:
    name = args.provider
    runs = [r for r in store.runs(name) if r["mode"] == "pilot" and r["summary"]]
    if not runs:
        raise SystemExit("no finished pilot run for this provider")
    cost = runs[-1]["summary"].get("cost_check") or {}
    if not cost.get("ok"):
        raise SystemExit(f"the last pilot run's cost check did not show zero cost: {cost}")
    if not args.dashboard_zero_confirmed:
        raise SystemExit("confirm the provider's usage dashboard shows zero cost with --dashboard-zero-confirmed")
    store.set(f"pilot_review:{name}", {"reviewer": args.reviewer, "note": args.note, "at": utc_now(), "pilot_run": runs[-1]["run_id"],
                                       "dashboard_zero_confirmed": True})
    print(f"{name}: pilot recorded as reviewed by {args.reviewer}")
    return 0


def cmd_enable_daily(args, settings, store, licence) -> int:
    name = args.provider
    problems = []
    if not store.get(f"pilot_review:{name}"):
        problems.append("the pilot has not been reviewed (review-pilot)")
    status = licensing.status(licence, settings.intended_use)
    if status != "cleared":
        problems.append(f"licence for '{settings.intended_use}' is {status}: {licence['uses'].get(settings.intended_use, {}).get('basis', 'no record')}")
    runner = _runner(settings, store, name, licence, False)
    if runner.halt_reason():
        problems.append(runner.halt_reason())
    if problems:
        print("Not enabled:\n- " + "\n- ".join(problems), file=sys.stderr)
        return 2
    store.set(f"daily_enabled:{name}", {"at": utc_now(), "by": args.reviewer})
    print(f"{name}: daily generation enabled. No schedule is installed by this command.")
    return 0


def cmd_status(args, settings, store, licence) -> int:
    data = report.build(store, settings, licence)
    _print({"day": data["day_utc"], "providers": data["providers"], "samples": data["samples"]})
    return 0


def cmd_report(args, settings, store, licence) -> int:
    _, path = report.write(store, settings, licence, args.day)
    print(path)
    return 0


def cmd_manifest(args, settings, store, licence) -> int:
    _print(manifest.write(store, settings))
    return 0


def cmd_variants(args, settings, store, licence) -> int:
    made = 0
    for sample in store.samples(stages=("complete",)):
        if sample["qc_status"] == "pass":
            made += len(variants.make(sample, settings, store))
    print(f"variants added: {made}")
    return 0


def cmd_rescore(args, settings, store, licence) -> int:
    """Re-run quality control on clips that already have both transcripts. No requests are made."""
    from . import qc

    changed = 0
    for sample in store.samples(stages=("scored", "complete")):
        metrics, reasons, status = qc.evaluate(sample, settings, (sample.get("metrics") or {}).get("audio"))
        new = "quarantined" if reasons else "pass"
        if new != sample["qc_status"] or reasons != sample["quarantine_reasons"]:
            changed += 1
            print(f"{sample['sample_id']}: {sample['qc_status']} {sample['quarantine_reasons']} -> {new} {reasons}")
        store.update_sample(sample["sample_id"], metrics=metrics, quarantine_reasons=reasons, qc_status=new, verification_status=status)
        if new == "pass" and sample["stage"] == "complete":
            variants.make(store.sample(sample["sample_id"]), settings, store)
        if new == "quarantined":
            for variant in store.variants(sample["sample_id"]):  # a quarantined clip keeps no variants in the dataset
                store.db.execute("DELETE FROM variants WHERE variant_id = ?", (variant["variant_id"],))
    print(f"rescored; changed {changed}")
    manifest.write(store, settings)
    report.write(store, settings, licence)
    return 0


def cmd_requeue(args, settings, store, licence) -> int:
    for name in _names(args.provider):
        print(name, "requeued", _runner(settings, store, name, licence, False).requeue_failed())
    return 0


def cmd_clear(args, settings, store, licence) -> int:
    for key in (f"halt:{args.provider}", f"cost_alert:{args.provider}"):
        if store.get(key) is not None:
            print("cleared", key, "was:", store.get(key), "| note:", args.note)
            store.delete(key)
    return 0


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="synthetic-speech-pipeline", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--config", help="JSON file of setting overrides")
    p.add_argument("--data-root", help="folder for audio and the progress database (default: <repo>/data)")
    sub = p.add_subparsers(dest="command", required=True)

    def add(name, fn, help, provider=True, default="openrouter"):
        s = sub.add_parser(name, help=help)
        s.set_defaults(fn=fn)
        if provider:
            s.add_argument("--provider", default=default, help="openrouter, vercel, a comma list, or 'all'")
        return s

    add("check", cmd_check, "licence, key, catalogue price and account for each provider (no inference requests)", default="all")
    for name, mode, help in (("pilot", "pilot", "small pilot (at most 20 clips in total)"), ("daily", "daily", "daily generation (needs enable-daily)"),
                             ("resume", "resume", "finish unfinished samples without planning new ones")):
        s = add(name, lambda a, st, S, L, m=mode: _run(a, st, S, L, m), help)
        s.add_argument("--max-clips", type=int, help="plan at most this many new clips")
        s.add_argument("--no-local", action="store_true", help="skip the local Whisper cross-check")
    s = add("review-pilot", cmd_review_pilot, "record that a person reviewed the pilot and saw zero cost on the dashboard")
    s.add_argument("--reviewer", required=True)
    s.add_argument("--note", default="")
    s.add_argument("--dashboard-zero-confirmed", action="store_true")
    s = add("enable-daily", cmd_enable_daily, "allow `daily` for a provider (does not install a schedule)")
    s.add_argument("--reviewer", required=True)
    add("status", cmd_status, "counters, halts and sample stages", provider=False)
    s = add("report", cmd_report, "write the daily summary report", provider=False)
    s.add_argument("--day", help="UTC day, YYYY-MM-DD")
    add("manifest", cmd_manifest, "rebuild the manifest and quarantine list", provider=False)
    add("variants", cmd_variants, "make missing telephone, noise and compression variants", provider=False)
    add("rescore", cmd_rescore, "re-run quality control on scored clips (no requests)", provider=False)
    add("requeue-failed", cmd_requeue, "give failed samples another go", default="all")
    s = add("clear-halt", cmd_clear, "clear a halt or cost alert after a person has looked at it", default="openrouter")
    s.add_argument("--note", required=True)
    return p


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    settings = Settings.load(args.config, data_root=args.data_root)
    licence = licensing.load()
    store = Store(settings.db_path)
    try:
        return args.fn(args, settings, store, licence)
    finally:
        store.close()


if __name__ == "__main__":
    sys.exit(main())
