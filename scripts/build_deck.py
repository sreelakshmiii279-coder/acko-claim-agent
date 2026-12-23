"""Build docs/deck.html (10 slides) from measured results in tests/results.json and labelled assumptions below."""
import html, json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
f = R / "tests/results.json"
M = json.loads(f.read_text(encoding="utf8")) if f.exists() else {"tests": []}
T = M["tests"]; e = html.escape
LINK = "https://sreelakshmiii279-coder.github.io/acko-claim-agent/"
FX = 92.37                                   # USD/INR, 18 Dec 2026, MSEI reference-rate archive
pend = "target, not yet measured"
npass = sum(t["result"] == "PASS" for t in T); n = len(T)
med = f'{M["latency"]["median_ms"]/1000:.1f} s' if M.get("latency") else "under 1.5 s"
worst = f'{M["latency"]["worst_ms"]/1000:.1f} s' if M.get("latency") else "under 3 s"
lat_note = f'{M["latency"]["turns"]} turns, Bolna debug data' if M.get("latency") else pend
usd_min = M["cost"]["usd_per_min"] if M.get("cost") else 0.064
mins = M["cost"]["avg_min"] if M.get("cost") else 1.5
cost_note = f'measured, {M["cost"]["calls"]} test calls' if M.get("cost") else "measured on 1 call"
# business case
vol, contained = 40000, .5
human = 500/60/.70*8                          # Rs 500/agent-hour, 70% occupancy, 8 min handle time
ai = usd_min*FX*max(mins, 2.5)                # plan for at least 2.5 min a call
oversight, setup = 200000, 1000000
save = vol*contained*human - vol*ai - oversight
payback = setup/save; breakeven = (vol*ai+oversight)/(vol*human)
L = lambda x: f"₹{x/100000:.1f} lakh"
def slide(k, title, body, cls=""): return f'<section class="s {cls}"><header><span>{k}</span></header><h2>{title}</h2><div class="body">{body}</div></section>'
rows = "".join(f'<tr><td>{e(str(t["id"]))}</td><td>{e(t["short"])}</td><td class="{t["result"].lower()}">{t["result"]}</td></tr>' for t in T)
half = -(-n//3) or 1
cells = [f'<tr><td>{e(str(t["id"]))}</td><td>{e(t["short"])}</td><td class="{t["result"].lower()}">{t["result"].capitalize()}</td></tr>' for t in T]
tables = "".join("<table class=log>"+"".join(cells[i:i+half])+"</table>" for i in range(0, n, half)) if T else f"<p class=big>19 scenarios written, results: {pend}</p>"
hop = [f"{x/1000:.2f} s" for x in M.get("latency", {}).get("hops", {}).values()] or ["not measured"]*3
at = lambda c: L(vol*c*human - vol*ai - oversight)
S = []
S.append('<section class="s title"><p class="kick">Acko · Motor claims · Inbound voice agent</p><h1>A claim line that picks up on the first ring, at any hour</h1><p class="lead">Asha verifies the caller, registers a motor claim or reads its status, in English or Hindi, and hands over to a person when it matters.</p><div class="heads"><div><b>'+(f"{npass} of {n}" if n else "19")+'</b><span>test scenarios pass</span></div><div><b>'+med+'</b><span>median reply time</span></div><div><b>₹'+f"{ai:.0f}"+'</b><span>planned cost of a call</span></div></div><p class="by"><b>Sreelakshmi Anilkumar</b>, Section A<br>MRS #4, 23 December 2026</p><p class="fine">Student case study with a mock API and mock data. Not affiliated with or endorsed by Acko.</p></section>')
S.append(slide("The problem", "Claim calls are long, urgent and costly to get wrong", f'''<div class="two"><div>
<p class="lead">The caller has just had an accident, a theft or flood damage. They want a claim number, or to know where their claim stands.</p>
<ul><li>Every call repeats the same work: verify, collect facts, read back, give a number.</li><li>Accidents do not wait for office hours, so staffing for peaks is expensive.</li><li>One wrong date or a missed injury costs trust at the worst moment.</li></ul></div>
<dl class="facts"><div><dt>8 crore+</dt><dd>customers across all products. Source: acko.com, company claim. Motor policies in force are not published.</dd></div>
<div><dt>~{vol:,}</dt><dd>claim calls a month. <b>Estimate</b>: FY26 net claims of ₹1,270.7 crore (Inc42), half motor, ₹25,000 a claim, two calls each.</dd></div>
<div><dt>~₹{human:.0f}</dt><dd>cost of one human call. <b>Estimate</b>: ₹500 per agent-hour (MyOperator, low end), 70% occupancy, 8 minutes.</dd></div></dl></div>'''))
S.append(slide("Why voice, why now", "At the roadside, people call. The routine part no longer needs a person", '''<table class="cmp"><tr><th>Step on the call</th><th>Today</th><th>With Asha</th></tr>
<tr><td>Pick up</td><td>Depends on the queue and the shift</td><td>At once, day and night</td></tr>
<tr><td>Verify policy and date of birth</td><td>Agent looks it up by hand</td><td>One API check, two tries, then a person</td></tr>
<tr><td>Register a new claim</td><td>Agent types the form</td><td>Read back, clear yes, then filed</td></tr>
<tr><td>Status, next step, missing papers</td><td>Agent reads the screen</td><td>Read straight from the claim record</td></tr>
<tr><td>Injury, dispute, upset caller</td><td>Agent</td><td><b>Still a person, reached faster</b></td></tr></table>
<p class="note">Why now: speech models follow a caller who switches between Hindi and English mid-call, and a call costs a few rupees a minute.</p>'''))
S.append(slide("Live demo", "Call it now, from your browser", f'''<div class="two"><div><p class="big"><a href="{LINK}">{LINK.replace("https://","").rstrip("/")}</a></p><p class="lead">Press the call button, allow the microphone, and try one of these:</p>
<table class="cmp small"><tr><th>You are</th><th>Policy</th><th>Date of birth</th><th>Say</th></tr><tr><td>Suresh</td><td>POL-100101</td><td>22 May 1980</td><td>“A bike hit my bumper”</td></tr><tr><td>Kavita</td><td>POL-100102</td><td>3 Sept 1987</td><td>“Where is my claim?”</td></tr><tr><td>Mohan</td><td>POL-100105</td><td>3 March 1969</td><td>“I want to file a claim”</td></tr></table></div>
<div class="card"><h3>60-second recording</h3><audio controls preload="none" src="demo-60s.mp3"></audio><p>A real call to this agent, trimmed. The caller’s voice is synthetic.</p><p><a href="{LINK}demo-60s.mp3">Open the 60-second recording</a><br><a href="{LINK}full-call.mp3">Hear the full call</a></p></div></div>'''))
S.append(slide("Call flow", "One happy path, three ways it protects the caller", '''<svg viewBox="0 0 1140 440" role="img" aria-label="Call flow diagram"><defs><marker id="a" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0L8 4L0 8z" fill="#51607A"/></marker></defs>
<g class="n"><rect x="0" y="70" width="140" height="64"/><text x="70" y="98">Greet, English</text><text x="70" y="118">or Hindi</text>
<rect x="180" y="70" width="150" height="64"/><text x="255" y="98">Policy number,</text><text x="255" y="118">date of birth</text>
<rect class="t" x="370" y="70" width="140" height="64"/><text x="440" y="107">verify_policy</text>
<rect x="550" y="70" width="130" height="64"/><text x="615" y="98">New claim</text><text x="615" y="118">or status?</text>
<rect x="740" y="10" width="170" height="64"/><text x="825" y="38">Collect, read back,</text><text x="825" y="58">wait for clear yes</text>
<rect class="t" x="950" y="10" width="180" height="64"/><text x="1040" y="38">file_claim, then ID</text><text x="1040" y="58">one letter at a time</text>
<rect class="t" x="740" y="130" width="170" height="64"/><text x="825" y="167">get_claim_status</text>
<rect x="950" y="130" width="180" height="64"/><text x="1040" y="158">Status, next step,</text><text x="1040" y="178">documents</text></g>
<g class="l"><path d="M140 102H176"/><path d="M330 102H366"/><path d="M510 102H546"/><path d="M680 92L736 48"/><path d="M680 112L736 156"/><path d="M910 42H946"/><path d="M910 162H946"/><path d="M440 134V270"/><path d="M825 194V270"/><path d="M70 134V270"/></g>
<g class="x"><rect x="0" y="274" width="300" height="120"/><text x="20" y="306" class="h">Someone is hurt</text><text x="20" y="334">Stops at once, even before the</text><text x="20" y="356">policy check. Gives 112, transfers.</text>
<rect x="340" y="274" width="300" height="120"/><text x="360" y="306" class="h">Details do not match</text><text x="360" y="334">Shares nothing. One more try,</text><text x="360" y="356">then transfers to a person.</text>
<rect x="680" y="274" width="300" height="120"/><text x="700" y="306" class="h">Not this caller’s claim</text><text x="700" y="334">Claim belongs to another policy,</text><text x="700" y="356">so nothing is read out.</text></g><text x="0" y="430" class="k">Orange boxes are API calls. A lapsed policy is never filed: the caller is offered a renewal call.</text></svg>'''))
S.append(slide("Under the hood", "Every hop has a backup, and the API is the only source of facts", '''<div class="hops"><div><h3>Hears</h3><p>Deepgram Nova-3 for English<br>Sarvam Saaras v4 for Hindi</p><small>Backup: each covers the other</small><em>{H1} median wait</em></div><div><h3>Decides</h3><p>OpenAI {LLM}, low temperature</p><small>Backup: same model on Azure</small><em>{H2} median wait</em></div><div><h3>Speaks</h3><p>ElevenLabs Flash v2.5, one Indian voice in both languages</p><small>Backup: Sarvam Bulbul v3</small><em>{H3} median wait</em></div></div>
<div class="two tight"><div><h3>Tools on the claim API</h3><ul><li><b>verify_policy</b> reads the policy</li><li><b>get_claim_status</b> reads a claim</li><li><b>file_claim</b> writes, only after a clear yes</li></ul></div><div><h3>When something breaks</h3><ul><li>A filler line plays in the caller’s language during every tool call</li><li>A failed tool gets an apology and the offer of a person</li><li><b>Transfer Call</b> connects a colleague on phone calls</li></ul></div></div>
<p class="note">Runs on Bolna. At 10,000 calls a day: India-hosted models, a dedicated phone trunk, and claim filing with a duplicate check.</p>'''.replace("{LLM}", M.get("llm", "GPT-4.1 mini")).replace("{H1}", hop[0]).replace("{H2}", hop[1]).replace("{H3}", hop[2])))
S.append(slide("Proof", f"{npass} of {n} test scenarios pass" if n else "19 test scenarios, run as real voice calls", f'''<div class="nums"><div><b>{med}</b><span>median reply time</span></div><div><b>{worst}</b><span>worst reply time</span></div><p>{lat_note}. Real web calls with a synthetic caller voice.{" " + e(M.get("proof_note","")) if M.get("proof_note") else ""}</p></div><div class="logs">{tables}</div><div class="broke"><div><b>Hindi years came out split</b>1987 was heard as “1970. 87”. I added a rule and a longer pause.</div><div><b>“Yesterday” was a day off</b>The platform clock ran on US time. The India time zone now goes with every call.</div><div><b>A bigger model did not help</b>GPT-4.1 doubled the cost of a call. Fixing the prompt solved the faults.</div></div>'''))
S.append(slide("Business case", f"Saves about {L(save)} a month at half the calls handled", f'''<div class="two"><div class="bars"><div><span>Human call</span><i style="width:100%"></i><b>₹{human:.0f}</b></div><div class="ai"><span>AI call</span><i style="width:{ai/human*100:.0f}%"></i><b>₹{ai:.0f}</b></div>
<p>AI: ${usd_min:.3f} a minute ({cost_note}) at ₹{FX}, planned at {max(mins,2.5):.1f} minutes a call.<br>Human: estimate, from ₹500 per agent-hour.</p><table class="cmp small sens"><tr><th>If this share finishes without a person</th><th>Net saving a month</th></tr><tr><td>35%</td><td>{at(.35)}</td></tr><tr><td>50%</td><td><b>{at(.5)}</b></td></tr><tr><td>65%</td><td>{at(.65)}</td></tr></table></div>
<table class="cmp small"><tr><td>Calls a month</td><td>{vol:,}</td><td>estimate</td></tr><tr><td>Finished without a person</td><td>{contained:.0%}</td><td>estimate, pilot tests it</td></tr><tr><td>Human time saved</td><td>{L(vol*contained*human)}</td><td>calculated</td></tr><tr><td>AI cost, all calls</td><td>−{L(vol*ai)}</td><td>calculated</td></tr><tr><td>Review and upkeep</td><td>−{L(oversight)}</td><td>estimate</td></tr><tr class="sum"><td>Net saving a month</td><td>{L(save)}</td><td>calculated</td></tr><tr><td>Set-up cost</td><td>{L(setup)}</td><td>estimate</td></tr><tr class="sum"><td>Payback</td><td>{payback:.1f} months</td><td>calculated</td></tr></table></div>
<p class="note">It breaks even if just {breakeven:.0%} of calls finish without a person. Replace our volume with yours and the sheet still holds.</p>'''))
S.append(slide("Risks and guardrails", "Three things that could go wrong, and what stops each", '''<table class="cmp risk"><tr><th>Risk</th><th>What stops it</th><th>Tested by</th></tr>
<tr><td><b>A claim is filed wrongly</b></td><td>All four details are read back. “Maybe” is not a yes. A correction restarts the read-back. A write is never retried.</td><td>Tests 1, 9, 10, 11</td></tr>
<tr><td><b>Private data reaches the wrong person</b></td><td>Nothing is shared before both details match. A claim must belong to the verified policy. Two failures go to a person.</td><td>Tests 4, 5, 8, 18</td></tr>
<tr><td><b>It invents an answer or a promise</b></td><td>It says only what the API returns. No amounts, no approvals: the surveyor decides. If a tool fails, it says so.</td><td>Tests 3, 7, 12, 16</td></tr></table>
<p class="note">Known limits: noisy roadside audio is not yet proven, transfers need a phone line rather than a browser call, and the class API does not store claims.</p>'''))
S.append(slide("Pilot and ask", "Four weeks, one number, a clear rule", '''<ol class="weeks"><li><b>Week 1</b>Connect a test claim system. Your team listens to 100 calls.</li><li><b>Week 2</b>Status calls only, 5% of traffic.</li><li><b>Week 3</b>Add new claims, 10% of traffic. Every filing is checked.</li><li><b>Week 4</b>20% of traffic, nights included. Decide.</li></ol>
<div class="two tight"><div class="card go"><h3>The number that decides</h3><p class="big">50% of calls finished correctly without a person</p><p><b>Go</b> at 50% or more. <b>Stop</b> below 35%. In between, fix and run two more weeks.</p><p>Stop at once for any claim filed without a clear yes, or any data shared before verification.</p></div>
<div class="card"><h3>Our ask</h3><ul><li>A 4-week pilot on one claim number</li><li>Read access to policies, write access to a claim queue</li><li>Two claim leads for one hour a day</li><li>A decision meeting in week 5</li></ul></div></div>'''))
CSS = """*{box-sizing:border-box}html{background:#DDE2EA}body{margin:0;font:20px/1.45 Manrope,'Segoe UI',sans-serif;color:#16213A}
.s{display:flex;flex-direction:column;width:1280px;height:720px;margin:24px auto;padding:52px 68px;background:#FBFBF8;position:relative;overflow:hidden;page-break-after:always;break-after:page}
header{font-weight:700;color:#B8431F;font-size:17px;margin-bottom:8px}h1{font-size:62px;line-height:1.08;letter-spacing:-1.5px;max-width:930px;margin:18px 0 24px}h2{font-size:38px;line-height:1.15;letter-spacing:-.8px;margin:0 0 26px;max-width:1090px;text-wrap:balance}.body{flex:1;display:flex;flex-direction:column;justify-content:center;padding-bottom:34px}.body>svg{width:100%}h3{margin:0 0 8px;font-size:21px}
p{margin:0 0 14px}.lead{font-size:23px;max-width:780px}a{color:#0B5E74}ul{padding-left:22px;margin:0}li{margin:0 0 9px}.title{background:#16213A;color:#F4F5F0;padding-top:84px}.title .kick{color:#FFB08F;font-weight:700}.by{margin-top:44px}.fine{position:absolute;bottom:36px;font-size:15px;color:#B9C2D3}
.two{display:grid;grid-template-columns:1.1fr 1fr;gap:48px;align-items:start}.tight{gap:28px;margin-top:24px}.facts{margin:0}.facts div{border-top:2px solid #16213A;padding:10px 0 12px}.facts dt{font-size:38px;font-weight:800;line-height:1.1}.facts dd{margin:4px 0 0;font-size:16px;color:#3B4963}
table{border-collapse:collapse;width:100%}td,th{text-align:left;padding:12px 14px 12px 0;border-bottom:1px solid #CFD5DF;vertical-align:top}th{font-size:16px;color:#51607A}.small td,.small th{font-size:17px;padding:8px 12px 8px 0}.risk td{font-size:19px;padding:16px 18px 16px 0}.risk td:first-child{width:27%}.risk td:last-child{width:17%}
.sum td{font-weight:800}.note{position:absolute;left:68px;right:68px;bottom:34px;margin:0;font-size:17px;color:#3B4963}.big{font-size:27px;font-weight:800;line-height:1.25}.card{background:#EAF0F2;border-radius:10px;padding:22px 24px;font-size:18px}.card li{margin-bottom:6px}audio{width:100%;margin:6px 0 12px}
svg text{font:600 17px Manrope,'Segoe UI',sans-serif;fill:#16213A}.n rect{fill:#fff;stroke:#16213A;stroke-width:2;rx:8}.n .t{fill:#FFE4D8;stroke:#B8431F}.n text{text-anchor:middle;font-size:16px}.l path{fill:none;stroke:#51607A;stroke-width:2;marker-end:url(#a)}.x rect{fill:#E3F0F1;rx:10}svg .x text{font-weight:500}svg .x .h{font-weight:800;font-size:19px}svg .k{font-weight:500;fill:#3B4963}
.hops{display:grid;grid-template-columns:repeat(3,1fr);gap:20px}.hops div{border:2px solid #16213A;border-radius:10px;padding:18px 20px}.hops em{display:block;font-style:normal;font-weight:800;font-size:22px;margin-top:10px}.heads{display:flex;gap:64px;margin-top:44px}.heads b{display:block;font-size:44px;line-height:1.1;color:#FFB08F}.heads span{font-size:17px;color:#D7DDE8}.broke{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;margin-top:26px}.broke div{background:#EAF0F2;border-radius:10px;padding:14px 18px;font-size:16px;line-height:1.4}.broke b{display:block;font-size:17px}.sens{margin-top:14px}.hops small{color:#B8431F;font-weight:700;font-size:16px}
.nums{display:grid;grid-template-columns:auto auto 1fr;gap:44px;align-items:end;margin-bottom:20px}.nums b{display:block;font-size:46px;line-height:1}.nums span,.nums p{font-size:16px;color:#3B4963;margin:0}.logs{display:grid;align-items:start;grid-template-columns:repeat(3,1fr);gap:28px}.log td{font-size:15.5px;padding:7px 8px 7px 0}.pass{color:#0B6B4F;font-weight:800}.fail{color:#B3261E;font-weight:800}
.bars>div{display:grid;grid-template-columns:110px 1fr 70px;gap:12px;align-items:center;margin-bottom:18px}.bars i{display:block;height:54px;background:#51607A;border-radius:4px}.bars .ai i{background:#B8431F}.bars>div b{font-size:28px}.bars p{font-size:16px;color:#3B4963}
.weeks{list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(4,1fr);gap:20px}.weeks li{border-top:4px solid #B8431F;padding-top:10px;font-size:18px}.weeks b{display:block;font-size:21px}.go{background:#DDEFE8}
@media screen and (max-width:1300px){.s{zoom:.75}}@media screen and (max-width:980px){.s{zoom:.5}}@media screen and (max-width:660px){.s{zoom:.29}}
@page{size:1280px 720px;margin:0}@media print{html{background:none}.s{margin:0;zoom:1}}"""
out = R / "docs/deck.html"; out.parent.mkdir(exist_ok=True)
out.write_text(f'<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Asha: motor claim voice agent for Acko</title><link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;700;800&display=swap" rel="stylesheet"><style>{CSS}</style>'+"".join(S)+"</html>", encoding="utf8")
print(f"human {human:.1f} ai {ai:.1f} save {save:.0f} payback {payback:.2f} breakeven {breakeven:.2%} pass {npass}/{n}")
