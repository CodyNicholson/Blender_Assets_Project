#!/usr/bin/env python3
"""What each art request cost, read from Claude Code's own session logs. For every request that reviewed or
gated an asset, it measures from your message to the last gate (or last review if it was never gated), and
includes any subagents that ran in between. Read-only; prints one row per request.

    python3 tools/asset_cost.py 09305775              # a session id (or its first characters), or a .jsonl path
    python3 tools/asset_cost.py 09305775 --match SK_  # only requests that touched a matching asset

USD is the API list price, for comparing runs with each other. It isn't what a subscription is billed.

Baseline, December 2026, before the blender-asset-artist subagent and asset_brief.py (request to gate only):
    character + weapon   $2.25   4.2 min   18 steps   2 reviews   577k context   (median of 10, session 09305775)
    character restyle    $2.42   3.8 min   22 steps   4 reviews                  (SK_LyraTempest, f8d527e5)
    prop                 $1.37   2.1 min   19 steps   2 reviews   220k context   (SM_Prop_Boulder, a8491b72)
Most of that is re-reading a long conversation, so the context column is the one to watch.
"""
import json
import re
import statistics
import sys
from datetime import datetime
from pathlib import Path

LOGS = Path.home() / ".claude/projects"
# $ per million tokens: input, 5-minute cache write, 1-hour cache write, cache read, output.
# From platform.claude.com/docs/en/about-claude/pricing, December 2026.
PRICES = {
    "opus-5-5": (4, 5, 8, 0.20, 20), "opus-5-6": (4, 5, 8, 0.20, 20),
    "sonnet-5-5": (2, 2.5, 4, 0.10, 10), "sonnet-5-6": (2, 2.5, 4, 0.10, 10),
    "fable-5-1": (10, 12.5, 20, 0.25, 50), "fable-5-2": (8, 10, 16, 0.20, 40),
}
RUNS = re.compile(r"python3?\s+\S*(review_sheet|gate)\.py")
ASSET = re.compile(r"\bS[MK]_[A-Za-z]\w*")


def seconds(stamp):
    return datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()


def usd(model, usage):
    price = next((p for key, p in PRICES.items() if key in (model or "")), None)
    if price is None:
        sys.exit(f"no price for model {model!r}: add it to PRICES")
    split = usage.get("cache_creation") or {}
    hour = split.get("ephemeral_1h_input_tokens", 0)
    five = usage.get("cache_creation_input_tokens", 0) - hour
    tokens = (usage.get("input_tokens", 0), five, hour, usage.get("cache_read_input_tokens", 0), usage.get("output_tokens", 0))
    return sum(n * p for n, p in zip(tokens, price)) / 1e6


def prompt_text(entry):
    """The user's typed request, or None for tool results, attachments and app messages."""
    content = entry["message"].get("content")
    if entry.get("isMeta") or entry.get("isCompactSummary"):
        return None
    if isinstance(content, list):
        if any(b.get("type") == "tool_result" for b in content if isinstance(b, dict)):
            return None
        content = " ".join(b.get("text", "") for b in content if isinstance(b, dict))
    content = " ".join((content or "").split())
    return None if not content or content.startswith(("<", "[Image:", "[Request interrupted", "Base directory for this skill")) else content


def read(path):
    """(requests, steps by reply id, runs). A step is one model reply; a run is one review_sheet.py or gate.py call."""
    requests, replies, runs, pending = [], {}, [], {}
    for line in path.open(errors="ignore"):
        try:
            entry = json.loads(line)
        except ValueError:
            continue
        message = entry.get("message")
        if not isinstance(message, dict) or not entry.get("timestamp"):
            continue
        at = seconds(entry["timestamp"])
        blocks = [b for b in message.get("content") or [] if isinstance(b, dict)]
        if entry["type"] == "assistant" and message.get("model") != "<synthetic>":
            reply = replies.setdefault(message.get("id"), {"at": at})
            reply.update(model=message.get("model"), usage=message.get("usage") or {})
            for b in blocks:
                command = str((b.get("input") or {}).get("command", "")) if b.get("type") == "tool_use" else ""
                kinds = set(RUNS.findall(command))
                if kinds:
                    pending[b["id"]] = (kinds, ASSET.findall(command))
        elif entry["type"] == "user":
            for b in blocks:
                if b.get("type") == "tool_result" and b.get("tool_use_id") in pending:
                    kinds, assets = pending.pop(b["tool_use_id"])
                    runs += [(at, kind, assets) for kind in kinds]
            text = prompt_text(entry)
            if text:
                requests.append((at, text))
    return requests, replies, runs


def find(session):
    path = Path(session).expanduser()
    if path.suffix == ".jsonl":
        return path
    found = list(LOGS.glob(f"*/{session}*.jsonl"))
    if len(found) != 1:
        sys.exit(f"{len(found)} sessions match {session!r}")
    return found[0]


def main():
    args = sys.argv[1:]
    match = ""
    if "--match" in args:
        i = args.index("--match")
        match = args[i + 1]
        del args[i:i + 2]
    if len(args) != 1 or args[0].startswith("-"):
        sys.exit(__doc__)
    path = find(args[0])
    requests, steps, runs = read(path)
    for sub in path.with_suffix("").glob("subagents/**/*.jsonl"):
        _, more_steps, more_runs = read(sub)
        steps.update(more_steps)  # Keyed by reply, so a fork's copy of the parent's replies counts once.
        runs += more_runs
    steps = list(steps.values())

    rows = []
    for (start, text), (end, _) in zip(requests, requests[1:] + [(float("inf"), "")]):
        inside = [r for r in runs if start <= r[0] < end]
        gates = [r for r in inside if r[1] == "gate"]
        assets = list(dict.fromkeys(re.sub(r"_[HL]Q$", "", a) for r in gates or inside for a in r[2]))
        if not inside or not any(match in a for a in assets):
            continue
        stop = max(r[0] for r in gates or inside)
        used = [s for s in steps if start <= s["at"] <= stop]
        context = [sum(s["usage"].get(k, 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens")) for s in used]
        rows.append((sum(usd(s["model"], s["usage"]) for s in used), (stop - start) / 60, len(used),
                     sum(r[1] == "review_sheet" for r in inside if r[0] <= stop), statistics.median(context) / 1000,
                     f"{'' if gates else '(not gated) '}{' '.join(assets)}"))
    if not rows:
        sys.exit("no art requests found in that session")
    print(f"{'USD':>6} {'min':>6} {'steps':>6} {'reviews':>8} {'context':>8}  assets")
    for cost, minutes, count, reviews, size, label in rows:
        print(f"{cost:6.2f} {minutes:6.1f} {count:6} {reviews:8} {size:7.0f}k  {label}")
    middle = [statistics.median(r[i] for r in rows) for i in range(5)]
    print(f"{middle[0]:6.2f} {middle[1]:6.1f} {middle[2]:6.0f} {middle[3]:8.0f} {middle[4]:7.0f}k  median of {len(rows)}")


main()
