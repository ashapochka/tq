# ruff: noqa: E501, D103 -- R-07's one-off analysis scripts, kept as the record of how its charts were made; B-114 rebuilds them as notebooks
"""Build the R-07 time-analysis page with the SVG charts inline."""

import json
from pathlib import Path

D = Path(__file__).parent / "r07" / "charts"
s = json.loads((D / "summary.json").read_text())


def svg(name: str) -> str:
    text = (D / name).read_text()
    return text.replace("<svg ", '<svg role="img" ', 1)


act = s["activities_minutes"]
qa_total = s["qa"]["total_s"]
html = f"""<title>R-07 time analysis</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link href="https://fonts.googleapis.com/css2?family=Source+Serif+4:wght@600&family=Inter:wght@400;600&display=swap" rel="stylesheet">
<style>
/* VOICE work
   IDEA a newspaper's data page on where a team's hours go
   PICTURE the "where the time goes" bar chart, large, under the finding
   COLOUR white ground, ink #121212, red #e3120b accent, slate #2e6f8e
   TYPE Source Serif 4 display + Inter text
   LAYOUT finding and four figures across the top, charts in two columns on a laptop, one on a phone */
:root{{color-scheme:light dark;--bg:light-dark(#ffffff,#10191e);--ink:light-dark(#121212,#e9eef1);--muted:light-dark(#4a5560,#a9b4bc);--rule:light-dark(#d8dee2,#2b3a43);--red:#e3120b;--panel:light-dark(#e3ecf0,#17252c)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;overflow-x:clip;margin:0}}
.band{{padding-block:clamp(24px,4vw,48px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px));max-width:1340px;margin:0 auto}}
.tab{{display:inline-block;background:var(--red);color:#fff;font-weight:600;font-size:13px;padding:3px 10px;margin-bottom:14px}}
h1{{font:600 clamp(30px,4.4vw,46px)/1.08 "Source Serif 4",Georgia,serif;letter-spacing:-.02em;margin:0 0 12px;max-width:26ch}}
h2{{font:600 26px/1.2 "Source Serif 4",Georgia,serif;margin:0 0 6px}}
.lede{{font-size:17px;max-width:70ch;color:var(--muted);margin:0}}
.figs{{display:grid;grid-template-columns:repeat(auto-fit,minmax(11em,1fr));gap:0;border-top:2px solid var(--ink);border-bottom:1px solid var(--rule);margin-top:24px}}
.figs div{{padding:12px 14px 14px 0;border-right:1px solid var(--rule)}}
.figs div:last-child{{border-right:0}}
.figs b{{display:block;font:600 34px/1.1 "Source Serif 4",Georgia,serif;white-space:nowrap}}
.figs span{{font-size:14px;color:var(--muted)}}
.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:28px}}
.card{{border-top:1px solid var(--rule);padding-top:12px}}
.card p{{margin:6px 0 10px;color:var(--muted);font-size:15px}}
.card svg{{width:100%;height:auto;display:block;background:#fff;border:1px solid var(--rule)}}
.wide{{grid-column:1/-1}}
ol{{padding-left:1.2em;max-width:80ch}}
li{{margin-bottom:8px}}
.note{{font-size:13px;color:var(--muted)}}
@media(max-width:760px){{.grid{{grid-template-columns:minmax(0,1fr)}}}}
</style>

<div class="band">
<span class="tab">Retro R-07 · 2 December 2026</span>
<h1>Most of a change's time goes to QA: 248 of 403 minutes</h1>
<p class="lede">Six changes, from polish-cli-wording to split-due-expressions. The QA engineer's runs and the scripted QA passes take more wall time than the makers, the reviewers and the gates together. Seven QA scenarios that wait on real time take 82% of a full pass.</p>
<div class="figs">
<div><b>403 min</b><span>G1 to G2, six changes</span></div>
<div><b>{act["QA engineer runs"]:.0f} min</b><span>QA engineer runs (5)</span></div>
<div><b>{act["QA scripted passes (runner)"]:.0f} min</b><span>scripted QA passes (17, median 9 min)</span></div>
<div><b>610 of {qa_total:.0f} s</b><span>a full QA pass, in 7 scenarios</span></div>
<div><b>64 s</b><span>whole test suite, run serially</span></div>
</div>
</div>

<div class="band">
<div class="grid">
<section class="card wide"><h2>Where the time goes</h2><p>Activities overlap in time (agents run in parallel), so the bars add up to more than the wall time.</p>{svg("03-where-change-time-goes.svg")}</section>
<section class="card"><h2>Per change</h2><p>The QA engineer's share is the largest in five of six changes; split-due-expressions' QA run took 64 min against a 20-min box.</p>{svg("02-agent-time-per-change.svg")}</section>
<section class="card"><h2>By role</h2><p>Makers and checkers are short (medians 1 to 3 min); QA is long (median 16 min).</p>{svg("01-agent-time-by-role.svg")}</section>
<section class="card"><h2>Tests by layer</h2><p>Unit tests take most of the serial time; the behavior layer is fast in process. The gate runs them on parallel workers in 16 to 30 s.</p>{svg("04-tests-by-layer.svg")}</section>
<section class="card"><h2>Tests by area</h2><p>The end-to-end failure and list files lead: they wait on real lock timeouts.</p>{svg("05-tests-by-area.svg")}</section>
<section class="card"><h2>Slowest tests</h2><p>Three tests that wait on a real timeout take 12 s of 64.</p>{svg("06-slowest-tests.svg")}</section>
<section class="card"><h2>QA scenarios by area</h2><p>watch and due carry the real-time scenarios.</p>{svg("07-qa-by-area.svg")}</section>
<section class="card wide"><h2>Slowest QA scenarios</h2><p>QA-191 alone waits about three minutes for two reminders.</p>{svg("08-slowest-qa-scenarios.svg")}</section>
</div>
</div>

<div class="band">
<h2>What R-07 proposes for the grooming</h2>
<ol>
<li><b>QA engineer: no full-pack run of its own.</b> qa-end already runs every scenario; the QA engineer runs the gaps' scenarios by ID. About 12 min saved a change, and no more box overruns from double passes.</li>
<li><b>QA's real-time scenarios on a fake clock, or in a slow set.</b> The 7 scenarios that wait (watch loop, overdue, lock waits) take 610 of 747 s; a fake clock in the runner, or running them only when their area changes, takes a full pass from about 12.5 to about 2.5 min.</li>
<li><b>Scripted pass selection.</b> Test-support and Gherkin changes select "smoke only"; a spec or new-module change runs everything. split-due-expressions changed no product code and still ran all 200 scenarios.</li>
<li><b>Lead: no cost harvest during a QA window.</b> It writes the ledger and fails qa-end's baseline (split-due-expressions); L-54 now says so.</li>
<li><b>End-to-end lock tests:</b> three tests wait on real timeouts (12 s serial); a shorter configured timeout would cut them.</li>
</ol>
<p class="note">Sources: session transcripts since 2026-12-01 (each run's first and last timestamp), the QA runner's and the gates' own timing lines, one serial <code>pytest --durations=0</code> run, and one timed run of every QA scenario. Costs are in the retro log.</p>
</div>
"""
out = Path(__file__).parent / "r07" / "r07-time-analysis.html"
out.write_text(html)
print(out)
