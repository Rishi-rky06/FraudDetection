"""Builds report/memo.pdf and report/deck.pdf from the HTML below, using Edge or Chrome.   python report/source/build.py"""
import csv
import shutil
import subprocess
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPORT = HERE.parent
TEAM = "Team name · TB-___"  # TODO: your team name and ID

HELD = [(r["hidden_family"], *(int(r[k]) for k in ("members_caught", "members", "rings_found", "rings")))
        for r in csv.DictReader(open(REPORT / "holdout.csv", encoding="utf-8"))]
PLAIN = {"shared_account": "Many people, one account", "device_farm": "One phone, many SIMs", "chain": "Chain",
         "slow_drip": "Slow, over weeks", "ghost": "Ghost: no shared ID", "phone_star": "Shared phone",
         "account_star": "Shared account", "sim_star": "Shared SIM", "tight": "Two IDs shared", "pool": "Pools of phones and accounts",
         "path": "Long chain", "respelled": "Names re-spelled only", "branch_burst": "Same branch and pin only",
         "part_hidden": "A third of the ring hidden", "sleeper": "One account, very slow"}
pct = lambda a, b: "%d%%" % round(100 * a / b)

MEMO_CSS = """@page{size:A4;margin:15mm 17mm}body{font:10.3pt/1.42 'Segoe UI',system-ui,sans-serif;color:#191919;margin:0}
h1{font-size:18pt;margin:0 0 2pt}h2{font-size:12pt;margin:11pt 0 3pt}p{margin:0 0 5pt}ul{margin:0 0 5pt;padding-left:15pt}li{margin:1.5pt 0}
table{border-collapse:collapse;width:100%;margin:3pt 0 6pt;font-size:9.4pt}th,td{text-align:left;padding:2.6pt 6pt 2.6pt 0;border-bottom:.6pt solid #ddd;vertical-align:top}
th{color:#555;font-weight:600}.n{text-align:right;padding-right:14pt;font-variant-numeric:tabular-nums}.by{color:#666}a{color:#1757ac;text-decoration:none}h2{break-after:avoid}tr{break-inside:avoid}"""

MEMO = f"""<h1>One Person, Many Phones: assumptions and honest results</h1><p class=by>{TEAM}</p>
<p><b>In short:</b> we find groups of loan applications run by one cheat, without punishing honest people who share a phone.
On an outside dataset it never trained on, the detector scores 86 out of 100. Its main blind spot is rings that leave no trace except a bank branch.</p>
<h2>1. What we assumed</h2>
<table><tr><th>Assumption</th><th>Public source</th></tr>
<tr><td>Rings use many phones and SIMs</td><td>Delhi Police: 11 fraudulent loans, 13 phones and 18 SIMs recovered (<a href="https://the420.in/cyber-fraudsters-use-ai-generated-videos-to-bypass-kyc-take-11-loans-three-arrested/">The420</a>)</td></tr>
<tr><td>Fraud accounts cluster at some branches</td><td>CBI: about 8.5 lakh mule accounts in just over 700 branches (<a href="https://upstox.com/news/business-news/latest-updates/over-8-5-lakh-mule-accounts-in-700-bank-branches-used-by-cyber-criminals-cbi/article-176190">Upstox</a>)</td></tr>
<tr><td>Honest families share phones</td><td>63.6% of women own a mobile phone, NFHS-6 (<a href="https://www.thenewsminute.com/news/womens-internet-use-nearly-doubles-but-access-gaps-remain">The News Minute</a>)</td></tr>
<tr><td>Phones change owners</td><td>About 20 million used phones traded in India in 2024 (<a href="https://www.idc.com/resource-center/blog/from-discard-to-demand-the-growing-popularity-of-used-smartphones/">IDC</a>)</td></tr>
<tr><td>No contacts, call logs or SMS</td><td><a href="https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12848">RBI Digital Lending Directions, 2025</a></td></tr></table>
<p><b>Our guesses:</b> the share of applications in rings (2.5% to 9%), ring sizes, and how often honest people share. We found no published Indian rate
for loan-application rings, so we vary these values in every training world. The full list is in <i>generator/ASSUMPTIONS.md</i>.</p>
<h2>2. Results on new data</h2>
<table><tr><th>Data</th><th class=n>Score</th><th class=n>Members caught*</th><th class=n>Ring precision</th><th class=n>Ring recall</th></tr>
<tr><td>Our generator, hard setting</td><td class=n>99.5</td><td class=n>100%</td><td class=n>100%</td><td class=n>98%</td></tr>
<tr><td>Second generator, imitating other teams</td><td class=n>96.3</td><td class=n>97%</td><td class=n>97%</td><td class=n>95%</td></tr>
<tr><td><b>Outside data: TravelFraudBench</b></td><td class=n>85.7</td><td class=n>91%</td><td class=n>80%</td><td class=n>80%</td></tr></table>
<p>*At the 2% false-alarm line. The first two rows are fresh files, but from generators the detector also trained on. <b>Only the outside row is truly foreign</b>,
and it has just 20 rings, so treat it as a rough figure.</p><p><b>The lesson that changed our design:</b> trained only on our own generator, the detector scored 99 on our data but 79 on the
second generator and 76 on the outside data. Adding the second generator to training raised the outside score to 86. We treat 86 as closer to the truth than 99.</p>
<p><a href="https://huggingface.co/datasets/bsajja7/travel-fraud-graphs">TravelFraudBench</a> (Bhavana Sajja, 2026, MIT licence) is synthetic travel fraud. We treated its devices,
IP addresses and cards as phones, SIMs and accounts. It has no names or times, so only shared IDs could help.</p>
<h2>3. Attacks hidden from training</h2>
<p>We removed one attack family from training, then tested on it. Some families resemble each other, so a hidden one is not always completely new.</p>
<table><tr><th>Hidden attack</th><th class=n>Members caught</th><th class=n>Whole rings found</th><th>Hidden attack</th><th class=n>Members caught</th><th class=n>Whole rings found</th></tr>
{''.join('<tr>' + ''.join(f'<td>{PLAIN[f]}</td><td class=n>{pct(a, b)}</td><td class=n>{pct(c, d)}</td>' for f, a, b, c, d in pair) + '</tr>' for pair in [HELD[i:i + 2] for i in range(0, len(HELD), 2)])}</table>
<p>Where members are caught but whole rings are not (shared SIM, slow rings), we split or merged the ring: the right people were flagged, in the wrong groups.</p>
<h2>4. In real time</h2>
<p>run.py sees the whole file. A live app does not, so we also scored each application using only the earlier ones (two worlds, 69 rings, 548 members).
The 1st member of a ring is never caught, the 2nd is held 42% of the time, the 3rd 80%, and the 5th or later 95%. Overall 74% of members were held before payout,
and 2 of 600 sampled honest people. One decision took about half a second, and 2.9 seconds at worst. Our stated budget is 5 seconds.</p>
<h2>5. Who gets hurt, and what we miss</h2>
<ul><li><b>Honest people held:</b> 0.5% (255 of 47,259) on our hard worlds. Families sharing a phone: 1.3%. Shop customers: 0.7%.</li>
<li><b>Worst case:</b> an honest person whose old phone was later used by a ring. We wrongly held 25 of 38. A held person should be verified, not rejected.</li>
<li><b>Fairness:</b> the detector checks whether names and towns match, never which ones they are. At the 2% line, honest people with names on our Muslim name list were flagged 1.6% of the time and others 2.1%: a small gap, not against them. Real data would need its own check.</li>
<li><b>We miss:</b> rings that share only a branch and pin (53% of members caught when hidden from training), and lone cheats, because we need at least two linked applications.</li>
<li><b>Unrealistic:</b> all training data is synthetic, IDs are never missing, and separate rings never share anything. Real results will be lower.</li></ul>"""

DECK_CSS = """@page{size:13.333in 7.5in;margin:0}*{box-sizing:border-box}body{margin:0;font:25px/1.4 'Segoe UI',system-ui,sans-serif;color:#191919}
section{width:13.333in;height:7.5in;padding:.6in .8in;break-after:page;position:relative;overflow:hidden}section:last-child{break-after:auto}
h1{font-size:60px;line-height:1.08;margin:0 0 18px;letter-spacing:-1px}h2{font-size:42px;line-height:1.18;margin:0 0 36px;max-width:11.6in}
p{margin:0 0 14px}.soft{color:#666}.big{font-size:31px;line-height:1.4}table{border-collapse:collapse;width:100%}th,td{text-align:left;padding:15px 16px 15px 0;border-bottom:1px solid #ddd}
th{color:#666;font-weight:600;font-size:21px}td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}.two{display:grid;grid-template-columns:1fr 1fr;gap:.45in;font-size:23px}
img{width:100%;border:1px solid #ddd;border-radius:8px;display:block}.hit td{background:#eef4fc}.foot{position:absolute;left:.8in;right:.8in;bottom:.4in;color:#666;font-size:16px}
.bar{display:grid;grid-template-columns:3.7in 1fr .9in;align-items:center;gap:14px;margin:0 0 20px;font-size:25px}.bar i{display:block;height:24px;background:#257de0;border-radius:0 4px 4px 0}
.steps{display:grid;grid-template-columns:repeat(5,1fr);gap:.25in}.steps div{border-top:4px solid #257de0;padding-top:14px;font-size:23px}.steps b{display:block;font-size:31px;margin-bottom:6px}
.nums{display:grid;grid-template-columns:repeat(3,1fr);gap:.4in;margin-bottom:.35in}.nums b{display:block;font-size:76px;line-height:1.1}"""


def bars(rows):
    return "".join(f'<div class=bar><span>{n}</span><span><i style="width:{v}%"></i></span><span>{v}%</span></div>' for n, v in rows)


worst = sorted(((PLAIN[f], round(100 * a / b)) for f, a, b, *_ in HELD), key=lambda x: x[1])
DECK = f"""<section style="padding-top:2.1in"><h1>One Person,<br>Many Phones</h1><p class=big>Catch the ring. Clear the family.</p><p class=soft>{TEAM} · Build for Billions, PS-02</p></section>
<section><h2>Each one looks normal. Together, they are one cheat.</h2>
<table><tr><th>Name</th><th>Applied</th><th>Phone</th><th>SIM</th><th>Bank account</th></tr>
<tr><td>Ramesh Kalita</td><td>8:00 am</td><td><b>Phone A</b></td><td>new</td><td>new</td></tr><tr><td>Ramesh Kalitaa</td><td>10:00 am</td><td><b>Phone A</b></td><td>new</td><td>new</td></tr>
<tr><td>R. Kalita</td><td>12:00 pm</td><td><b>Phone A</b></td><td>new</td><td>new</td></tr><tr><td>Rmesh Kalita</td><td>4:00 pm</td><td><b>Phone A</b></td><td>new</td><td>new</td></tr></table>
<p style="margin-top:28px" class=big>Honest borrowers pay for this through higher rates and slower approvals.</p><p class=foot>Rows from the starter kit's sample. All names in this deck are synthetic.</p></section>
<section><h2>A shared phone alone is not fraud</h2><div class=two><div><img src="ring.png"><p style="margin-top:12px"><b>Held:</b> one phone, reused SIMs and accounts, unrelated people.</p></div>
<div><img src="family.png"><p style="margin-top:12px"><b>Cleared:</b> one phone, but everyone has their own SIM and account.</p></div></div></section>
<section><h2>We propose many possible groups, then judge each one</h2><div class=steps><div><b>Clean</b>Names, dates, times</div><div><b>Link</b>Same phone, SIM or account. Plus soft clues: branch, similar name, timing</div>
<div><b>Group</b>Many guesses, loose to strict</div><div><b>Judge</b>32 measurements, small decision trees</div><div><b>Explain</b>Score, ring and reasons in plain words</div></div>
<p class=big style="margin-top:.7in">It runs on plain Python in about 8 seconds for 5,000 applications.<br>It checks whether names and towns match, never which ones they are.</p></section>
<section><h2>Testing outside our own data exposed the real score</h2><table><tr><th>Tested on new data</th><th class=n>Trained on our data only</th><th class=n>Final detector</th></tr>
<tr><td>Our own generator, hard setting</td><td class=n>99</td><td class=n>99</td></tr><tr><td>Data built the way other teams might</td><td class=n>79</td><td class=n>96</td></tr>
<tr class=hit><td><b>Outside dataset, never in any training</b></td><td class=n><b>76</b></td><td class=n><b>86</b></td></tr></table>
<p style="margin-top:28px" class=big>We would have believed 99. The outside data showed us 76, so we fixed the training.</p><p class=foot>Official formula, out of 100. Outside data: TravelFraudBench (Sajja, 2026, MIT licence), synthetic.</p></section>
<section><h2>Hidden from training, branch-only rings still beat us</h2><p class=soft>Ring members caught when that attack was never shown in training</p>{bars(worst[:3])}
<div class=bar><span>The other {len(worst) - 3} attacks</span><span><i style="width:{worst[3][1]}%"></i></span><span>{worst[3][1]}%</span></div>
<p style="margin-top:26px">Other weak spots: an honest person whose old phone was later used by a ring (25 of 38 wrongly held), and lone cheats with no links.</p></section>
<section><h2>Live, most rings are stopped by the third application</h2><div class=nums><div><b>80%</b>of third ring members held before payout</div><div><b>0.3%</b>of honest people held (2 of 600)</div><div><b>0.5 s</b>for a typical decision</div></div>
<p class=big>The first member always gets through: there is nothing to link yet. The second is held 42% of the time.</p><p class=big>A held person gets a verification call, not a rejection.</p>
<p class=foot>Each application scored using only earlier ones. Two synthetic worlds, 69 rings, 548 ring members.</p></section>"""


def pdf(name, css, body):
    page = HERE / (name + ".html")
    page.write_text(f"<!DOCTYPE html><html lang=en><meta charset=utf-8><title>{name}</title><style>{css}</style><body>{body}</body></html>", encoding="utf-8")
    browser = next(p for p in ("C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe", "C:/Program Files/Google/Chrome/Application/chrome.exe",
                               shutil.which("google-chrome") or "", shutil.which("chromium") or "") if p and Path(p).exists())
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as profile:
        subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", "--user-data-dir=" + profile,
                        "--print-to-pdf=" + str(REPORT / (name + ".pdf")), page.as_uri()], check=True, capture_output=True, timeout=60)
    print(name, "%.0f KB" % ((REPORT / (name + ".pdf")).stat().st_size / 1024))


pdf("memo", MEMO_CSS, MEMO)
pdf("deck", DECK_CSS, DECK)
