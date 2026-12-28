# Generator: what it assumes, and why

It invents 5,000 loan applications at a time. Some belong to fraud rings, most are honest, and some honest ones look suspicious on purpose. No real person's data is used.

## Attack families (labelled as rings)

| Family | What the ring does | What gives it away |
|---|---|---|
| `shared_account` | Many people and phones, 1 to 7 bank accounts | The account repeats |
| `device_farm` | 1 to 3 phones, new SIMs, names re-spelled or borrowed | The phone repeats, often within minutes |
| `chain` | Each application reuses one thing from the one before | No ID appears more than twice; only the whole chain shows it |
| `slow_drip` | Small pools of phones, SIMs and accounts over weeks | Unrelated people keep mixing the same IDs |
| `ghost` | Shares no phone, SIM or account | Same branch, similar people, steady timing |

Each ring has its own **stealth** from 0 (careless) to 1 (careful). Higher stealth means more accounts and phones, and visits spread over days.

## Honest lookalikes (never labelled)

Family on one phone, couple with one account, second-hand phone, village shop helping customers, the same person applying again, sign-up camp, and an honest person who owned a ring's phone before or after the ring.

## Backed by a public source

| Assumption | Source |
|---|---|
| Rings use many phones and SIMs | Delhi Police case: 11 fraudulent loans, 13 phones and 18 SIMs recovered ([The420](https://the420.in/cyber-fraudsters-use-ai-generated-videos-to-bypass-kyc-take-11-loans-three-arrested/)) |
| Fraud accounts cluster at certain branches (used by `ghost`) | CBI: about 8.5 lakh mule accounts in just over 700 branches ([Upstox](https://upstox.com/news/business-news/latest-updates/over-8-5-lakh-mule-accounts-in-700-bank-branches-used-by-cyber-criminals-cbi/article-176190)) |
| Loans are paid into the borrower's own account; no contacts or call logs | [RBI Digital Lending Directions, 2025](https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12848) |
| Families share phones | Only 63.6% of women own a mobile phone, NFHS-6 ([The News Minute](https://www.thenewsminute.com/news/womens-internet-use-nearly-doubles-but-access-gaps-remain)) |
| Phones change owners | About 20 million used phones traded in India in 2024 ([IDC](https://www.idc.com/resource-center/blog/from-discard-to-demand-the-growing-popularity-of-used-smartphones/)) |
| Village shops help people get loans | 70,000 borrowers through Common Service Centres ([News On AIR](https://www.newsonair.gov.in/csc-crosses-%E2%82%B93000-cr-in-loan-disbursals-since-july-2023-under-digital-india-push)) |
| Unrelated people share a 1 January birthday | UIDAI records 1 January when only the age is known ([Scroll](https://scroll.in/latest/838646/scroll_in)) |
| Unrelated people share one IFSC | Airtel Payments Bank lists a single code, AIRP0000001 ([Razorpay](https://razorpay.com/ifsc-code/airtel-payments-bank/haryana/gurgoan/airtel-payments-branch/AIRP0000001)) |
| About 94% of phones are Android | [StatCounter India](https://gs.statcounter.com/os-market-share/mobile-operating-system/india) |
| Demand rises before 20 October and 8 November 2026 | Dates of Dussehra and Diwali ([Office Holidays](https://www.officeholidays.com/holidays/india/diwali)); the size of the rise is a guess |

Pin codes were checked with the [India Post lookup](https://api.postalpincode.in/pincode/781039). Bank codes are real; branch numbers are invented.

## Our guesses (no public number found)

- Share of applications in rings: 2.5% to 9%. The contest allows 2% to 10%. We found no published Indian rate.
- Share of honest lookalikes: 3% to 24%, and the mix between them.
- Ring sizes (3 to 22), gaps between applications, hours of the day and loan amounts.
- 6% of people with a 1 January birthday, 12% with a payments-bank account, 14% with names from the Muslim name list.
- 30% of honest people type their name with an initial, middle name or odd spelling. Without this, odd names would point straight to rings.

Because these are guesses, the `random` worlds change the shares, stealth, families and dates every time, so a detector cannot rely on any one value.

## Choices to know about

- **Fair by design:** rings and honest people draw names and towns from the same lists, so a detector gains nothing by judging someone's name, community or town.
- **Same person applying twice is labelled honest.** We should confirm this with the organisers.
- **`kit` worlds copy the starter kit's quirk** of a random IFSC on every row, even for the same account, because the hidden data may do the same.

## Two more sources of test data

- **`other_styles.py`** is a second generator that shares no code with the first. It imitates how other teams might build data: other ID formats, random timing, rings of 3 to 150.
- **`outside_data.py`** converts [TravelFraudBench](https://huggingface.co/datasets/bsajja7/travel-fraud-graphs) (Bhavana Sajja, 2026, MIT licence) into our format. We only test on it, never train on it.

## Where it is unrealistic

- Rings never share anything with each other, and a ring never uses two families' tricks at once.
- Every phone and SIM ID is always present and correct. Real ones go missing or reset.
- There is no history: we never see whether a loan was repaid.
