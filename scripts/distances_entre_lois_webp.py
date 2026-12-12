"""Render an animated WebP of "Distances entre lois.html" for the README.

The page itself does the maths and the drawing. This script only drives it:
it copies the HTML into a temp folder, adds a capture stylesheet and a small
hook to set the sliders from outside, opens it in headless Edge over the
Chrome DevTools Protocol, walks through a storyboard of cases and grabs one
screenshot per frame. Pillow then assembles the frames into an animated WebP.

Run from the project root, with basic_env:
    python scripts/distances_entre_lois_webp.py            # full render
    python scripts/distances_entre_lois_webp.py --preview DIR  # a few PNG frames only
"""

import argparse
import asyncio
import base64
import io
import json
import math
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

import websockets
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "Distances entre lois.html"
OUT = ROOT / "Asset" / "Distances entre lois.webp"
EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
PORT = 9333

VIEW_W = 1000      # CSS px, width of the captured page
SCALE = 1          # device pixel ratio of the screenshots
FPS = 12.5         # frame rate of the moving parts
QUALITY = 80       # WebP quality (lossy)

# One caption per case: (pill label, title, explanation). Kept short, French like the page.
CASES = [
    ("Translation", "Translation.",
     "Q<sub>θ</sub> s'éloigne de P. W₁ et W₂ croissent comme |θ|, "
     "alors que JS plafonne à log 2 et TV à 1 dès que les supports se séparent."),
    ("Quasi-Diracs", "Quasi-Diracs.",
     "σ tombe à 0.12. KL explose en θ²/2σ², JS et TV restent bloquées sauf tout près de θ = 0. "
     "Seule Wasserstein garde un gradient, c'est l'argument des WGAN."),
    ("Bimodale", "Bimodale contre unimodale.",
     "P a deux modes, Q<sub>θ</sub> un seul. KL et W₂ visent la moyenne (θ = 0) et couvrent les deux modes. "
     "JS, TV et MMD préfèrent se poser sur un mode."),
    ("Sinkhorn ε", "Régularisation ε de Sinkhorn.",
     "Plus ε grandit, plus le plan de transport s'étale vers P ⊗ Q (ici deux taches). "
     "Grâce au débiaisage, √S<sub>ε</sub> reste presque égal à W₂."),
]

START = dict(preset="shift", sig=0.6, k=2.0, th=0.0)

# Storyboard: (case, kind, seconds, targets).
#   set  : jump to a state and hold it (no fade)
#   hold : keep the current state on screen
#   move : interpolate the targets with a sine ease-in-out
#   cut  : jump to a state through a cross-fade (used when P changes shape)
# k is the index of the epsilon slider, eps = 0.05 * 2**k (k in [0, 6]).
TIMELINE = [
    (0, "set", 1.4, START),
    (0, "move", 2.6, dict(th=4.0)),
    (0, "hold", 1.0, {}),
    (0, "move", 1.2, dict(th=2.5)),
    (1, "hold", 0.8, {}),
    (1, "move", 2.0, dict(sig=0.12)),
    (1, "hold", 1.2, {}),
    (1, "move", 3.2, dict(th=-2.5)),
    (1, "hold", 1.0, {}),
    (2, "cut", 0.5, dict(preset="bi", sig=0.6, th=0.0)),
    (2, "hold", 1.2, {}),
    (2, "move", 1.6, dict(th=2.0)),
    (2, "hold", 0.9, {}),
    (2, "move", 2.6, dict(th=-2.0)),
    (2, "hold", 0.9, {}),
    (2, "move", 1.4, dict(th=0.0)),
    (3, "hold", 0.8, {}),
    (3, "move", 2.2, dict(k=6.0)),
    (3, "hold", 1.2, {}),
    (3, "move", 1.6, dict(k=0.0)),
    (3, "hold", 1.0, {}),
    (0, "cut", 0.5, START),   # back to the first frame, so the loop is seamless
]

CAPTURE_CSS = """
.band{padding:16px 20px!important}
.band+.band{padding-top:0!important}
h1,.lede,section h2,section:nth-of-type(3),section:nth-of-type(4){display:none!important}
.top{margin-top:0!important;grid-template-columns:minmax(0,1.75fr) minmax(0,1fr)!important}
.grid{grid-template-columns:repeat(4,minmax(0,1fr))!important;margin-top:0!important}
#cap{display:grid;gap:8px;margin:0 0 14px}
#cap .steps{display:flex;gap:8px;align-items:center}
#cap .steps span{font-size:13px;font-weight:500;padding:3px 12px;border-radius:14px;border:1px solid var(--rule);color:var(--mute);background:var(--panel)}
#cap .steps span.on{background:var(--q);border-color:var(--q);color:#fff}
#cap .steps i{margin-left:auto;font-style:normal;font-size:13px;color:var(--mute)}
#cap .ct{font-size:16px;line-height:1.4;color:var(--mute);min-height:2.8em}
#cap .ct b{color:var(--ink);font-weight:600;font-size:17px;margin-right:4px}
"""

CAPTURE_JS = """
window.__init=caps=>{
 const $=id=>document.getElementById(id);
 for(const id of ['th','sig','eps'])$(id).step='any';
 const cap=document.createElement('div');cap.id='cap';
 cap.innerHTML='<div class="steps">'+caps.map((c,i)=>`<span>${i+1} · ${c[0]}</span>`).join('')+
  '<i>Comparer les distances entre lois</i></div><div class="ct"></div>';
 document.querySelector('.wrap').prepend(cap);
 window.__caps=caps;return true;
};
window.__set=o=>{
 const A=window.__api,st=A.st,$=id=>document.getElementById(id);
 let heavy=false;
 if('preset' in o&&o.preset!==st.preset){st.preset=o.preset;heavy=true}
 if('sig' in o&&o.sig!==st.sig){st.sig=o.sig;heavy=true}
 if('k' in o){const e=0.05*2**o.k;if(e!==st.eps){st.eps=e;heavy=true}$('eps').value=o.k}
 if('th' in o)st.th=o.th;
 $('th').value=st.th;$('sig').value=st.sig;
 A.markPreset();A.syncLabels();
 $('epsv').textContent='ε = '+(+st.eps.toPrecision(2));
 if(heavy)A.full();else{A.computeCurrent();A.drawAll()}
 if('c' in o){
  const c=window.__caps[o.c];
  document.querySelectorAll('#cap .steps span').forEach((s,i)=>s.classList.toggle('on',i===o.c));
  document.querySelector('#cap .ct').innerHTML=`<b>${c[1]}</b>${c[2]}`;
 }
 return true;
};
"""

HOOK_MARK = "syncLabels();full();"
HOOK = HOOK_MARK + "window.__api={st,full,computeCurrent,drawAll,syncLabels,markPreset,EPS,cur:()=>cur,curves:()=>curves};"


def build_capture_html(folder: Path) -> Path:
    """Copy the page with the capture stylesheet and the hook. The original file is untouched."""
    html = SRC.read_text(encoding="utf-8")
    if html.count(HOOK_MARK) != 1:
        raise SystemExit(f"Hook marker {HOOK_MARK!r} not found exactly once in {SRC.name}, update HOOK_MARK.")
    html = html.replace(HOOK_MARK, HOOK)
    html = html.replace("</style>", CAPTURE_CSS + "</style>", 1)
    html = html.replace("</body>", f"<script>{CAPTURE_JS}</script></body>", 1)
    path = folder / "capture.html"
    path.write_text(html, encoding="utf-8")
    return path


def ease(t: float) -> float:
    """Sine ease-in-out: gentle enough to read the curves while the parameter moves."""
    t = max(0.0, min(1.0, t))
    return 0.5 - 0.5 * math.cos(math.pi * t)


class CDP:
    """Minimal Chrome DevTools Protocol client: one request at a time, events ignored."""

    def __init__(self, ws):
        self.ws = ws
        self.next_id = 0

    async def call(self, method: str, **params):
        self.next_id += 1
        msg_id = self.next_id
        await self.ws.send(json.dumps({"id": msg_id, "method": method, "params": params}))
        while True:
            msg = json.loads(await self.ws.recv())
            if msg.get("id") == msg_id:
                if "error" in msg:
                    raise RuntimeError(f"{method}: {msg['error']}")
                return msg["result"]

    async def js(self, expression: str, await_promise: bool = False):
        res = await self.call("Runtime.evaluate", expression=expression,
                              returnByValue=True, awaitPromise=await_promise)
        if "exceptionDetails" in res:
            raise RuntimeError(f"JS error: {res['exceptionDetails']}")
        return res["result"].get("value")

    async def shot(self) -> Image.Image:
        res = await self.call("Page.captureScreenshot", format="png")
        return Image.open(io.BytesIO(base64.b64decode(res["data"]))).convert("RGB")


def page_ws_url(timeout: float = 20.0) -> str:
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/list", timeout=2) as r:
                for target in json.load(r):
                    if target.get("type") == "page":
                        return target["webSocketDebuggerUrl"]
        except OSError:
            pass
        time.sleep(0.3)
    raise SystemExit("Headless Edge did not answer on the DevTools port.")


async def open_page(cdp: CDP, url: str):
    await cdp.call("Emulation.setDeviceMetricsOverride", width=VIEW_W, height=600,
                   deviceScaleFactor=SCALE, mobile=False)
    await cdp.call("Page.navigate", url=url)
    for _ in range(200):
        ready = await cdp.js("document.readyState==='complete'&&!!window.__api")
        if ready:
            break
        await asyncio.sleep(0.1)
    else:
        raise SystemExit("The page did not finish loading.")
    await cdp.js("document.fonts.ready.then(()=>true)", await_promise=True)
    await cdp.js(f"__init({json.dumps([list(c) for c in CASES], ensure_ascii=False)})")
    await cdp.js("__set({c:0})")
    await asyncio.sleep(0.3)
    height = await cdp.js("Math.ceil(document.documentElement.scrollHeight)")
    await cdp.call("Emulation.setDeviceMetricsOverride", width=VIEW_W, height=height,
                   deviceScaleFactor=SCALE, mobile=False)
    await asyncio.sleep(0.3)
    return height


def plan_frames():
    """Expand the storyboard into a list of steps: (state dict, caption, duration ms, fade_frames)."""
    state = dict(START)
    steps = []
    frame_ms = 1000 / FPS
    for case, kind, seconds, targets in TIMELINE:
        if kind in ("set", "hold"):
            state.update(targets)
            steps.append((dict(state), case, seconds * 1000, 0))
        elif kind == "cut":
            state.update(targets)
            steps.append((dict(state), case, frame_ms, max(1, round(seconds * FPS))))
        elif kind == "move":
            start = {key: state[key] for key in targets}
            n = max(2, round(seconds * FPS))
            for f in range(1, n + 1):
                u = ease(f / n)
                for key, end in targets.items():
                    state[key] = end if f == n else start[key] + (end - start[key]) * u
                steps.append((dict(state), case, frame_ms, 0))
        else:
            raise ValueError(kind)
    return steps


async def render(preview: Path | None, tmp: Path):
    url = build_capture_html(tmp).as_uri()
    edge = subprocess.Popen([
        EDGE, "--headless=new", f"--remote-debugging-port={PORT}",
        f"--user-data-dir={tmp / 'profile'}", "--no-first-run", "--no-default-browser-check",
        "--hide-scrollbars", "about:blank",
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        async with websockets.connect(page_ws_url(), max_size=None) as ws:
            cdp = CDP(ws)
            height = await open_page(cdp, url)
            print(f"Page ready, capture size {VIEW_W * SCALE}x{height * SCALE}", flush=True)
            steps = plan_frames()
            if preview:
                return await render_preview(cdp, steps, preview)
            return await render_full(cdp, steps)
    finally:
        edge.terminate()
        edge.wait(timeout=10)


async def render_preview(cdp: CDP, steps, out_dir: Path):
    """Save the last frame of each case as PNG, plus the curves of the bimodal case."""
    out_dir.mkdir(parents=True, exist_ok=True)
    picks = {}
    for idx, (state, case, _, _) in enumerate(steps):
        picks[case] = idx
    picks_list = sorted(set(picks.values()) | {0, len(steps) // 6})
    for idx in picks_list:
        state, case, _, _ = steps[idx]
        await cdp.js(f"__set({json.dumps({**state, 'c': case})})")
        path = out_dir / f"frame_{idx:03d}_case{case}.png"
        (await cdp.shot()).save(path)
        cur = await cdp.js("(()=>{const c=__api.cur();return {w1:c.w1,w2:c.w2,sk:c.sk,mmd:c.mmd,kl:c.kl,js:c.js,tv:c.tv}})()")
        print(path, {k: round(v, 3) for k, v in cur.items()}, state, flush=True)
    await cdp.js(f"__set({json.dumps(dict(preset='bi', sig=0.6, k=2.0, th=0.0))})")
    curves = await cdp.js("__api.curves()")
    print("Bimodal curves, theta of the minimum per distance:")
    for key, pts in curves.items():
        th, val = min(pts, key=lambda p: p[1])
        print(f"  {key:4s} min {val:.3f} at theta {th:+.1f}")
    print(f"{len(steps)} steps planned, about {sum(s[2] for s in steps) / 1000:.1f} s of animation")


async def render_full(cdp: CDP, steps):
    frames, durations = [], []
    t0 = time.time()
    total = len(steps)
    for idx, (state, case, ms, fade) in enumerate(steps, start=1):
        await cdp.js(f"__set({json.dumps({**state, 'c': case})})")
        img = await cdp.shot()
        if fade and frames:
            prev = frames[-1]
            for f in range(1, fade):
                frames.append(Image.blend(prev, img, ease(f / fade)))
                durations.append(round(1000 / FPS))
        frames.append(img)
        durations.append(round(ms))
        if idx % 10 == 0 or idx == total:
            el = time.time() - t0
            eta = el / idx * (total - idx)
            print(f"[{time.strftime('%H:%M:%S')}] frame {idx:3d}/{total}  "
                  f"elapsed {el:5.1f} s  eta {eta:5.1f} s", flush=True)
    # The last step fades back into the first state: drop its final frame, frame 0 shows it.
    frames.pop()
    durations.pop()
    print(f"Encoding {len(frames)} frames into WebP ...", flush=True)
    OUT.parent.mkdir(exist_ok=True)
    frames[0].save(OUT, save_all=True, append_images=frames[1:], duration=durations,
                   loop=0, quality=QUALITY, method=6)
    size = OUT.stat().st_size / 1e6
    print(f"Saved {OUT} ({size:.2f} MB, {len(frames)} frames, {sum(durations) / 1000:.1f} s)")


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--preview", metavar="DIR", type=Path,
                        help="save a few PNG frames into DIR and stop")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="distances_webp_", ignore_cleanup_errors=True) as tmp:
        asyncio.run(render(args.preview, Path(tmp)))


if __name__ == "__main__":
    main()
