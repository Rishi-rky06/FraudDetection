# How we built our test cases

Made by our own generator: `generator/make_data.py`, preset `final`, seed 2027. It has 5,000 invented applications over 88 days. No real data was used.

Attack family: shared payout account (many people and phones, paid into one account or a few tied-together accounts)
Attack family: device farm (one to three phones, fresh SIMs, names re-spelled or borrowed)
Attack family: chain (each application reuses one phone, SIM or account from the one before, never more than twice)
Attack family: slow drip (small pools of phones, SIMs and accounts, mixed over weeks)
Attack family: ghost (no shared phone, SIM or account; same bank branch, similar people and steady timing)

**Why it is realistic.** In a real Delhi case, one gang took 11 loans using 13 phones and 18 SIMs, so our rings also rotate phones and SIMs.

**Why it is hard but fair.** About one row in four is an honest person who looks suspicious: a family on one phone, a couple with one account, a second-hand phone, a village shop helping customers, the same person applying again, or a sign-up camp. None of these is labelled as fraud. Every ring still leaves evidence: shared IDs join up every ring except the ghosts, and ghosts share one or two bank branches.

**No shortcuts.** Rings and honest people use the same names, towns, typing styles and ID formats. Rows are numbered in time order, so the application id reveals nothing.

Sources and guesses are listed in `generator/ASSUMPTIONS.md`.
