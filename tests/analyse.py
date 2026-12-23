"""Print tool calls (with parameters and results) and reply times for finished runs, from Bolna's own logs.
Usage: python tests/analyse.py [test ids]   Reads private/runs/*.json and .env"""
import json, pathlib, re, statistics, sys, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
R = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(R/"scripts")); sys.stdout.reconfigure(encoding="utf8")
from deploy import load_env
ENV = load_env(); KEYS = [ENV[k] for k in ("BOLNA_API_KEY", "BOLNA_API_KEY_OLD") if ENV.get(k)]
def get(p):
    for key in KEYS:  # runs may belong to the current account or the earlier one
        q = urllib.request.Request("https://api.bolna.ai"+p, headers={"Authorization": "Bearer "+key, "User-Agent": "claim-agent-tests"})
        try: return json.loads(urllib.request.urlopen(q, timeout=40).read())
        except urllib.error.HTTPError as e: err = e
    raise err
def load(tid):
    run = json.loads((R/f"private/runs/{tid}.json").read_text(encoding="utf8"))
    if not run.get("id"): return tid, run, None, [], [], None
    d, ex = get(f"/executions/{run['id']}/debug"), get(f"/executions/{run['id']}")
    logs = d["logs"] if isinstance(d["logs"], list) else d["logs"].get("data") or d["logs"].get("logs") or []
    tools = [(l.get("type"), l.get("tool_name"), str(l.get("data"))) for l in logs if l.get("component") == "function_call"]
    llm = next((l["data"] for l in logs if l.get("component") == "llm" and l.get("type") == "request"), "")
    turns = [t for t in (d.get("progression") or {}).get("turns", []) if t.get("asr_end_to_user_end_ms") is not None]
    run['_turns'] = turns
    lat = [round(sum(t.get(k) or 0 for k in ("asr_end_to_user_end_ms","llm_start_to_asr_end_ms","tts_start_to_llm_start_ms","agent_speech_to_tts_start_ms"))) for t in turns]
    return tid, run, ex, tools, lat, llm
if __name__ == "__main__":
    ids = sys.argv[1:] or sorted((p.stem for p in (R/"private/runs").glob("*.json")), key=int)
    alll = []
    with ThreadPoolExecutor(6) as ex_:
        for tid, run, ex, tools, lat, llm in ex_.map(load, ids):
            alll += lat; m = re.search(r"clock shows .{0,75}", str(llm))
            print(f"\n== {tid} {run['name']} | cost {ex and ex.get('total_cost')}c dur {ex and ex.get('conversation_duration')}s | reply ms {lat} | {m.group(0) if m else 'no date seen'}")
            for t in tools: print("  ", t[0], t[1], t[2][:260])
    if alll: print(f"\nreply time over {len(alll)} turns: median {statistics.median(alll):.0f} ms, worst {max(alll)} ms")
