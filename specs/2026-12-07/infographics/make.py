"""Render the two LinkedIn infographics (1080x1350). Figures are from the published articles.
    python3 specs/2026-12-07/infographics/make.py
"""
import os
from playwright.sync_api import sync_playwright

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CSS = """*{margin:0;box-sizing:border-box}body{width:1080px;height:1350px;font-family:Inter,sans-serif;color:#0f172a;background:#fff;padding:44px 64px;position:relative;overflow:hidden}
h1{font-size:52px;line-height:1.1;letter-spacing:-1px;text-align:center}.sub{font-size:26px;color:#475569;text-align:center;margin-top:12px;line-height:1.35}
.two{display:flex;gap:32px;margin-top:24px}.card{flex:1;border-radius:24px;padding:20px 24px;text-align:center;color:#fff;background:#1d4ed8}
.card.a{background:#b45309}.card .t{font-size:28px;font-weight:700}.card .big{font-size:76px;font-weight:800;margin:4px 0}.card .d{font-size:25px;line-height:1.4}
h2{font-size:32px;margin-top:26px;text-align:center}
table{width:100%;border-collapse:collapse;margin-top:14px;font-size:30px}td,th{padding:11px 14px;border-bottom:2px solid #e2e8f0;text-align:right}th{font-size:23px;color:#64748b}td:first-child,th:first-child{text-align:left}td b{color:#1d4ed8}
.note{margin-top:22px;background:#f1f5f9;border-radius:18px;padding:18px 24px;font-size:25px;line-height:1.45;color:#334155}
.foot{position:absolute;left:64px;right:64px;bottom:30px;font-size:22px;color:#64748b;text-align:center}"""

GROWTH = """<h1>Did countries that got richer<br>get happier?</h1>
<p class="sub">138 countries, 2009&ndash;2011 compared with 2023&ndash;2025</p>
<div class="two"><div class="card"><div class="t">Fastest-growing quarter</div><div class="big">+0.96</div><div class="d">median change in life satisfaction (0&ndash;10).<br>83% got happier.</div></div>
<div class="card a"><div class="t">Slowest-growing quarter</div><div class="big">&minus;0.06</div><div class="d">median change in life satisfaction (0&ndash;10).<br>43% got happier.</div></div></div>
<h2>Mostly, with large exceptions</h2>
<table><tr><th>Country</th><th>Income per person</th><th>Life satisfaction</th></tr>
<tr><td>China</td><td>+128%</td><td><b>4.68 &rarr; 6.07</b></td></tr>
<tr><td>India</td><td>+94%</td><td>4.97 &rarr; 4.54</td></tr>
<tr><td>Bangladesh</td><td>+105%</td><td>4.81 &rarr; 4.32</td></tr>
<tr><td>Ireland</td><td>+107%</td><td>7.28 &rarr; 6.93</td></tr>
<tr><td>United States</td><td>+27%</td><td>7.27 &rarr; 6.82</td></tr></table>
<div class="note">41 countries got richer and less happy. Income growth explains only about a quarter of the changes, and 14 years is too short to settle the long-run question.</div>
<div class="foot">Sources: World Happiness Report 2026; World Bank WDI. truthwithdata.com</div>"""

GOLD = """<h1>How much gold<br>in a Sensex SIP?</h1>
<p class="sub">10-year monthly SIPs, every start month since April 1993<br>(283 overlapping windows), rebalanced once a year</p>
<table><tr><th>Mix</th><th>Typical return</th><th>Worst start</th><th>Typical worst fall*</th></tr>
<tr><td>All Sensex</td><td>13.9%</td><td>&minus;1.7%</td><td>&minus;47%</td></tr>
<tr><td>10% gold</td><td><b>14.0%</b></td><td><b>&minus;0.9%</b></td><td><b>&minus;43%</b></td></tr>
<tr><td>20% gold</td><td><b>14.3%</b></td><td><b>&minus;0.1%</b></td><td><b>&minus;39%</b></td></tr>
<tr><td>30% gold</td><td><b>14.4%</b></td><td><b>+0.6%</b></td><td><b>&minus;34%</b></td></tr>
<tr><td>50% gold</td><td>14.3%</td><td>+1.8%</td><td>&minus;24%</td></tr>
<tr><td>All gold</td><td>10.7%</td><td>+3.7%</td><td>&minus;20%</td></tr></table>
<p class="sub">Returns are XIRR a year. Typical = median.<br>*Median worst fall of a lump sum held over the same 10 years.</p>
<div class="two"><div class="card"><div class="t">Monthly returns of gold and the Sensex</div><div class="big">&minus;0.04</div><div class="d">correlation: they have moved independently</div></div></div>
<div class="note">One past history ending in a gold boom, with only three separate decades. No costs or taxes; Sensex dividends assumed at 1.25% a year. Not financial advice.</div>
<div class="foot">Sources: World Bank; FRED; OECD. truthwithdata.com</div>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 1080, "height": 1350})
    for name, body in (("money-happiness-growth-infographic", GROWTH), ("gold-sip-infographic", GOLD)):
        pg.set_content(f'<meta charset="utf-8"><style>{CSS}</style><body>{body}</body>')
        pg.wait_for_timeout(300)
        h = pg.evaluate("() => Math.max(...[...document.body.children].filter(e => e.className!=='foot').map(e => e.getBoundingClientRect().bottom))")
        print(name, "content bottom", h)
        pg.screenshot(path=os.path.join(ROOT, f"img/2026-12-07/li/{name}.png"))
    b.close()
