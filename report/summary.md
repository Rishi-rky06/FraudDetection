We find loan applications that look like different people but are run by one cheat.

**Built:** a generator with five attack families and seven kinds of honest lookalikes; a detector that links applications, proposes groups and judges each one; and a ring view that explains every decision in plain words. Sharing a phone alone is never treated as fraud.

**Results on new data (out of 100):** 99 on our own generator, 96 on our second one that imitates other teams, 86 on an outside dataset never used in training. Live, 80% of third ring members are held before payout.

**What fails:** rings sharing only a bank branch, the first member of any ring, and honest people whose old phone was later used by a ring.

**Left out:** graph neural networks and real data. All data is synthetic.

**Tools:** Python, scikit-learn (training only), TravelFraudBench, Claude Code.
