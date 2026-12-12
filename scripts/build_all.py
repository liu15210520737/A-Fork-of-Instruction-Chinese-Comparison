#!/usr/bin/env python3
"""Download compile dependencies and build every release variant from source."""
import argparse
from dataclasses import dataclass
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import time
import urllib.request
from zipfile import BadZipFile, ZipFile

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".build-cache"
MANIFEST = "https://piston-meta.mojang.com/mc/game/version_manifest_v2.json"
FABRIC_MAVEN = "https://maven.fabricmc.net"
MODMENU_MAVEN = "https://maven.terraformersmc.com/releases"
TINY_REMAPPER_VERSION = "0.11.2"
MIXIN_VERSION = "0.17.5+mixin.0.8.7"


@dataclass(frozen=True)
class Target:
    minecraft: str
    modmenu: str
    loader: str
    remap: bool = False


TARGETS = {
    "legacy": Target("1.21", "11.0.5", "0.16.10", True),
    "modern": Target("1.21.11", "17.0.1", "0.17.3", True),
    "named": Target("26.1", "18.0.2", "0.19.5"),
    "named-gui": Target("26.3", "21.0.3", "0.19.5"),
    "named-26-4": Target("26.4", "22.0.0-rc.1", "0.20.1"),
}


def download(url, destination):
    destination = Path(destination)
    if destination.is_file() and destination.stat().st_size:
        return destination
    destination.parent.mkdir(parents=True, exist_ok=True)
    temporary = destination.with_suffix(destination.suffix + ".part")
    request = urllib.request.Request(url, headers={"User-Agent": "zhcommandhints-build/1.9.1"})
    for attempt in range(1, 4):
        try:
            print(f"Downloading {url}", flush=True)
            with urllib.request.urlopen(request, timeout=90) as response, temporary.open("wb") as output:
                shutil.copyfileobj(response, output)
            temporary.replace(destination)
            return destination
        except Exception:
            temporary.unlink(missing_ok=True)
            if attempt == 3:
                raise
            time.sleep(attempt * 2)
    raise AssertionError("unreachable")


def download_json(url, destination):
    return json.loads(download(url, destination).read_text(encoding="utf-8"))


def fabric_artifact(group, artifact, version, classifier=None):
    suffix = f"-{classifier}" if classifier else ""
    relative = f"{group.replace('.', '/')}/{artifact}/{version}/{artifact}-{version}{suffix}.jar"
    return download(f"{FABRIC_MAVEN}/{relative}", CACHE / "maven" / relative)


def modmenu_artifact(version):
    relative = f"com/terraformersmc/modmenu/{version}/modmenu-{version}.jar"
    return download(f"{MODMENU_MAVEN}/{relative}", CACHE / "maven" / relative)


def java_tool(name):
    java_home = os.environ.get("JAVA_HOME")
    if java_home:
        candidate = Path(java_home) / "bin" / name
        if candidate.is_file():
            return str(candidate)
    executable = shutil.which(name)
    if not executable:
        raise RuntimeError(f"{name} was not found; install JDK 25 or set JAVA_HOME")
    return executable


def valid_intermediary_jar(path):
    try:
        with ZipFile(path) as package:
            return "net/minecraft/class_1074.class" in package.namelist()
    except (OSError, BadZipFile):
        return False


def minecraft_files(target):
    manifest = download_json(MANIFEST, CACHE / "minecraft" / "version_manifest_v2.json")
    version_entry = next((item for item in manifest["versions"] if item["id"] == target.minecraft), None)
    if version_entry is None:
        raise RuntimeError(f"Minecraft {target.minecraft} is absent from the Mojang version manifest")
    version_json = CACHE / "minecraft" / target.minecraft / "version.json"
    data = download_json(version_entry["url"], version_json)
    client = download(data["downloads"]["client"]["url"], version_json.parent / "client.jar")

    libraries = []
    for library in data.get("libraries", []):
        artifact = library.get("downloads", {}).get("artifact")
        if not artifact or not artifact.get("url") or not artifact.get("path"):
            continue
        libraries.append(download(artifact["url"], CACHE / "maven" / artifact["path"]))

    if not target.remap:
        return client, libraries

    mapped = Path(tempfile.gettempdir()) / "zhcommandhints-intermediary" / f"{target.minecraft}.jar"
    mapped.parent.mkdir(parents=True, exist_ok=True)
    if valid_intermediary_jar(mapped):
        return mapped, libraries
    intermediary = fabric_artifact("net.fabricmc", "intermediary", target.minecraft)
    mappings = version_json.parent / "mappings.tiny"
    if not mappings.is_file():
        with ZipFile(intermediary) as package:
            mappings.write_bytes(package.read("mappings/mappings.tiny"))
    remapper = fabric_artifact("net.fabricmc", "tiny-remapper", TINY_REMAPPER_VERSION, "fat")
    # Remap on a regular local filesystem; some network mounts reject NIO zip writes.
    mapped.unlink(missing_ok=True)
    subprocess.run([
        java_tool("java"), "-jar", str(remapper), str(client), str(mapped),
        str(mappings), "official", "intermediary",
    ], check=True)
    if not valid_intermediary_jar(mapped):
        raise RuntimeError("Tiny Remapper produced an invalid intermediary JAR")
    return mapped, libraries


def load_build_module():
    spec = importlib.util.spec_from_file_location("zhcommandhints_build", ROOT / "build.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def validate_jar(path, version, minecraft_dependency, loader, java_version):
    with ZipFile(path) as package:
        if package.testzip() is not None:
            raise RuntimeError(f"Corrupt JAR: {path}")
        names = set(package.namelist())
        required = {
            "fabric.mod.json", "zhcommandhints.mixins.json", "zhcommandhints-profile.properties",
            "assets/zhcommandhints/icon.png", "local/zhcommandhints/CommandTree.class",
            "local/zhcommandhints/ArgumentLabels.class",
            "local/zhcommandhints/mixin/CommandListMixin.class",
        }
        missing = required - names
        if missing:
            raise RuntimeError(f"{path.name} is missing: {', '.join(sorted(missing))}")
        metadata = json.loads(package.read("fabric.mod.json"))
        if metadata["version"] != version:
            raise RuntimeError(f"Wrong mod version in {path.name}: {metadata['version']}")
        if metadata["depends"]["minecraft"] != minecraft_dependency:
            raise RuntimeError(f"Wrong Minecraft dependency in {path.name}")
        if metadata["depends"]["fabricloader"] != f">={loader}":
            raise RuntimeError(f"Wrong Fabric Loader dependency in {path.name}")
        if metadata["depends"]["java"] != f">={java_version}":
            raise RuntimeError(f"Wrong Java dependency in {path.name}")
        class_data = package.read("local/zhcommandhints/CommandLabels.class")
        expected_major = 44 + java_version
        if int.from_bytes(class_data[6:8], "big") != expected_major:
            raise RuntimeError(f"Wrong Java bytecode version in {path.name}")
        profile = package.read("zhcommandhints-profile.properties").decode("utf-8")
        for key in ("@/ccalc", "@/cfinditem", "@/ctictactoe", "cstopsound/*",
                    "@//set", "@/worldedit", "/brush/paint/forest", "/schem/save/-f"):
            if f"{key}=" not in profile:
                raise RuntimeError(f"{path.name} does not contain {key}")


def build_variant(name, module):
    target = TARGETS[name]
    print(f"\n=== Building {name} with Minecraft {target.minecraft} ===", flush=True)
    minecraft, libraries = minecraft_files(target)
    classpath = [
        minecraft,
        modmenu_artifact(target.modmenu),
        fabric_artifact("net.fabricmc", "fabric-loader", target.loader),
        fabric_artifact("net.fabricmc", "sponge-mixin", MIXIN_VERSION),
        *libraries,
    ]
    subprocess.run([
        "python3", str(ROOT / "build.py"), name,
        "--classpath", os.pathsep.join(map(str, classpath)),
        "--javac", java_tool("javac"),
    ], cwd=ROOT, check=True)
    label, minecraft_dependency, _ = module.VARIANTS[name]
    output = ROOT / "dist" / f"zh-command-hints-{module.VERSION}-mc{label}.jar"
    validate_jar(output, module.VERSION, minecraft_dependency, target.loader, 21 if target.remap else 25)
    print(f"OK: {output} ({output.stat().st_size:,} bytes)", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("variants", nargs="*", choices=TARGETS)
    args = parser.parse_args()
    module = load_build_module()
    for name in args.variants or TARGETS:
        build_variant(name, module)
    print("\nAll requested variants built and validated.")


if __name__ == "__main__":
    main()
