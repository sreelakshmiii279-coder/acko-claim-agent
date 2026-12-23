"""Copy the prompt, tool JSON and test log into submission/, with the one-page note as its README."""
import html, json, pathlib, re, shutil
R = pathlib.Path(__file__).resolve().parent.parent; D = R / "submission"
(D / "tools").mkdir(parents=True, exist_ok=True)
for a, b in (("agent/prompt.md", "prompt.md"), ("agent/prompt_hi.md", "prompt_hindi_addition.md"), ("docs/one-pager.pdf", "one-pager.pdf")):
    shutil.copy(R / a, D / b)
for f in (R / "agent/tools").glob("*.json"): shutil.copy(f, D / "tools" / f.name)
ev = (R / "tests/EVAL_SET.md").read_text(encoding="utf8").replace("](scenarios.json)", "](../tests/scenarios.json)")
(D / "EVAL_SET.md").write_text(ev, encoding="utf8", newline="\n")
log = (R / "tests/TEST_LOG.md").read_text(encoding="utf8").replace("](EVAL_SET.md)", "](EVAL_SET.md)").replace("](caller)", "](../tests/caller)")
(D / "TEST_LOG.md").write_text(log, encoding="utf8", newline="\n")
s = re.search(r"<body>(.*)</body>", (R / "docs/one-pager.html").read_text(encoding="utf8"), re.S).group(1)
s = re.sub(r"<div><b>(.*?)</b><span>(.*?)</span></div>", r"\n- **\1** \2", s)
s = re.sub(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", r"\n- \1: **\2**", s)
s = re.sub(r"<h1>(.*?)</h1>", r"# \1\n", s); s = re.sub(r"<h2>(.*?)</h2>", r"\n\n## \1\n\n", s)
s = re.sub(r"<li>(.*?)</li>", r"\n- \1", s); s = re.sub(r"</?b>", "**", s)
s = re.sub(r'<a href="(.*?)">(.*?)</a>', r"[\2](\1)", s); s = re.sub(r"<p[^>]*>", "\n\n", s)
s = re.sub(r"\n{3,}", "\n\n", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()
files = "\n\n## In this folder\n\n- [Prompt](prompt.md) and the [Hindi addition](prompt_hindi_addition.md)\n- [Tool JSON](tools), four files. Keys are placeholders, filled in from a private file\n- [Eval set](EVAL_SET.md), the list of test cases\n- [Test log](TEST_LOG.md)\n- [This note as a PDF](one-pager.pdf)\n"
(D / "README.md").write_text(s + files, encoding="utf8", newline="\n"); print("submission folder built")

# README: test summary, full prompt and tool JSON, always copied from the real files
m = json.loads((R / "tests/results.json").read_text(encoding="utf8")); t = m["tests"]
fence = lambda lang, x: f"````{lang}\n{x.strip()}\n````"
box = lambda title, x: f"<details><summary><b>{title}</b></summary>\n\n{x}\n\n</details>"
out = [f"## Test results\n\n**{sum(x['result'] == 'PASS' for x in t)} of {len(t)} scenarios pass** on their latest run. Median reply {m['latency']['median_ms']/1000:.1f} s, worst {m['latency']['worst_ms']/1000:.1f} s. Full details, failures and fixes: [tests/TEST_LOG.md](tests/TEST_LOG.md).",
       "| # | Scenario | Result | Tools called |\n|---|---|---|---|\n" + "\n".join(f"| {x['id']} | {x['short']} | {x['result']} | {', '.join(x['tools']) or 'none'} |" for x in t),
       "## The prompt", box("System prompt", fence("text", (R / "agent/prompt.md").read_text(encoding="utf8"))), box("Added for Hindi", fence("text", (R / "agent/prompt_hi.md").read_text(encoding="utf8"))),
       "## Tool JSON\n\nKeys and the transfer number are placeholders, filled in from a private file."]
out += [box(f.stem, fence("json", f.read_text(encoding="utf8"))) for f in sorted((R / "agent/tools").glob("*.json"))]
p = R / "README.md"; head = p.read_text(encoding="utf8").split("<!-- generated -->")[0]
p.write_text(head + "<!-- generated -->\n" + "\n\n".join(out) + "\n", encoding="utf8", newline="\n"); print("README updated")
