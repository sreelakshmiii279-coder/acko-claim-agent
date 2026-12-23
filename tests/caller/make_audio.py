"""Pre-generate the caller's lines with edge-tts (retries, 4 at a time)."""
import asyncio, hashlib, json, pathlib, edge_tts
R=pathlib.Path(__file__).resolve().parents[2]; out=R/"private/tts"; out.mkdir(parents=True,exist_ok=True)
d=json.loads((R/"tests/scenarios.json").read_text(encoding="utf8"))
VO={"en":{"m":"en-IN-PrabhatNeural","f":"en-IN-NeerjaNeural"},"hi":{"m":"hi-IN-MadhurNeural","f":"hi-IN-SwaraNeural"}}
jobs={(l,v,t) for v in "mf" for a in d["auto"] for l,t in(("en",a["say"]),("hi",a["hi"]))}
for t in d["tests"].values():
    for s in t["steps"]:
        s={"say":s} if isinstance(s,str) else s
        jobs.add((s.get("lang","en"),t["voice"],s["say"]))
    if t.get("again"): jobs.add((t["again"].get("lang","en"),t["voice"],t["again"]["say"]))
async def main():
    sem=asyncio.Semaphore(4); bad=[]
    async def one(l,v,t):
        p=out/(hashlib.md5((l+v+t).encode()).hexdigest()+".mp3")
        if p.exists() and p.stat().st_size>1000: return
        async with sem:
            for i in range(6):
                try: return await edge_tts.Communicate(t,VO[l][v]).save(str(p))
                except Exception: p.unlink(missing_ok=True); await asyncio.sleep(1+i)
        bad.append(t)
    await asyncio.gather(*(one(*j) for j in jobs)); print(len(jobs),"lines, failed:",bad)
asyncio.run(main())
