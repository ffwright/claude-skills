#!/usr/bin/env python3
"""Turn a status JSON file into one self-contained HTML page.

    python3 status_page.py status.example.json status.html

status.example.json shows the format. "title" and "updated" are required; a section left out of the file is left off the
page. Leave out "machine" and the script measures this computer instead. Standard library only.
"""
import html
import json
import os
import shutil
import sys
from pathlib import Path

STATES = {"working": "Working", "waiting": "Waits for you", "stopped": "Stopped", "quiet": "Quiet"}

CSS = """
:root{--bg:#f6f7f4;--card:#fff;--ink:#1c2420;--mute:#59645e;--line:#d9ded9;--ok:#2f6f4f;--warn:#9a5b00;--bad:#b3261e;
color-scheme:light dark}
@media(prefers-color-scheme:dark){:root{--bg:#141816;--card:#1d2320;--ink:#ecf0ed;--mute:#a3afa8;--line:#36403a;
--ok:#7cc79f;--warn:#e9b15c;--bad:#ff9a90}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,sans-serif}
main{max-width:900px;margin:0 auto;padding:32px 20px 48px}
h1{font-size:28px;line-height:1.2;margin:0}
h2{font-size:18px;margin:32px 0 10px}
p{margin:4px 0}
.mute{color:var(--mute)}
.ask{margin:0;padding:0;list-style:none;border:1px solid var(--line);border-radius:8px;background:var(--card)}
.ask li{padding:14px 16px}
.ask li+li{border-top:1px solid var(--line)}
.facts{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,260px),1fr));gap:0 32px}
.bar{height:8px;border-radius:4px;background:var(--line);margin:6px 0 14px;overflow:hidden}
.bar i{display:block;height:100%}
.ok{color:var(--ok)}.warn{color:var(--warn)}.bad{color:var(--bad)}
.bar .ok,.bar .warn,.bar .bad{background:currentColor}
.wrap{overflow-x:auto}
table{border-collapse:collapse;width:100%}
th,td{text-align:left;vertical-align:top;padding:10px 16px 10px 0;border-bottom:1px solid var(--line)}
thead th{color:var(--mute);font-size:14px;font-weight:500}
tbody th,.state{white-space:nowrap}
.state{font-weight:600}
"""


def esc(value):
    return html.escape(str(value))


def level(percent):
    return "bad" if percent >= 90 else "warn" if percent >= 70 else "ok"


def measure():
    """Load (where the system has it), cores and free disk on this computer."""
    found = {"disk_free_gb": round(shutil.disk_usage(Path.home()).free / 1e9), "cores": os.cpu_count() or 1}
    if hasattr(os, "getloadavg"):
        found["load"] = round(os.getloadavg()[0], 1)
    return found


def waiting(items):
    if not items:
        return "<h2>Waiting for you</h2><p>Nothing.</p>"
    rows = "".join(
        f"<li><strong>{esc(i['question'])}</strong><p>Recommendation: {esc(i['recommendation'])}</p>"
        f"<p class='mute'>Holds up {esc(i['holds_up'])}</p></li>"
        for i in items
    )
    return f"<h2>Waiting for you</h2><ul class='ask'>{rows}</ul>"


def usage(items):
    bars = ""
    for i in items:
        used = max(0, min(100, float(i["used_percent"])))
        bars += (
            f"<div>{esc(i['name'])}: <strong>{used:.0f}% used</strong>"
            f"<div class='bar'><i class='{level(used)}' style='width:{used:.0f}%'></i></div>"
            f"<p class='mute'>Resets {esc(i['resets'])}</p></div>"
        )
    return f"<h2>Usage</h2><div class='facts'>{bars}</div>"


def machine(m):
    facts = [f"{esc(m['disk_free_gb'])} GB of disk free"]
    if "load" in m:
        busy = "Busy" if float(m["load"]) > float(m["cores"]) else "Fine"
        facts.insert(0, f"{busy}: load {esc(m['load'])} on {esc(m['cores'])} cores")
    return f"<h2>This computer</h2><p>{'. '.join(facts)}.</p>"


def groups(items):
    colour = {"working": "ok", "waiting": "warn", "stopped": "bad", "quiet": "mute"}
    rows = ""
    for g in items:
        if g["state"] not in STATES:
            raise ValueError(f"group {g['name']!r}: state must be one of {', '.join(STATES)}, not {g['state']!r}")
        rows += (
            f"<tr><th scope='row'>{esc(g['name'])}</th><td class='state {colour[g['state']]}'>{STATES[g['state']]}</td>"
            f"<td>{esc(g['now'])}</td><td>{esc(g['next'])}</td></tr>"
        )
    head = "<tr><th>Group</th><th>State</th><th>Now</th><th>Next</th></tr>"
    return f"<h2>Groups</h2><div class='wrap'><table><thead>{head}</thead><tbody>{rows}</tbody></table></div>"


def page(data):
    parts = [f"<h1>{esc(data['title'])}</h1><p class='mute'>Updated {esc(data['updated'])}</p>"]
    if "summary" in data:
        parts.append(f"<p>{esc(data['summary'])}</p>")
    if "waiting" in data:
        parts.append(waiting(data["waiting"]))
    if "groups" in data:
        parts.append(groups(data["groups"]))
    if "release_turn" in data:
        parts.append(f"<h2>Release turn</h2><p>{esc(data['release_turn'])}</p>")
    if "usage" in data:
        parts.append(usage(data["usage"]))
    parts.append(machine(data.get("machine") or measure()))
    return (
        "<!DOCTYPE html><html lang='en-GB'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        f"<title>{esc(data['title'])} status</title><style>{CSS}</style></head>"
        f"<body><main>{''.join(parts)}</main></body></html>\n"
    )


def main(args):
    if len(args) != 2:
        print("usage: status_page.py <status.json> <page.html>", file=sys.stderr)
        return 64
    try:
        result = page(json.loads(Path(args[0]).read_text(encoding="utf-8")))
    except KeyError as missing:
        print(f"status page: {args[0]} has no {missing}; nothing was written", file=sys.stderr)
        return 1
    except (OSError, ValueError) as error:
        print(f"status page: {error}; nothing was written", file=sys.stderr)
        return 1
    Path(args[1]).write_text(result, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
