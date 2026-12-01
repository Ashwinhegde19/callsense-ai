"""Generate synthetic Hinglish money conversations with labels (DATASET_SPEC.md).

Usage: python generate.py --n 50 --seed 1 --out ../runs/pilot
Writes conversations.jsonl (one conversation per line) and conversations.md (for reading).
"""

from __future__ import annotations

import argparse
import hashlib
import importlib
import json
import pkgutil
import random
from collections import Counter
from pathlib import Path

import dsl
import templates

# DATASET_SPEC.md §2 weights.
SCENARIO_WEIGHTS = {
    "emi_reminder": 10, "credit_card": 8, "personal_loan": 5, "loan_app_recovery": 5, "insurance": 5,
    "upi_refund": 8, "bank_atm": 5, "kyc_scam": 5, "gold_loan": 3, "microfinance_chit": 3, "salary_pf_tax": 3,
    "vegetables_kirana": 6, "auto_taxi": 5, "food_ecommerce": 4, "rent_deposit": 4, "domestic_wages": 3,
    "recharge_bills": 4, "fees_school_hospital": 4, "real_estate_vehicle": 3, "shagun_wedding": 2,
    "mandi_farmer": 3, "gold_price": 1, "udhaar_supplier": 1,
}
# DATASET_SPEC.md §4 rates (read-back and repeat are inserted by the builder after a key amount).
PHENOMENA = {"correction": 0.15, "readback": 0.30, "repeat": 0.15}
SPLIT_SHARES = (("test", 0.2), ("dev", 0.1))


def load_templates(only: list[str] | None = None) -> None:
    for mod in pkgutil.iter_modules(templates.__path__):
        if not only or mod.name in only:
            importlib.import_module(f"templates.{mod.name}")


def split_of(template_id: str) -> str:
    """Fixed split by template id, so a template never crosses splits."""
    x = int(hashlib.sha256(template_id.encode()).hexdigest()[:8], 16) / 0xFFFFFFFF
    acc = 0.0
    for name, share in SPLIT_SHARES:
        acc += share
        if x < acc:
            return name
    return "train"


def generate(n: int, seed: int, cover_all: bool) -> list[dict]:
    rng = random.Random(seed)
    available = {s: w for s, w in SCENARIO_WEIGHTS.items() if dsl.TEMPLATES.get(s)}
    missing = sorted(set(SCENARIO_WEIGHTS) - set(available))
    if missing:
        print("scenarios without templates:", ", ".join(missing))
    plan = []
    if cover_all:  # pilot: every template at least once, the rest by weight
        plan = [(s, t) for s in available for t in dsl.TEMPLATES[s]]
        rng.shuffle(plan)
    while len(plan) < n:
        s = rng.choices(list(available), list(available.values()))[0]
        plan.append((s, rng.choice(dsl.TEMPLATES[s])))
    out = []
    for i, (scenario, t) in enumerate(plan[:n]):
        year = rng.randint(*t["years"])
        phen = {k: rng.random() < p for k, p in PHENOMENA.items()}
        c = dsl.Conv(f"conv_{seed}_{i:05d}", scenario, t["id"], t["roles"], year,
                     random.Random(rng.random()), phen, t["personas"])
        t["fn"](c)
        r = c.result()
        r["split"] = split_of(t["id"])
        r["phenomena_planned_not_placed"] = [k for k, v in c.pending.items() if v]
        out.append(r)
    return out


def to_markdown(convs: list[dict]) -> str:
    lines = []
    for c in convs:
        sp = ", ".join(f"{r}: {p['name']} ({p['gender']}, {p['age']}, {p['area']}, {p['region']}, en={p['english']})"
                       for r, p in c["speakers"].items())
        lines += [f"## {c['id']} · {c['scenario']} · {c['template']} · {c['year']} · {c['split']}",
                  f"*{sp}*  ", f"phenomena: {', '.join(c['phenomena']) or 'none'}; final: {c['final_amount']}", ""]
        for t in c["turns"]:
            lines.append(f"- **{t['speaker']}**: {t['text']}")
        lines.append("")
        lines.append("| turn | spoken | value | type | role | form |")
        lines.append("|---|---|---|---|---|---|")
        for a in c["amounts"]:
            v = a.get("value_inr", f"{a.get('min_inr')}–{a.get('max_inr')}")
            lines.append(f"| {a['turn']} | {a['spoken_text']} | {v} | {a['type']} | {a['role']} | {a['form']} |")
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=50)
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--out", required=True)
    ap.add_argument("--cover-all", action="store_true", help="use every template at least once")
    ap.add_argument("--modules", help="comma-separated template modules to load (default: all)")
    a = ap.parse_args()
    load_templates(a.modules.split(",") if a.modules else None)
    convs = generate(a.n, a.seed, a.cover_all)
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with open(out / "conversations.jsonl", "w") as f:
        for c in convs:
            f.write(json.dumps(c, ensure_ascii=False) + "\n")
    (out / "conversations.md").write_text(to_markdown(convs))
    forms = Counter(a["form"] for c in convs for a in c["amounts"])
    print(f"{len(convs)} conversations, {sum(forms.values())} amount mentions -> {out}")
    print("forms:", dict(forms.most_common()))


if __name__ == "__main__":
    main()
