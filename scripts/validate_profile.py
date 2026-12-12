#!/usr/bin/env python3
"""Validate profile syntax and ClientCommands coverage before building."""
from collections import Counter
import json
import os
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
PROFILE = ROOT / "zhcommandhints-profile.properties"

# Earthcomputer/clientcommands v2.16.5, plus retained aliases and the v2.17 rename.
REQUIRED_ROOTS = set("""
calias careastats cauditmixins cbook cbuildinfo ccalc ccalcstack ccallback cchess
cdebug cenchant cfunction cgamemode cgive cchorus cconnectfour cparticle cplaysound
ccrackrng ccreativetab cstopsound ctp ctellraw ctime ctitle cfindbiome cfindblock
cfind cfinditem cfish cfov cfps cgamma cgetdata cghostblock cglow chotbar ckit
clisten clook cmap cminesweeper cmote cnote cpermissionlevel cping cplayerinfo
cplugins cpos cposteffect cpredictbrushables cpredictloot crelog crender creply cr
cshrug csignsearch csnake csnap cstartup ctask ctictactoe ctooltip ctranslate
cusagetree cuuid cvar cweather cwe cwiki cwindowsize cwaypoint chat
""".split())
REQUIRED_PATHS = {
    "calias/add", "cbook/sign", "ccalc/--parse", "cchess/start",
    "cconnectfour/open", "ctictactoe/stop", "cchorus/setgoal",
    "cchorus/relative/block/--perfectly", "cchorus/absolute/block/--perfectly",
    "ccreativetab/modify", "ccreativetab/modify/add", "ccreativetab/modify/remove",
    "ccreativetab/modify/set", "ccreativetab/modify/icon", "ccreativetab/modify/rename",
    "cenchant/--simulate", "cfinditem/--all-loaded-chunks",
    "cfish/add-enchanted-goal", "cgetdata/entity", "cglow/entities/colorcode",
    "ckit/load/--override", "clook/cardinal/north", "cminesweeper/custom",
    "cmote/goobers/aye_aye_captin/bird_salute", "cparticle/force",
    "cpos/to", "crender/disable/entities", "csignsearch/regex",
    "cstartup/global/edit", "ctask/stop-all", "ctooltip/--advanced",
    "cvar/parse", "cweather/reset", "ctime/query/gametime", "ctitle/actionbar",
    "cstopsound/*",
}


def fail(message):
    raise SystemExit(f"validation failed: {message}")


def main():
    entries = {}
    keys = []
    for number, raw in enumerate(PROFILE.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith(("#", "!")):
            continue
        if "=" not in line:
            fail(f"{PROFILE.name}:{number}: missing '='")
        key, value = line.split("=", 1)
        if not key or any(char.isspace() for char in key):
            fail(f"{PROFILE.name}:{number}: invalid key {key!r}")
        if not value.strip():
            fail(f"{PROFILE.name}:{number}: blank translation")
        keys.append(key)
        entries[key] = value

    duplicates = [key for key, count in Counter(keys).items() if count > 1]
    if duplicates:
        fail("duplicate keys: " + ", ".join(sorted(duplicates)))

    roots = {key[2:] for key in keys if key.startswith("@/")}
    missing_roots = sorted(REQUIRED_ROOTS - roots)
    if missing_roots:
        fail("missing ClientCommands roots: " + ", ".join(missing_roots))
    missing_paths = sorted(path for path in REQUIRED_PATHS if path not in entries)
    if missing_paths:
        fail("missing ClientCommands branches: " + ", ".join(missing_paths))

    tree = (ROOT / "CommandTree.java").read_text(encoding="utf-8")
    match = re.search(r'Map\.entry\("ClientCommands", words\("([^"]+)"\)\)', tree)
    if not match:
        fail("ClientCommands group is missing from CommandTree.java")
    grouped = set(match.group(1).split())
    if REQUIRED_ROOTS - grouped:
        fail("roots absent from ClientCommands group: " + ", ".join(sorted(REQUIRED_ROOTS - grouped)))
    unlabelled = sorted(grouped - roots)
    if unlabelled:
        fail("grouped roots without labels: " + ", ".join(unlabelled))

    build_source = (ROOT / "build.py").read_text(encoding="utf-8")
    version_match = re.search(r"^VERSION = '([^']+)'", build_source, re.MULTILINE)
    if not version_match:
        fail("build.py has no VERSION")
    version = version_match.group(1)
    metadata = json.loads((ROOT / "fabric.mod.json").read_text(encoding="utf-8"))
    if metadata.get("version") != version:
        fail("fabric.mod.json and build.py versions differ")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    if f"releases/tag/v{version}" not in readme:
        fail("README download link does not match build version")
    if os.environ.get("GITHUB_REF_TYPE") == "tag":
        tag = os.environ.get("GITHUB_REF_NAME", "")
        if tag != f"v{version}":
            fail(f"tag {tag!r} does not match v{version}")

    print(f"OK: {len(entries)} unique labels, {len(REQUIRED_ROOTS)} ClientCommands roots, version {version}")


if __name__ == "__main__":
    main()
