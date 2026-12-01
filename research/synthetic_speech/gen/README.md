# Conversation generator (text + labels)

Builds synthetic Hinglish money conversations from `../DATASET_SPEC.md`. Labels are produced while
the text is rendered, so they match it by construction; the checks below verify that.

| File | What it does |
|---|---|
| `verbalise.py` | rupee value → spoken words in each form (हिंदी, बारह सौ, डेढ़/ढाई/सवा/साढ़े/पौने, English, "one point five lakh", पेटी/खोखा, "fifteen k", ranges, digits) |
| `dsl.py` | template markup, personas (gender, age, area, region, English level), honorifics, fillers, auto-inserted correction / read-back / repeat request |
| `templates/` | 45 templates over all 23 scenarios (`examples.py`, `finance_a.py`, `finance_b.py`, `everyday_c.py`, `everyday_d.py`) |
| `generate.py` | samples scenario by weight, year, personas, phenomena; fixed split by template id (≈20% test, 10% dev) |
| `label_check.py` | gate 1: every label read back from its own words; also counts what the project scorer misses on whole turns |
| `blind_compare.py` | gate 2: labels vs an extraction made by another model from the text alone |
| `stats.py` | shares of forms, phenomena, English words by role, scenarios, splits, years vs targets |
| `test_verbalise.py` | every form for ~40k values reads back to the same value |

```
python3 generate.py --n 50 --seed 2026 --cover-all --out ../runs/pilot_v0_2
python3 label_check.py ../runs/pilot_v0_2/conversations.jsonl
python3 stats.py ../runs/pilot_v0_2/conversations.jsonl
```

## Pilot results (2026-12-01)

- `runs/pilot_v0_1`: 50 conversations, 326 amount mentions. Gate 1: 0 failures. Gate 2 (blind extraction
  by a different model, text only): 325/326 agree; the one difference is a range the extractor
  listed as two amounts. Fixes made after reading it: bare "बीस किलो" for a price (means 20 kg),
  an awkward read-back line, a range mixing English and Hindi ends.
- `runs/pilot_v0_2`: same seed after those fixes, 50 conversations, 328 mentions, gate 1: 0 failures.
  Not yet read by a person (gate 3).
- `runs/pilot_v0_3`: same seed after a full read of v0_2 by Claude (not a human), 50 conversations, 317 mentions,
  gate 1: 0 failures; gate 2 not rerun. Fixed from that read:
  - address terms ignored the listener's gender ("भैया" to a woman); new `<<m|f>>` markup, `{hon}` in those lines
  - fillers on call openings and before interjections ("uh, Good morning", "हाँ जी जी", "देखिए" to a parent)
  - "yes"/"correct" read-back replies from speakers with almost no English; now weighted by English level
  - old call-centre agents and scammers; "thirty seven k" from an old rural speaker
  - "चौबीस सौ पचासी क्विंटल" (reads as 2485 quintals) → "रुपये/का क्विंटल"
  - a part-payment offer labelled `loan_amount` (loan_app_recovery_01)
  - "plus GST" in an EMI bounce total that did not add GST; GST on jewellery before July 2017
  - double-debit call where the agent said "transaction failed"
  - English words in Devanagari (प्लीज़, फ़ाइनल, चेक, रेट) and "pakka" in Latin
  - amount then date with no pause ("पाँच हज़ार दो सौ पंद्रह तारीख"); a comma now separates them

## Known gaps

- Form mix: plain Hindi numbers are 63% of mentions vs a 30% target. About half of all amounts
  are exact values (₹4,873) that only plain Hindi or English words can express, so the target needs
  either more round amounts in templates or a lower target.
- Rare forms are under target in 50 conversations (lakh decimals 0.6%, slang 0%, digit pairs 0%).
- Distractor numbers appear in 94% of conversations (target 40%) and several amounts in 100% (target 50%).
- The project scorer (`scripts/amount_scoring.py`, unchanged) misses shared-unit ranges and "fifteen k";
  it also merges an amount with a following date ("पाँच हज़ार दो सौ पंद्रह तारीख" → 5215).
- Read-back and repeat lines are phone-style even in face-to-face scenes.
- Few templates per scenario: emi_reminder_02 appears 3 times in 50 with near-identical lines. At 3,000
  conversations each template repeats ~65 times, so more templates are needed before scaling.
