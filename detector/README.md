# How the detector works

| Step | What happens | File |
|---|---|---|
| 1. Clean | Tidy names, dates and times; sort by time | `links.py` |
| 2. Link | Join applications with the same phone, SIM or account. Also give points for soft clues: rare bank branch in common, similar name, close birth date, applied close together | `links.py` |
| 3. Group | Propose many possible groups, loose and strict | `links.py` |
| 4. Judge | Measure 32 things about each group (size, speed, how alike the names are, own SIMs or not) and score it with small decision trees | `judge.py` |
| 5. Output | Best non-overlapping groups become rings; every application gets a score | `judge.py` |

**When are two things "the same"?**
- **Phone, SIM, account:** the ID matches exactly. IDs are scrambled, so "almost the same" means nothing.
- **Person:** names at least 80% alike (after ignoring case, initials and spellings like Pooja/Puja) and close birth dates.

**A shared phone alone is never fraud.** Up to 4 different people with their own SIMs and accounts, applying over more than a day, are capped at a low score and never reported as a ring.

**Fairness:** it checks whether names and towns match, never which ones they are.

## Commands

```bash
python -m detector.ringview --input testcases/applications.csv --output report/ringview.html
python -m detector.live          # real-time test
python -m pytest detector -q     # tests (needs pytest)

# these also need: pip install scikit-learn==1.10.0
python -m detector.train         # rebuild models/judge.json
python -m detector.evaluate      # official score on every kind of data
python -m detector.holdout       # hide one attack at a time
```
