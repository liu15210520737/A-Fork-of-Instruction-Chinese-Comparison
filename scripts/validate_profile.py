#!/usr/bin/env python3
"""Validate profile syntax and third-party command coverage before building."""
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

# EngineHub/WorldEdit 7.4.6: all registered roots, aliases and declared subcommands.
WORLDEDIT_REQUIRED_ROOTS = set("""
worldedit we schematic schem /schematic /schem snapshot snap superpickaxe pickaxe sp brush br
/brush /br tool biomelist biomels biomeinfo /setbiome /replacebiome chunkinfo listchunks
delchunks /copy /cut /paste /rotate /flip /mirror clearclipboard /revolve /limit /timeout /fast
/perf /reorder /drawsel /world /watchdog gmask /gmask toggleplace /toggleplace placement
/placement searchitem /searchitem /l /search /registry /hcyl /cyl /cone /hsphere /sphere
forestgen pumpkins /feature /structure /hpyramid /pyramid /generate /gen /g /generatebiome
/genbiome /gb undo /undo redo /redo clearhistory /clearhistory unstuck ! ascend asc descend desc
ceil thru jumpto j up /set /line /curve /replace /re /rep /overlay /center /middle /naturalize
/walls /faces /outline /smooth /snowsmooth /move /stack /regen /deform /hollow /forest /flora
/update cs .s /pos /pos1 /pos2 /hpos1 /hpos2 /chunk /wand toggleeditwand /contract /shift
/outset /inset /trim /size /count /distr /sel ; /desel /deselect restore /restore none selwand
/selwand navwand /navwand info tree repl cycler floodfill flood deltree farwand lrbuild /lrbuild
/ , mask material /material range size tracemask /fill /fillr /drain fixlava /fixlava fixwater
/fixwater removeabove /removeabove removebelow /removebelow removenear /removenear replacenear
/replacenear snow /snow thaw /thaw green /green extinguish /ex /ext /extinguish ex ext butcher
remove rem rement /calculate /calc /eval /evaluate /solve /help
""".split())
WORLDEDIT_REQUIRED_PATHS = {
    "/brush/apply/forest", "/brush/apply/item", "/brush/apply/set",
    "/brush/biome", "/brush/biome/-c", "/brush/butcher",
    "/brush/butcher/-a", "/brush/butcher/-b", "/brush/butcher/-f",
    "/brush/butcher/-g", "/brush/butcher/-n", "/brush/butcher/-p",
    "/brush/butcher/-r", "/brush/butcher/-t", "/brush/butcher/-w",
    "/brush/c", "/brush/c/-h", "/brush/clipboard",
    "/brush/clipboard/-a", "/brush/clipboard/-b", "/brush/clipboard/-e",
    "/brush/clipboard/-m", "/brush/clipboard/-o", "/brush/clipboard/-v",
    "/brush/copy", "/brush/copy/-a", "/brush/copy/-b",
    "/brush/copy/-e", "/brush/copy/-m", "/brush/copy/-o",
    "/brush/copy/-v", "/brush/cyl", "/brush/cyl/-h",
    "/brush/cylinder", "/brush/cylinder/-h", "/brush/deform",
    "/brush/deform/-o", "/brush/deform/-r", "/brush/dilate",
    "/brush/erode", "/brush/ex", "/brush/extinguish",
    "/brush/feature", "/brush/forest", "/brush/grav",
    "/brush/grav/-h", "/brush/gravity", "/brush/gravity/-h",
    "/brush/heightmap", "/brush/heightmap/-e", "/brush/heightmap/-f",
    "/brush/heightmap/-r", "/brush/kill", "/brush/kill/-a",
    "/brush/kill/-b", "/brush/kill/-f", "/brush/kill/-g",
    "/brush/kill/-n", "/brush/kill/-p", "/brush/kill/-r",
    "/brush/kill/-t", "/brush/kill/-w", "/brush/lower",
    "/brush/morph", "/brush/none", "/brush/paint/forest",
    "/brush/paint/item", "/brush/paint/set", "/brush/raise",
    "/brush/s", "/brush/s/-h", "/brush/set",
    "/brush/smooth", "/brush/snow", "/brush/snow/-s",
    "/brush/snowsmooth", "/brush/snowsmooth/-l", "/brush/snowsmooth/-m",
    "/brush/sphere", "/brush/sphere/-h", "/brush/splat",
    "/brush/splatter", "/brush/unbind", "/chunk/-c",
    "/chunk/-s", "/cone/-h", "/copy/-b",
    "/copy/-e", "/copy/-m", "/curve/-h",
    "/cut/-b", "/cut/-e", "/cut/-m",
    "/cyl/-h", "/deform/-c", "/deform/-l",
    "/deform/-o", "/deform/-r", "/desel/-d",
    "/deselect/-d", "/distr/-c", "/distr/-d",
    "/distr/-m", "/distr/-p", "/drain/-w",
    "/drawsel/off", "/drawsel/on", "/expand/vert",
    "/fast/off", "/fast/on", "/g/-c",
    "/g/-h", "/g/-o", "/g/-r",
    "/gb/-c", "/gb/-h", "/gb/-o",
    "/gb/-r", "/gen/-c", "/gen/-h",
    "/gen/-o", "/gen/-r", "/genbiome/-c",
    "/genbiome/-h", "/genbiome/-o", "/genbiome/-r",
    "/generate/-c", "/generate/-h", "/generate/-o",
    "/generate/-r", "/generatebiome/-c", "/generatebiome/-h",
    "/generatebiome/-o", "/generatebiome/-r", "/green/-f",
    "/help/-p", "/help/-s", "/hsphere/-r",
    "/inset/-h", "/inset/-v", "/l/-b",
    "/l/-i", "/l/-p", "/line/-h",
    "/move/-a", "/move/-b", "/move/-e",
    "/move/-m", "/move/-s", "/outset/-h",
    "/outset/-v", "/paste/-a", "/paste/-b",
    "/paste/-e", "/paste/-m", "/paste/-n",
    "/paste/-o", "/paste/-s", "/paste/-v",
    "/perf/-h", "/perf/off", "/perf/on",
    "/placement/max", "/placement/min", "/placement/player",
    "/placement/pos1", "/placement/world", "/pos/-s",
    "/pyramid/-h", "/regen/-b", "/regen/-c",
    "/registry/-p", "/reorder/fast", "/reorder/multi",
    "/reorder/none", "/replacebiome/-p", "/revolve/-b",
    "/revolve/-e", "/revolve/-m", "/revolve/-r",
    "/schem/all", "/schem/all/-d", "/schem/all/-n",
    "/schem/all/-p", "/schem/d", "/schem/delete",
    "/schem/f", "/schem/formats", "/schem/list",
    "/schem/list/-d", "/schem/list/-n", "/schem/list/-p",
    "/schem/listformats", "/schem/load", "/schem/ls",
    "/schem/ls/-d", "/schem/ls/-n", "/schem/ls/-p",
    "/schem/save", "/schem/save/-f", "/schem/share", "/search/-b",
    "/search/-i", "/search/-p", "/searchitem/-b",
    "/searchitem/-i", "/searchitem/-p", "/sel/-d",
    "/sel/convex", "/sel/cuboid", "/sel/cyl",
    "/sel/ellipsoid", "/sel/extend", "/sel/poly",
    "/sel/polyextend", "/sel/sphere", "/setbiome/-p",
    "/size/-c", "/snow/-s", "/snowsmooth/-l",
    "/snowsmooth/-m", "/sphere/-h", "/sphere/-r",
    "/stack/-a", "/stack/-b", "/stack/-e",
    "/stack/-m", "/stack/-r", "/stack/-s",
    "/wand/-n", "/watchdog/active", "/watchdog/inactive",
    ";/-d", "biomeinfo/-p", "biomeinfo/-t",
    "biomelist/-p", "biomels/-p", "butcher/-a",
    "butcher/-b", "butcher/-f", "butcher/-g",
    "butcher/-n", "butcher/-p", "butcher/-r",
    "butcher/-t", "butcher/-w", "ceil/-f",
    "ceil/-g", "delchunks/-o", "green/-f",
    "listchunks/-p", "placement/max", "placement/min",
    "placement/player", "placement/pos1", "placement/world",
    "searchitem/-b", "searchitem/-i", "searchitem/-p",
    "snapshot/after", "snapshot/before", "snapshot/list",
    "snapshot/list/-p", "snapshot/sel", "snapshot/use",
    "snow/-s", "superpickaxe/area", "superpickaxe/recur",
    "superpickaxe/recursive", "superpickaxe/single", "tool/cycler",
    "tool/deltree", "tool/farwand", "tool/flood",
    "tool/floodfill", "tool/info", "tool/lrbuild",
    "tool/navwand", "tool/none", "tool/repl",
    "tool/selwand", "tool/stacker", "tool/tree",
    "tool/unbind", "up/-f", "up/-g",
    "worldedit/cui", "worldedit/help", "worldedit/help/-p",
    "worldedit/help/-s", "worldedit/reload", "worldedit/report",
    "worldedit/report/-p", "worldedit/trace", "worldedit/trace/active",
    "worldedit/trace/inactive", "worldedit/tz", "worldedit/ver",
    "worldedit/version",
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
    missing_we_roots = sorted(WORLDEDIT_REQUIRED_ROOTS - roots)
    if missing_we_roots:
        fail("missing WorldEdit roots: " + ", ".join(missing_we_roots))
    missing_we_paths = sorted(path for path in WORLDEDIT_REQUIRED_PATHS if path not in entries)
    if missing_we_paths:
        fail("missing WorldEdit branches or options: " + ", ".join(missing_we_paths))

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
    we_match = re.search(r'Map\.entry\("WorldEdit", words\("([^"]+)"\)\)', tree)
    if not we_match:
        fail("WorldEdit group is missing from CommandTree.java")
    we_grouped = set(we_match.group(1).split())
    if we_grouped != WORLDEDIT_REQUIRED_ROOTS:
        fail("WorldEdit group differs from the upstream root coverage set")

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

    print(f"OK: {len(entries)} unique labels, {len(REQUIRED_ROOTS)} ClientCommands roots, "
          f"{len(WORLDEDIT_REQUIRED_ROOTS)} WorldEdit roots, version {version}")


if __name__ == "__main__":
    main()
