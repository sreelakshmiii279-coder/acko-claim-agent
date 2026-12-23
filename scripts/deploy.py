"""Create or update the Bolna agent from the files in agent/.
Usage: python scripts/deploy.py [--dry-run] [--badkey]
Secrets come from .env. --badkey deploys a separate test copy with a wrong class key (test 16)."""
import json, pathlib, sys, urllib.error, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8")

def load_env():
    pairs = (l.split("=", 1) for l in (ROOT / ".env").read_text(encoding="utf8").splitlines() if "=" in l and not l.startswith("#"))
    return {k.strip(): v.strip() for k, v in pairs}

def api(method, path, key, body=None):
    req = urllib.request.Request("https://api.bolna.ai" + path, method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json", "User-Agent": "claim-agent-deploy"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        sys.exit(f"{method} {path} -> {e.code}: {e.read().decode()[:1500]}")

def build(env):
    text = lambda p: (ROOT / "agent" / p).read_text(encoding="utf8")
    prompt = text("prompt.md")
    cfg = json.loads(text("config.json"))
    tools, params = [], {}
    for f in sorted((ROOT / "agent/tools").glob("*.json")):
        raw = f.read_text(encoding="utf8")
        for k in ("CLAIM_API_TOKEN", "TRANSFER_NUMBER"):
            if "${%s}" % k in raw and not env.get(k):
                sys.exit(f"{k} is missing in .env (needed by {f.name})")
            raw = raw.replace("${%s}" % k, env.get(k, ""))
        t = json.loads(raw)
        params[t["name"]] = t.pop("value")
        tools.append(t)
    for t in cfg["tasks"]:
        tc = t["tools_config"]
        if tc.get("api_tools") == "${TOOLS}":
            tc["api_tools"] = {"tools": tools, "tools_params": params}
            langs = tc["multilingual_config"]["languages"]
            langs["en"]["system_prompt"] = prompt
            langs["hi"]["system_prompt"] = prompt + text("prompt_hi.md")
    return {"agent_config": cfg, "agent_prompts": {"task_1": {"system_prompt": prompt}}}

if __name__ == "__main__":
    env, bad = load_env(), "--badkey" in sys.argv
    if bad:
        env["CLAIM_API_TOKEN"] = "wrong-key-for-test-16"
    body = build(env)
    if bad:
        body["agent_config"]["agent_name"] += " (TEST wrong key)"
    if "--dry-run" in sys.argv:
        sys.exit(print(json.dumps(body, ensure_ascii=False, indent=1)[:3000]))
    slot = "BOLNA_AGENT_ID_BADKEY" if bad else "BOLNA_AGENT_ID"
    if env.get(slot):
        print("updated", env[slot], api("PUT", f"/v2/agent/{env[slot]}", env["BOLNA_API_KEY"], body))
    else:
        r = api("POST", "/v2/agent", env["BOLNA_API_KEY"], body)
        with open(ROOT / ".env", "a", encoding="utf8") as f:
            f.write(f"{slot}={r['agent_id']}\n")
        print("created", r)
