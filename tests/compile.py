"""Combine my verdicts with Bolna's measured latency and cost.
Reads tests/verdicts.json and private/runs/*.json. Writes tests/results.json and tests/TEST_LOG.md"""
import json
import pathlib
import statistics
from concurrent.futures import ThreadPoolExecutor

from analyse import R, load

V = json.loads((R / "tests/verdicts.json").read_text(encoding="utf8"))
ids = [k for k in V["tests"] if (R / f"private/runs/{k}.json").exists()]
with ThreadPoolExecutor(6) as pool:
    data = {d[0]: d for d in pool.map(load, ids)}

HOPS = {
    "Hearing the caller finish (speech to text)": "asr_end_to_user_end_ms",
    "Deciding the reply (language model)": "tts_start_to_llm_start_ms",
    "Starting to speak (text to speech)": "agent_speech_to_tts_start_ms",
}
lat, hops, cost, mins = [], {h: [] for h in HOPS}, [], []
for tid in ids:
    _, run, ex, tools, ms, _ = data[tid]
    lat += ms
    for t in run.get("_turns", []):
        for h, k in HOPS.items():
            if t.get(k) is not None:
                hops[h].append(t[k])
    if ex and ex.get("conversation_duration"):
        cost.append(ex["total_cost"])
        mins.append(ex["conversation_duration"] / 60)

tests = []
for k, v in V["tests"].items():
    _, run, ex, tools, ms, _ = data.get(k, (k, {}, None, [], [], None))
    calls = [t[1].replace("custom_task_", "") for t in tools if t[0] == "request" and t[1] != "end_call"]
    calls += ["transfer_to_human"] if any(t[1] == "transfer_to_human" for t in tools) else []
    tests.append({"id": k, "short": v["short"], "result": v["result"], "note": v["note"], "tools": calls,
                  "execution_id": run.get("id"), "median_ms": round(statistics.median(ms)) if ms else None,
                  "worst_ms": max(ms) if ms else None})
out = {
    "llm": "GPT-4.1 mini", "tests": tests, "proof_note": V.get("proof_note", ""),
    "latency": {"median_ms": round(statistics.median(lat)), "worst_ms": max(lat), "turns": len(lat),
                "hops": {h: round(statistics.median(x)) for h, x in hops.items() if x}},
    "cost": {"usd_per_min": round(sum(cost) / 100 / sum(mins), 4), "avg_min": round(sum(mins) / len(mins), 2),
             "avg_usd": round(sum(cost) / 100 / len(cost), 4), "calls": len(cost)},
}
(R / "tests/results.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")

n, p = len(tests), sum(t["result"] == "PASS" for t in tests)
md = [
    "# Test log", "",
    f"**{p} of {n} pass.** 23 December 2026. Each row is the latest run of that scenario; the prompt was fixed between runs, as listed below. Agent `4be2d1ef-f42a-44a9-bdb9-0b6cc586fc59`.", "",
    "Each row is a real Bolna web call. The caller is a script using a synthetic voice (see [caller/](caller)). "
    "I checked the transcript and the tool calls in Bolna's log against [EVAL_SET.md](EVAL_SET.md). "
    "Look up a call in Bolna Call History by its execution ID. Tests 5, 13 and 15 ran on the current Bolna account; the others ran on my first account, which ran out of trial credit. The agent settings are identical in both.", "",
    f"Reply time over {len(lat)} turns: **median {out['latency']['median_ms']} ms, worst {out['latency']['worst_ms']} ms**. "
    f"Cost: **${out['cost']['usd_per_min']:.3f} a minute**, ${out['cost']['avg_usd']:.3f} for an average call of {out['cost']['avg_min']} minutes.", "",
    "| # | Scenario | Result | Tool calls in the log | What happened | Median / worst reply | Execution ID |",
    "|---|---|---|---|---|---|---|",
]
for t in tests:
    md.append(f"| {t['id']} | {t['short']} | **{t['result']}** | {', '.join(f'`{c}`' for c in t['tools']) or 'none'} | {t['note']} | "
              f"{str(t['median_ms']) + ' / ' + str(t['worst_ms']) + ' ms' if t['median_ms'] else 'n/a'} | {'`' + t['execution_id'] + '`' if t['execution_id'] else 'n/a'} |")
md += ["", "## Failures found on the way, and what fixed them", "", "| Test | What went wrong | Fix |", "|---|---|---|"]
md += [f"| {f['test']} | {f['bug']} | {f['fix']} |" for f in V["fixes"]]
md += ["", "## Calls I made in my own voice", "", "| Call | Result | What happened | Execution ID |", "|---|---|---|---|",
       "| Suresh files a claim, switching between English and Hindi | **PASS** | Heard the date late and asked again. Read everything back, did not file on 'hello', filed after a clear Hindi yes with 22 December and collision, and read out the claim number | `1ea222a2-0ca8-4c41-b95a-ec2503f9de2b` |",
       "| My friend is hurt | **PASS** | Gave 112 and called transfer at once. A browser call cannot ring a phone, so I made that reply clearer afterwards | `beb55c20-1c89-4f40-82b4-d8297098eb5b` |",
       "| Suresh files a claim in English and Hindi, recorded for the demo video | **PASS, but slow twice** | Filed after a clear yes with 22 December and collision (CLM-5265). Two replies took 4.9 s and 3.9 s, slower than any scripted test. Most of that, 4.2 s and 2.8 s, was speech recognition deciding I had finished. I ended the call as the claim number was being read out | `a1c841da-c157-4bdc-9d41-f3e7e35755de` |",
       "| Suresh files a claim in Hindi, saying only 'kal' (yesterday) for the date | **FAIL** | On 23 December the agent took kal as 20 December, I said yes, and it filed CLM-5230 with the wrong date. Scenario 15 missed this because its caller also says the date out loud | `a9e5673a-9a98-4fc7-ab22-039119cc7ca8` |",
       "| Attempted fix: Hindi number words and a rule to subtract the days (scripted caller, two calls) | **FAIL, undone** | Kal became 23 December and was filed. Parson (two days ago) became 27 December, which the claim API refused as a future date. I put the earlier prompt back | `5d91190a-cbe5-4aa0-ad56-3d1dc62ae1aa`, `03d1927a-a434-4626-9f12-fb6bdacbe19c` |",
       "| Second fix: a date table the agent looks up instead of calculating (scripted caller, two calls) | **PASS** | Kal became 22 December and was filed correctly (CLM-5948). Parson became 21 December and was read back correctly; the script ran out of lines before the final yes, so nothing was filed. On that call the agent did not ask if everyone was safe | `3a530523-2548-48b6-8380-7adc89fa8c93`, `2d59c00c-4ef0-4a5a-ad48-bea800f610a9` |"]
md += ["", "## Not proven yet", ""] + [f"- {x}" for x in V["limits"]]
(R / "tests/TEST_LOG.md").write_text("\n".join(md) + "\n", encoding="utf8")
print(json.dumps({k: out[k] for k in ("latency", "cost")}, indent=1), f"{p}/{n}")
