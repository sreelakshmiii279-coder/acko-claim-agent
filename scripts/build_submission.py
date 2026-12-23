"""Copy the prompt, tool JSON and test log into submission/, with the one-page note as its README."""
import html, json, pathlib, re, shutil
R = pathlib.Path(__file__).resolve().parent.parent; D = R / "submission"
(D / "tools").mkdir(parents=True, exist_ok=True)
for a, b in (("agent/prompt.md", "prompt.md"), ("agent/prompt_hi.md", "prompt_hindi_addition.md"), ("docs/one-pager.pdf", "one-pager.pdf")):
    shutil.copy(R / a, D / b)
for f in (R / "agent/tools").glob("*.json"): shutil.copy(f, D / "tools" / f.name)
log = (R / "tests/TEST_LOG.md").read_text(encoding="utf8").replace("](EVAL_SET.md)", "](../tests/EVAL_SET.md)").replace("](caller)", "](../tests/caller)")
(D / "TEST_LOG.md").write_text(log, encoding="utf8", newline="\n")
s = re.search(r"<body>(.*)</body>", (R / "docs/one-pager.html").read_text(encoding="utf8"), re.S).group(1)
s = re.sub(r"<div><b>(.*?)</b><span>(.*?)</span></div>", r"\n- **\1** \2", s)
s = re.sub(r"<tr><td>(.*?)</td><td>(.*?)</td></tr>", r"\n- \1: **\2**", s)
s = re.sub(r"<h1>(.*?)</h1>", r"# \1\n", s); s = re.sub(r"<h2>(.*?)</h2>", r"\n\n## \1\n\n", s)
s = re.sub(r"<li>(.*?)</li>", r"\n- \1", s); s = re.sub(r"</?b>", "**", s)
s = re.sub(r'<a href="(.*?)">(.*?)</a>', r"[\2](\1)", s); s = re.sub(r"<p[^>]*>", "\n\n", s)
s = re.sub(r"\n{3,}", "\n\n", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()
files = "\n\n## In this folder\n\n- [Prompt](prompt.md) and the [Hindi addition](prompt_hindi_addition.md)\n- [Tool JSON](tools), four files. Keys are placeholders, filled in from a private file\n- [Test log](TEST_LOG.md)\n- [This note as a PDF](one-pager.pdf)\n"
(D / "README.md").write_text(s + files, encoding="utf8", newline="\n"); print("submission folder built")
