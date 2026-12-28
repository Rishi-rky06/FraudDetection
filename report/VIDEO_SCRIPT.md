# Video script (about 4 minutes)

Record your screen and speak in your own words. The rules want the working prototype, not slides.

| Time | Show | Say |
|---|---|---|
| 0:00 | `report/ringview.html`, Ring 36 | "These six people look different. They used one phone and kept reusing the same SIMs and accounts. This is one cheat." |
| 0:30 | Click "Family sharing a phone" | "This family also shares one phone. We cleared them. Sharing is not fraud." |
| 1:00 | `testcases/applications.csv` | "This is the input: 5,000 invented applications. The rings are hidden inside." |
| 1:20 | Run `python run.py --input testcases/applications.csv --output scores.csv` | "It takes about 8 seconds, with no internet." |
| 1:45 | Open `scores.csv` | "Each application gets a score, and a ring number if it belongs to one." |
| 2:05 | Ring view, Ring 15 | "This ring shares no phone, SIM or account. We caught it from the bank branch, birth dates and timing." |
| 2:35 | Results table in `report/memo.pdf` | "On our own data we score 99. On outside data we score 86. We believe the 86." |
| 3:10 | Hidden-attack table in the memo | "We hid each attack from training. Rings that share only a branch still beat us about half the time." |
| 3:35 | Ring view | "Live, most rings are stopped by the third application. Anyone held gets a call, not a rejection." |

Before recording, run the commands once and check that Rings 36 and 15 still look like this.
