"""Voice files + real app = film. python3 video/build.py <work folder> <output.mp4>
Needs video/voice/<line>.wav for every line in script.py."""
import json, os, subprocess, sys, wave
import numpy as np
from script import L
H = os.path.dirname(os.path.abspath(__file__)); W, OUT = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); os.makedirs(W, exist_ok=True); R = 48000
run = lambda *a: subprocess.run(a, check=True)
sound, plan = [], []
for i, (k, say, step, head, card) in enumerate(L):
    f = f"{W}/{k}.raw"; run("ffmpeg", "-v", "error", "-y", "-i", f"{H}/voice/{k}.wav", "-ar", str(R), "-ac", "1", "-f", "f32le", f); a = np.fromfile(f, "<f4").copy()
    b = 480; e = np.sqrt((a[:len(a)//b*b].reshape(-1, b) ** 2).mean(1)); on = np.where(e > e.max() * .02)[0]; a = a[max(0, on[0] * b - 1200): on[-1] * b + 4800]; n = 480; a[:n] *= np.linspace(0, 1, n); a[-2400:] *= np.linspace(1, 0, 2400)
    a *= .1 / np.sqrt((a[np.abs(a) > .01] ** 2).mean())
    last = i == len(L) - 1; new = last or L[i + 1][3] != head; sec = .2 + len(a) / R + (1.6 if last else .6 if new else .35); sec = round(sec * 30) / 30
    x = np.zeros(round(sec * R)); x[9600:9600 + len(a)] = a[:len(x) - 9600]; sound.append(x); plan.append(dict(line=k, sec=sec, say="" if card else say, step=step, head=head, card=card))
a = (np.clip(np.concatenate(sound), -1, 1) * 32767).astype("<i2")
with wave.open(f"{W}/voice.wav", "wb") as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(R); w.writeframes(a.tobytes())
json.dump(plan, open(f"{W}/plan.json", "w"), ensure_ascii=False); json.dump([[p["line"], p["sec"]] for p in plan], open(f"{W}/timing.json", "w"))
jobs = [subprocess.Popen(["node", "--no-warnings", H + "/record.cjs", W + "/film", W + "/timing.json"]), subprocess.Popen(["node", H + "/stage.cjs", W + "/plan.json", W + "/stage"])]
if any(j.wait() for j in jobs): sys.exit("filming failed")
from PIL import Image  # full cards are saved without transparency, and ffmpeg drops frames around a change of format
for f, _ in json.load(open(W + "/stage/list.json")):
    im = Image.open(f"{W}/stage/{f}")
    if im.mode != "RGBA": im.convert("RGBA").save(f"{W}/stage/{f}", compress_level=1)
film = json.load(open(W + "/film/list.json")); first = film["open1"][0][0]; items = [(f, s) for p in plan for f, s in film.get(p["line"], [[first, p["sec"]]])]
def concat(name, items):
    with open(f"{W}/{name}.txt", "w") as o:
        for f, s in items: o.write(f"file '{W}/{name}/{f}'\nduration {s:.5f}\n")
        o.write(f"file '{W}/{name}/{items[-1][0]}'\n")
    return ["-f", "concat", "-safe", "0", "-i", f"{W}/{name}.txt"]
total = sum(p["sec"] for p in plan)
run("ffmpeg", "-v", "error", "-y", *concat("film", items), *concat("stage", json.load(open(W + "/stage/list.json"))), "-i", W + "/voice.wav", "-filter_complex",
    "[0:v]fps=30,scale=690:1493:flags=lanczos,setsar=1,pad=1080:1920:195:196[p];[1:v]fps=30,format=rgba[s];[p][s]overlay=0:0:format=auto,format=yuv420p[v];[2:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample=48000[a]",
    "-map", "[v]", "-map", "[a]", "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT)
print("seconds:", round(total, 1))
