#!/usr/bin/env python3
"""Lunar Lantern repo checks (no Home Assistant needed):  python3 tests/test_repo.py

1. Every YAML file parses (HA/ESPHome tags !input/!secret/!include accepted as plain values).
2. The blueprint's band logic, rendered with plain Jinja: band per value, the dead band, the night cap,
   and the brightness switch.
3. The AQI template against EPA's published breakpoints.
4. Every preset name the README and blueprint defaults use exists in wled/presets.json, or is listed as one to add.
5. SCRUB: nothing house-specific is published: no private IPs, MACs, real hostnames or domains, secrets."""
import json
import os
import re
import sys

import jinja2
import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
fails = 0


def check(name, ok):
    global fails
    print(("PASS  " if ok else "FAIL  ") + name)
    fails += 0 if ok else 1


class Loose(yaml.SafeLoader):
    pass


for tag in ("!input", "!secret", "!include", "!include_dir_named"):
    Loose.add_constructor(tag, lambda loader, node: loader.construct_scalar(node))


def files(exts):
    for d, _, fs in os.walk(ROOT):
        if "/.git" in d:
            continue
        for f in fs:
            if f.endswith(exts):
                yield os.path.join(d, f)


docs = {}
for p in files((".yaml", ".yml")):
    try:
        docs[os.path.relpath(p, ROOT)] = yaml.load(open(p, encoding="utf-8"), Loader=Loose)
        check(f"parses: {os.path.relpath(p, ROOT)}", True)
    except yaml.YAMLError as e:
        check(f"parses: {os.path.relpath(p, ROOT)} ({e})", False)

# ---- 2. band logic, rendered from the blueprint's own variables ----
bp = docs["blueprints/automation/lunar-lantern/crystal_bands.yaml"]
v = bp["variables"]
env = jinja2.Environment()
env.filters["float"] = lambda x, d=0.0: float(x) if str(x).replace(".", "", 1).lstrip("-").isdigit() else d
env.filters["int"] = lambda x, d=0: int(float(x)) if str(x).replace(".", "", 1).lstrip("-").isdigit() else d


def band(value, current="unknown", presets="b1,b2,b3,b4,b5,b6", edges="10,20,30,40,50", hyst=2.0):
    ctx = {"edges": [float(e) for e in edges.split(",")], "presets": presets.split(","), "value": value,
           "current": current, "hysteresis": hyst}
    ctx["current_band"] = int(env.from_string(v["current_band"]).render(**ctx))
    ctx["raw_band"] = int(env.from_string(v["raw_band"]).render(**ctx))
    return int(env.from_string(v["band"]).render(**ctx))


for val, want in [(0, 1), (9.9, 1), (10, 2), (25, 3), (39.9, 4), (45, 5), (50, 6), (999, 6)]:
    check(f"band({val}) == {want}", band(val) == want)
check("dead band holds b2 at 21 (edge 20 + 2)", band(21, current="b2") == 2)
check("dead band lets go at 22.5", band(22.5, current="b2") == 3)
check("dead band holds b3 at 18.5 going down", band(18.5, current="b3") == 3)
check("dead band lets go at 17.5 going down", band(17.5, current="b3") == 2)
check("an unknown current preset uses the raw band", band(21, current="whatever") == 3)

pre = v["preset"]
for night, b, want in [(False, 6, "b6"), (True, 6, "AMBER"), (True, 3, "b3"), (True, 4, "AMBER")]:
    got = env.from_string(pre).render(night=night, band=b, night_top_band=3, night_top_preset="AMBER",
                                      presets="b1,b2,b3,b4,b5,b6".split(","))
    check(f"preset night={night} band={b} -> {want}", got.strip() == want)

# brightness: the action's condition, with set_brightness off the blueprint never touches brightness
bri_t = [a for a in bp["actions"] if a["then"][0]["action"] == "light.turn_on"][0]["if"][0]["value_template"]


def bri(set_b, on=True, cur=255, night=False):
    return env.from_string(bri_t).render(
        set_brightness=set_b, night=night, day_brightness=100, night_brightness=8, crystal_light="light.c",
        is_state=lambda e, s: on and s == "on", state_attr=lambda e, a: cur).strip() == "True"


check("brightness: set at night when on and switched on", bri(True, night=True))
check("brightness: left alone at night when switched off", not bri(False, night=True))
check("brightness: left alone by day when switched off and dimmed by hand", not bri(False, cur=40))
check("brightness: left alone when already right", not bri(True, cur=255))
check("brightness: left alone when the crystal is off", not bri(True, on=False, night=True))
check("set_brightness input defaults to on", bp["blueprint"]["input"]["set_brightness"]["default"] is True)

# ---- 3. AQI against EPA breakpoints ----
aqi_t = docs["homeassistant/aqi_from_pm25.yaml"]["template"][0]["sensor"][0]["state"]
src = "sensor.air_particulate_matter_2_5_m_concentration"
aqi_env = jinja2.Environment()
aqi_env.filters["float"] = lambda x, d=0.0: float(x)
aqi_env.filters["round"] = lambda x, n=0, m="common": (int(x * 10 ** n) / 10 ** n) if m == "floor" else round(x, n)
for pm, want in [(0.0, 0), (9.0, 50), (9.1, 51), (35.4, 100), (35.5, 101), (55.4, 150), (55.5, 151),
                 (125.4, 200), (125.5, 201), (225.4, 300), (225.5, 301), (325.4, 500), (400, 500)]:
    got = aqi_env.from_string(aqi_t).render(states=lambda e, pm=pm: pm if e == src else None).strip()
    check(f"AQI(PM2.5 {pm}) == {want}", got == str(want))

# ---- 4. preset names ----
presets = {p.get("n") for p in json.load(open(os.path.join(ROOT, "wled/presets.json"))).values() if p.get("n")}
readme = open(os.path.join(ROOT, "README.md"), encoding="utf-8").read()
to_add = set(re.findall(r"Add `(\w+)`, `(\w+)` and `(\w+)` in WLED", readme)[0])
used = set(re.findall(r"`(Solid\w+(?:,Solid\w+)+)`", readme))
for group in used:
    for name in group.split(","):
        check(f"preset {name} exists or is listed to add", name in presets or name in to_add)

# ---- 5. scrub ----
PATTERNS = {
    "private IPv4": r"\b(10|192\.168|172\.(1[6-9]|2\d|3[01]))\.\d{1,3}\.\d{1,3}(\.\d{1,3})?\b",
    "MAC address": r"\b([0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}\b",
    "key-looking value": r"(key|password|token|psk)\s*[:=]\s*[\"']?[A-Za-z0-9+/=]{16,}",
}
# Your own home's words (domains, hostnames, entity ids, room and people's names) go in scratch/scrub-local.txt,
# one regex per line. It is gitignored, so the list of what must never be published is never published itself.
LOCAL = os.path.join(ROOT, "scratch", "scrub-local.txt")
if os.path.exists(LOCAL):
    words = [w.strip() for w in open(LOCAL, encoding="utf-8") if w.strip() and not w.startswith("#")]
    if words:
        PATTERNS["a word from scratch/scrub-local.txt"] = "|".join(words)
print(f"scrub: {len(PATTERNS)} pattern groups ({'with' if os.path.exists(LOCAL) else 'without'} a local list)")
for p in files((".md", ".yaml", ".yml", ".json", ".py", ".txt")):
    rel = os.path.relpath(p, ROOT)
    if rel == "tests/test_repo.py" or rel.startswith("scratch/"):
        continue
    text = open(p, encoding="utf-8").read()
    for what, pat in PATTERNS.items():
        hits = re.findall(pat, text, flags=re.I)
        check(f"scrub {rel}: no {what}", not hits)

print(f"{'ok' if not fails else 'FAILED'}: {fails} failing")
sys.exit(1 if fails else 0)
