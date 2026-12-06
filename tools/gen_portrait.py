#!/usr/bin/env python3
"""Character portraits from Google's Gemini image models, in the style of the game's supplied portraits.

This is the first choice for every new or redone character portrait. The procedural renderer
(`make_art.py portraits`) is the fallback, for when the Gemini quota is used up.

    python3 tools/gen_portrait.py generate Brask [--count 2] [--model gemini-3-pro-image] [--likeness sheet.png]
                                                 [--face Seraphyne]   (a new style of an existing character)
                                                 [--ref T_Portrait_Odessa ...] [--dry-run]
    python3 tools/gen_portrait.py install Brask ../portrait-drafts/Brask/Brask_20261206-0930_1.png
    python3 tools/gen_portrait.py pending

generate  Reads the brief assets/portrait_briefs/<Name>.md, sends it with the house style rules and a few
          supplied portraits as style references, and saves each image to <workspace>/portrait-drafts/<Name>/
          (outside every repo). Tries the models in MODELS in order: a model this key can't use (quota 0)
          or whose daily quota is spent is skipped; a per-minute limit is waited out (up to 2 minutes).
          --dry-run builds the request and prints what would be sent, without contacting Gemini.
install   Squares the chosen draft and writes T_Portrait_<Name>_HQ (512) / _LQ (256) RGB PNGs into Blender
          production and Unity Resources/Art/Portraits, adds <Name> to portrait_cast.SUPPLIED and clears it
          from the pending list. A portrait Unity has never seen gets its .meta through sync_to_unity.py.
pending   Lists characters that got a fallback render while the quota was out, to regenerate later.

Exit codes: 0 done; 2 error (bad brief, API error); 3 QUOTA EXHAUSTED: every model's free quota is spent;
4 NO IMAGE MODEL: this key's tier has no quota for any image model at all (nothing to wait for). On 3 or 4, fall
back to the Blender renderer. On 3 The message says when it resets (daily quotas reset at midnight Pacific time) and the name is
added to portrait-drafts/PENDING.md. Then fall back to the Blender renderer (see Blender_Assets_Project/CLAUDE.md).

The API key is GEMINI_API_KEY from the environment, else from the workspace .env. Only that one variable is
read, and the key is never printed, logged or written anywhere.
"""
import argparse
import base64
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from zoneinfo import ZoneInfo

BLENDER_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = BLENDER_ROOT.parent
UNITY = WORKSPACE / "Ransom_Skies_Unity_Project"
BRIEFS = BLENDER_ROOT / "assets/portrait_briefs"
PRODUCTION = BLENDER_ROOT / "assets/textures/production"
UNITY_PORTRAITS = UNITY / "Assets/Game/Resources/Art/Portraits"
DRAFTS = WORKSPACE / "portrait-drafts"
PENDING = DRAFTS / "PENDING.md"
PORTRAIT_CAST = BLENDER_ROOT / "tools/blender/portrait_cast.py"
API = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"

# Best first. Each model has its own quota, so when one is spent the next may still have some left.
MODELS = [
    "gemini-3-pro-image",          # Nano Banana Pro: best at matching a reference style
    "gemini-nano-banana-2.1",      # Nano Banana 2.1
    "gemini-3.1-flash-image",      # Nano Banana 2
    "gemini-2.5-flash-image",      # Nano Banana
    "gemini-3.1-flash-lite-image", # Nano Banana 2 Lite: cheapest
]
# Supplied illustrations sent as the style to match (a mix of faces, uniforms and backgrounds).
STYLE_REFS = ["ArmadaOfficer", "Odessa", "Malakor", "Brask"]
PACIFIC = ZoneInfo("America/Los_Angeles")

HOUSE_STYLE = """You are illustrating a character portrait for the mobile steampunk sky-pirate RPG "Airships: Ransom Skies".
The attached STYLE REFERENCE images are existing portraits from the game. Match their art style exactly, but do not copy
their characters, faces, poses or backgrounds:
- Modern Western comic-book illustration: bold black ink outlines that taper, clean cel shading with one or two
  hard-edged shadow tones per material, crisp specular highlights on metal, ink hatching for folds and wrinkles.
- Rich, saturated, warm colour. Polished brass and gold with bright highlights and dark brown core shadows.
- A themed background behind the character that says where they belong, slightly darker and less detailed than the
  character, with a subtle halftone dot texture.
- Square 1:1 bust portrait cropped at mid-chest, head in the upper centre with the eyes about 35-40% down from the top,
  three-quarter view with the face turned nearly to the viewer, face well lit and never shadowed by a hat brim.
- A thin black border around the whole image. Nothing important in the outer 6% of the frame.
- The face must read clearly when the image is shrunk to 256 x 256 pixels.
- No text, letters, numbers, logos, signatures or watermarks anywhere. Not a photo, not a 3D render, not anime,
  not painterly brushwork."""


class NoImageModel(Exception):
    pass


class QuotaExhausted(Exception):
    def __init__(self, resets_at, detail):
        super().__init__(detail)
        self.resets_at, self.detail = resets_at, detail


# ---------------------------------------------------------------- key and API

def api_key():
    import os
    key = os.environ.get("GEMINI_API_KEY", "").strip()
    env = WORKSPACE / ".env"
    if not key and env.exists():
        for line in env.read_text().splitlines():
            m = re.match(r"\s*(?:export\s+)?GEMINI_API_KEY\s*=\s*(.*?)\s*$", line)
            if m:
                key = m.group(1).strip().strip('"').strip("'")
                break
    if not key:
        sys.exit("[portrait] no GEMINI_API_KEY in the environment or the workspace .env")
    return key


def scrub(text, key):
    return text.replace(key, "***") if key else text


def next_pacific_midnight(now=None):
    now = (now or dt.datetime.now(dt.timezone.utc)).astimezone(PACIFIC)
    return (now + dt.timedelta(days=1)).replace(hour=0, minute=0, second=0, microsecond=0)


def classify_429(body):
    """('unavailable'|'daily'|'minute', retry seconds or None) for a RESOURCE_EXHAUSTED reply."""
    err = body.get("error", {}) if isinstance(body, dict) else {}
    message = err.get("message", "")
    violations, retry = [], None
    for d in err.get("details", []):
        kind = d.get("@type", "")
        if kind.endswith("QuotaFailure"):
            violations += d.get("violations", [])
        elif kind.endswith("RetryInfo"):
            m = re.match(r"([\d.]+)s", d.get("retryDelay", ""))
            retry = float(m.group(1)) if m else None
    if retry is None:
        m = re.search(r"retry in ([\d.]+)\s*s", message, re.I)
        retry = float(m.group(1)) if m else None
    if any(str(v.get("quotaValue", "")) == "0" for v in violations) or re.search(r"limit:\s*0\b", message):
        return "unavailable", retry
    ids = " ".join(v.get("quotaId", "") + " " + v.get("quotaMetric", "") for v in violations) + " " + message
    if re.search(r"per\s*day|PerDay", ids, re.I):
        return "daily", retry
    return "minute", retry


def call(model, payload, key):
    req = urllib.request.Request(API.format(model=model), data=json.dumps(payload).encode(),
                                 headers={"x-goog-api-key": key, "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return 200, json.load(r)
    except urllib.error.HTTPError as e:
        raw = e.read().decode(errors="replace")
        try:
            return e.code, json.loads(raw)
        except json.JSONDecodeError:
            return e.code, {"error": {"message": raw[:500]}}


def images_in(reply):
    out, notes = [], []
    for cand in reply.get("candidates", []):
        for part in cand.get("content", {}).get("parts", []):
            blob = part.get("inlineData") or part.get("inline_data")
            if blob and blob.get("data") and not part.get("thought"):
                out.append((blob.get("mimeType") or blob.get("mime_type", "image/png"), base64.b64decode(blob["data"])))
            elif part.get("text") and not part.get("thought"):
                notes.append(part["text"].strip())
        if cand.get("finishReason") not in (None, "STOP"):
            notes.append(f"finishReason={cand.get('finishReason')}")
    if reply.get("promptFeedback", {}).get("blockReason"):
        notes.append(f"blocked: {reply['promptFeedback']['blockReason']}")
    return out, notes


# ---------------------------------------------------------------- generate

def ref_path(ref):
    p = Path(ref)
    if p.exists():
        return p
    name = ref if ref.startswith("T_Portrait_") else f"T_Portrait_{ref}"
    p = PRODUCTION / f"{name}_HQ.png"
    if not p.exists():
        sys.exit(f"[portrait] reference {ref} not found (looked for {p})")
    return p


def inline(path):
    mime = "image/jpeg" if path.suffix.lower() in (".jpg", ".jpeg") else "image/png"
    return {"inline_data": {"mime_type": mime, "data": base64.b64encode(path.read_bytes()).decode()}}


def build_payload(name, brief, refs, likeness, face=None):
    parts = [{"text": HOUSE_STYLE}, {"text": "STYLE REFERENCE images (match this art style):"}]
    parts += [inline(p) for p in refs]
    if face:
        parts.append({"text": "SAME CHARACTER: this is the character's existing portrait. Keep her or his face, skin tone, "
                              "hair, age, build and features exactly the same, so the player recognises them at once. "
                              "Change only what the brief asks for (outfit, pose, background)."})
        parts.append(inline(face))
    if likeness:
        parts.append({"text": "LIKENESS REFERENCE: the character's in-game 3D model. Use it only for costume, colours, "
                              "build and features. Do not copy its rendering style; draw in the style above."})
        parts.append(inline(likeness))
    parts.append({"text": f"CHARACTER BRIEF for {name}:\n\n{brief}\n\nDraw this character now as one square portrait."})
    return {"contents": [{"role": "user", "parts": parts}],
            "generationConfig": {"responseModalities": ["TEXT", "IMAGE"], "imageConfig": {"aspectRatio": "1:1"}}}


def generate_one(payload, models, key, log):
    """Returns (model, [(mime, bytes)]). Raises QuotaExhausted when no model has quota left."""
    daily_reset, details = None, []
    for model in models:
        for attempt in range(4):
            status, reply = call(model, payload, key)
            if status == 200:
                images, notes = images_in(reply)
                if images:
                    return model, images
                log(f"{model}: no image returned ({'; '.join(notes)[:300] or 'empty reply'})")
                if attempt >= 1:
                    break
                continue
            if status == 429:
                kind, retry = classify_429(reply)
                if kind == "unavailable":
                    details.append(f"{model}: not available on this key's tier")
                    log(details[-1])
                    break
                if kind == "daily":
                    daily_reset = next_pacific_midnight()
                    details.append(f"{model}: daily quota used up")
                    log(details[-1])
                    break
                wait = retry if retry is not None else 30
                if wait > 120 or attempt == 3:
                    details.append(f"{model}: rate limited, retry in {wait:.0f}s")
                    log(details[-1])
                    daily_reset = daily_reset or dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=wait)
                    break
                log(f"{model}: per-minute limit, waiting {wait:.0f}s")
                time.sleep(wait + 1)
                continue
            message = scrub(json.dumps(reply.get("error", reply))[:600], key)
            if status in (400, 404) and ("not found" in message.lower() or "not supported" in message.lower()):
                details.append(f"{model}: {status} not usable")
                log(f"{details[-1]}: {message}")
                break
            sys.exit(f"[portrait] {model}: HTTP {status}: {message}")
    if daily_reset is None:
        if details and all("not available on this key's tier" in d for d in details):
            raise NoImageModel()
        sys.exit("[portrait] no model produced an image:\n  " + "\n  ".join(details))
    raise QuotaExhausted(daily_reset, "; ".join(details))


def mark_pending(name, resets_at, note):
    DRAFTS.mkdir(parents=True, exist_ok=True)
    lines = [l for l in (PENDING.read_text().splitlines() if PENDING.exists() else ["# Portraits waiting for Gemini quota", ""])
             if not l.startswith(f"- {name} |")]
    when = f"quota resets {resets_at.astimezone():%Y-%m-%d %H:%M %Z}" if resets_at else "no reset: needs billing"
    lines.append(f"- {name} | {dt.date.today().isoformat()} | {when} | {note}")
    PENDING.write_text("\n".join(lines) + "\n")


def clear_pending(name):
    if PENDING.exists():
        PENDING.write_text("\n".join(l for l in PENDING.read_text().splitlines() if not l.startswith(f"- {name} |")) + "\n")


def cmd_generate(a):
    brief_file = Path(a.brief) if a.brief else BRIEFS / f"{a.name}.md"
    if not brief_file.exists():
        sys.exit(f"[portrait] write the brief first: {brief_file} (see {BRIEFS / 'README.md'})")
    brief = brief_file.read_text().strip()
    refs = [ref_path(r) for r in (a.ref or [r for r in STYLE_REFS if r != a.name])]
    likeness = Path(a.likeness) if a.likeness else None
    if likeness and not likeness.exists():
        sys.exit(f"[portrait] likeness image {likeness} not found")
    face = ref_path(a.face) if a.face else None
    payload = build_payload(a.name, brief, refs, likeness, face)
    models = [a.model] if a.model else MODELS
    if a.dry_run:
        size = len(json.dumps(payload))
        print(f"[portrait] dry run for {a.name}: brief {brief_file.relative_to(WORKSPACE)} ({len(brief)} chars)")
        print(f"  style refs: {', '.join(p.name for p in refs)}" + (f"; likeness: {likeness}" if likeness else "")
              + (f"; same character as: {face.name}" if face else ""))
        print(f"  models in order: {', '.join(models)}")
        print(f"  request: {len(payload['contents'][0]['parts'])} parts, {size / 1e6:.1f} MB; would save to {DRAFTS / a.name}")
        print(f"  key found: {'yes' if api_key() else 'no'}")
        return
    key = api_key()
    out_dir = DRAFTS / a.name
    out_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    saved = []
    for i in range(1, a.count + 1):
        try:
            model, images = generate_one(payload, models, key, lambda m: print(f"[portrait] {m}", flush=True))
        except QuotaExhausted as q:
            mark_pending(a.name, q.resets_at, q.detail)
            left = q.resets_at - dt.datetime.now(dt.timezone.utc)
            hours, minutes = divmod(max(0, int(left.total_seconds())) // 60, 60)
            for p in saved:
                print(f"[portrait] saved {p}")
            print(f"[portrait] QUOTA EXHAUSTED: {q.detail}.\n"
                  f"[portrait] It resets at {q.resets_at.astimezone():%Y-%m-%d %H:%M %Z} "
                  f"(midnight Pacific for daily quotas), in {hours}h {minutes}m. {a.name} is listed in {PENDING}.\n"
                  f"[portrait] Fall back to the Blender renderer: portrait_cast.py spec, then make_art.py portraits {a.name}.")
            sys.exit(3 if not saved else 0)
        except NoImageModel:
            mark_pending(a.name, None, "no image model on this key (free tier limit 0): needs billing on the Google project")
            print(f"[portrait] NO IMAGE MODEL: this key's tier has a quota of 0 for every Gemini image model, so there is "
                  f"nothing to wait for: image generation needs billing on the Google project (https://aistudio.google.com).\n"
                  f"[portrait] {a.name} is listed in {PENDING}. Fall back to the Blender renderer: portrait_cast.py spec, "
                  f"then make_art.py portraits {a.name}.")
            sys.exit(4)
        for j, (mime, data) in enumerate(images):
            ext = ".jpg" if "jpeg" in mime else ".png"
            path = out_dir / f"{a.name}_{stamp}_{i}{'' if j == 0 else chr(97 + j)}_{model}{ext}"
            path.write_bytes(data)
            saved.append(path)
            print(f"[portrait] saved {path}")
    (out_dir / f"{a.name}_{stamp}_prompt.md").write_text(HOUSE_STYLE + "\n\n" + brief + "\n")


# ---------------------------------------------------------------- install

def add_to_supplied(name):
    src = PORTRAIT_CAST.read_text()
    m = re.search(r"SUPPLIED = \{(.*?)\n\}", src, re.S)
    if not m:
        sys.exit("[portrait] couldn't find SUPPLIED in portrait_cast.py; add the name by hand")
    if re.search(rf'"{re.escape(name)}"', m.group(1)):
        return False
    body = m.group(1).rstrip()
    body = body + ("" if body.endswith(",") else ",") + f'\n    "{name}",'
    PORTRAIT_CAST.write_text(src[:m.start(1)] + body + src[m.end(1):])
    return True


def cmd_install(a):
    from PIL import Image
    img = Image.open(a.image).convert("RGB")
    side = min(img.size)
    left, top = (img.width - side) // 2, (img.height - side) // 2
    img = img.crop((left, top, left + side, top + side))
    needs_meta = []
    for quality, size in (("HQ", 512), ("LQ", 256)):
        small = img.resize((size, size), Image.LANCZOS)
        file = f"T_Portrait_{a.name}_{quality}.png"
        small.save(PRODUCTION / file, optimize=True)
        print(f"[portrait] wrote {PRODUCTION / file}")
        if (UNITY_PORTRAITS / f"{file}.meta").exists():
            small.save(UNITY_PORTRAITS / file, optimize=True)
            print(f"[portrait] wrote {UNITY_PORTRAITS / file} (kept its .meta)")
        else:
            needs_meta.append(file)
    if add_to_supplied(a.name):
        print(f"[portrait] added {a.name} to portrait_cast.SUPPLIED")
    clear_pending(a.name)
    if needs_meta:
        print(f"[portrait] Unity has no .meta for {', '.join(needs_meta)}; running sync_to_unity.py to make one")
        subprocess.run([sys.executable, str(BLENDER_ROOT / "tools/sync_to_unity.py"), "--textures",
                        f"T_Portrait_{a.name}"], cwd=BLENDER_ROOT, check=True)


def cmd_pending(_):
    print(PENDING.read_text() if PENDING.exists() else "[portrait] nothing pending")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("generate")
    g.add_argument("name")
    g.add_argument("--brief", help="brief file (default assets/portrait_briefs/<Name>.md)")
    g.add_argument("--count", type=int, default=1, help="how many images to ask for (each one uses quota)")
    g.add_argument("--model", help=f"one model instead of the chain ({', '.join(MODELS)})")
    g.add_argument("--ref", nargs="+", help="style references: portrait names or image paths")
    g.add_argument("--likeness", help="image of the character's 3D model (review sheet) for costume and build")
    g.add_argument("--face", help="the character's existing portrait (name or path), for a new style of the same person")
    g.add_argument("--dry-run", action="store_true", help="show the request without sending it")
    i = sub.add_parser("install")
    i.add_argument("name")
    i.add_argument("image")
    sub.add_parser("pending")
    a = ap.parse_args()
    {"generate": cmd_generate, "install": cmd_install, "pending": cmd_pending}[a.cmd](a)


if __name__ == "__main__":
    main()
