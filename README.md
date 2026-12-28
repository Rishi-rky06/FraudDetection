# Team name · PS-02 One Person, Many Phones

Team ID: TB-___

Finds groups of loan applications run by one cheat, and clears honest people who only share a phone.

## How to run

```bash
pip install -r requirements.txt        # nothing to install: plain Python 3.11
python run.py --input applications.csv --output scores.csv
```

About 8 seconds for 5,000 applications.

## Results on new data

| Data | Score out of 100 |
|---|---|
| Our generator, hard setting | 99.5 |
| Second generator, imitating other teams | 96.3 |
| **Outside dataset, never used in training** | **85.7** |

The first two are fresh files from generators the detector also trained on. Trust the last row most.

What it misses is in `report/memo.pdf`.

## What is where

| Path | What |
|---|---|
| `detector/` | The detector. Start with `detector/README.md` |
| `generator/` | Makes the data. `ASSUMPTIONS.md` lists sources and guesses |
| `report/ringview.html` | The analyst's ring view. Open it in a browser |
| `report/` | Memo, deck, summary, held-out results |
| `testcases/` | Our 5,000-row test set |
| `data/` | Training and test data. `EXAMPLES.md` shows one of each story |

## Data, models and tools used

- All our data is invented by our generators. No real person's data is used.
- [TravelFraudBench](https://huggingface.co/datasets/bsajja7/travel-fraud-graphs) by Bhavana Sajja (2026), MIT licence: used only for testing. A converted sample is in `data/outside_travel`.
- scikit-learn (BSD licence): used to train, not needed to run.
- Built with help from Claude Code.
