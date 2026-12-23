"""Turn a recorded test call into docs/full-call.mp3 (whole call) and docs/demo-60s.mp3.
Usage: python scripts/make_demo.py <test id> [start_s end_s [start_s end_s ...]]
With no times it only prints the pauses, so you can choose where to cut. Needs imageio-ffmpeg."""
import pathlib
import re
import subprocess
import sys

import imageio_ffmpeg

R = pathlib.Path(__file__).resolve().parent.parent
FF = imageio_ffmpeg.get_ffmpeg_exe()
src = R / f"private/runs/{sys.argv[1]}.webm"
cuts = [float(x) for x in sys.argv[2:]]


def run(*args):
    return subprocess.run([FF, "-hide_banner", "-y", *args], capture_output=True, text=True, encoding="utf8", errors="replace").stderr


if not cuts:
    log = run("-i", str(src), "-af", "silencedetect=noise=-38dB:d=0.7", "-f", "null", "-")
    starts = re.findall(r"silence_start: ([\d.]+)", log)
    ends = re.findall(r"silence_end: ([\d.]+)", log)
    print("speech blocks:", [(round(float(a), 1), round(float(b), 1)) for a, b in zip(["0"] + ends, starts)])
    print("length", re.findall(r"time=([\d:.]+)", log)[-1:])
else:
    run("-i", str(src), "-ac", "1", "-b:a", "64k", str(R / "docs/full-call.mp3"))
    pairs = list(zip(cuts[::2], cuts[1::2]))
    parts = "".join(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.05,afade=t=out:st={b - a - 0.08:.2f}:d=0.08[a{i}];" for i, (a, b) in enumerate(pairs))
    parts += "".join(f"[a{i}]" for i in range(len(pairs))) + f"concat=n={len(pairs)}:v=0:a=1[o]"
    log = run("-i", str(src), "-filter_complex", parts, "-map", "[o]", "-ac", "1", "-b:a", "80k", str(R / "docs/demo-60s.mp3"))
    print("demo length", re.findall(r"time=([\d:.]+)", log)[-1:])
