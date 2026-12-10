#!/usr/bin/env python3
# SPDX-FileCopyrightText: 2026 Paranoid Android
# SPDX-License-Identifier: Apache-2.0

import argparse
import hashlib
import os
from pathlib import Path
import struct
import zipfile
import zlib


# shortcut: pinned C5.0 bytecode, refresh this patch when the camera APK changes.
DEX_SHA256 = "4f4ef741ef88751b9eadc56cffbab1b0b772d8903d9b3d87931c5e9cd6e98310"
PATCHED_DEX_SHA256 = "bbb32e6c084307656e0fea45ac3dc31677abae8641388f0d75d82f4c11a53a4c"
PATCH_OFFSET = 5734104
ORIGINAL = bytes.fromhex("7120a86427000c07")
# ProductConfig.<clinit>: use the existing "Asteroids" string instead of ro.product.device.
REPLACEMENT = bytes.fromhex("1a07971b00000000")
# FeatureConfigParser.initPropertyValue: keep ConfigMapAsteroids[Plus] selection.
FEATURE_OFFSET = 5690478
FEATURE_ORIGINAL = bytes.fromhex("7120a86432000c02")
FEATURE_REPLACEMENT = bytes.fromhex("1a02971b00000000")
# TEMP (Frogger only): ConfigMapFrogger.<clinit> HashMap.put for
# FEATURE_VIDEO_STABILIZATION_ALWAYS_ON. The regs halfword 0x0210 selects
# v0/v1/v2, where v2 holds "true" and v3 holds "false" at that point.
# Changing the value register to v3 stores "false" instead, so the app does
# not force the Morpho EIS pipeline for every video. On the 2026-12-10
# device log MorphoEISWrapper failed on every front-camera frame
# (fillSensorData() no OIS data!, hme_dsp_process error) and video
# recording failed/hung. Remove this when the EIS sensor-data feed works.
EIS_PATCH_OFFSET = 5795366
EIS_PATCH_ORIGINAL = bytes.fromhex("6e301a8c1002")
EIS_PATCH_REPLACEMENT = bytes.fromhex("6e301a8c1003")
PROFILES = {
    "Asteroids": (REPLACEMENT, FEATURE_REPLACEMENT, PATCHED_DEX_SHA256),
    "Frogger": (
        bytes.fromhex("1a07112e00000000"),
        bytes.fromhex("1a02112e00000000"),
        "6c757b44109d75c9dd6b2f7671f3c3634b6333014fbe8cfe853f45e1255a77a4",
    ),
}
# C5.0 omits the engine; its dehaze wrapper differs from our previous APK only by build ID.
DEHAZE_SHA256 = "f26695afd804a162932796b709f153e870d9e9fafc454b3f456bf960ff80e086"
DEHAZE_MEMBER = "lib/arm64-v8a/libarcsoft_dehaze.so"


def restore_dex_version(data):
    # Apktool rebuilt stock DEX 039 as 035, which rejects private interface methods in ART.
    if data[:8] == b"dex\n035\0":
        return b"dex\n039\0" + data[8:]
    if data[:8] != b"dex\n039\0":
        raise ValueError("Unexpected NTCamera DEX version")
    return data


def patch_dex(data, device="Asteroids"):
    if device not in PROFILES:
        raise ValueError(f"Unsupported camera profile: {device}")
    replacement, feature_replacement, expected_digest = PROFILES[device]
    digest = hashlib.sha256(data).hexdigest()
    if digest == expected_digest:
        return data
    if (digest != DEX_SHA256
            or data[PATCH_OFFSET:PATCH_OFFSET + 8] != ORIGINAL
            or data[FEATURE_OFFSET:FEATURE_OFFSET + 8] != FEATURE_ORIGINAL
            or (device == "Frogger"
                and data[EIS_PATCH_OFFSET:EIS_PATCH_OFFSET + 6] != EIS_PATCH_ORIGINAL)):
        raise ValueError("NTCamera bytecode changed; refresh the device patch")

    patched = bytearray(restore_dex_version(data))
    patched[PATCH_OFFSET:PATCH_OFFSET + 8] = replacement
    patched[FEATURE_OFFSET:FEATURE_OFFSET + 8] = feature_replacement
    if device == "Frogger":
        patched[EIS_PATCH_OFFSET:EIS_PATCH_OFFSET + 6] = EIS_PATCH_REPLACEMENT
    patched[12:32] = hashlib.sha1(patched[32:]).digest()
    struct.pack_into("<I", patched, 8, zlib.adler32(patched[12:]) & 0xffffffff)
    if hashlib.sha256(patched).hexdigest() != expected_digest:
        raise ValueError("NTCamera device patch produced unexpected bytecode")
    return bytes(patched)


def resolve_source(source):
    src = Path(source)
    if src.exists():
        return src
    if src.is_symlink():
        target = os.readlink(source)
        for anchor in [Path.cwd(), Path(__file__).resolve()]:
            anchor_str = str(anchor)
            if "/out/" in anchor_str:
                root = Path(anchor_str.split("/out/")[0])
                candidate = (root / src.parent / target).resolve()
                if candidate.exists():
                    return candidate
    return src


def patch_apk(source, output, dehaze_library, device="Asteroids"):
    source = resolve_source(source)
    if Path(output).resolve() in (Path(source).resolve(), Path(dehaze_library).resolve()):
        raise ValueError("Camera inputs must remain unchanged")
    engine = Path(dehaze_library).read_bytes()
    if hashlib.sha256(engine).hexdigest() != DEHAZE_SHA256:
        raise ValueError("Unexpected dehaze engine; review its camera compatibility")
    with zipfile.ZipFile(source) as original:
        dex = patch_dex(original.read("classes5.dex"), device)
        has_engine = DEHAZE_MEMBER in original.namelist()
        if has_engine and original.read(DEHAZE_MEMBER) != engine:
            raise ValueError("NTCamera already contains a different dehaze engine")
        with zipfile.ZipFile(output, "w") as patched:
            patched.comment = original.comment
            for member in original.infolist():
                name = member.filename
                # android_app_import signs the generated APK with the platform certificate.
                if name.startswith("META-INF/") and (
                    name == "META-INF/MANIFEST.MF"
                    or name.endswith((".SF", ".RSA", ".DSA", ".EC"))
                ):
                    continue
                content = dex if name == "classes5.dex" else original.read(name)
                if name.endswith(".dex"):
                    content = restore_dex_version(content)
                patched.writestr(member, content)
            if not has_engine:
                # Match the stock wrapper's ZIP packaging; android_app_import aligns/signs it.
                member = original.getinfo("lib/arm64-v8a/libdehaze.so")
                added = zipfile.ZipInfo(DEHAZE_MEMBER, member.date_time)
                added.compress_type = member.compress_type
                added.external_attr = member.external_attr
                patched.writestr(added, engine)


def main():
    parser = argparse.ArgumentParser(description="Keep NTCamera on the vendor product profile")
    parser.add_argument("source")
    parser.add_argument("output")
    parser.add_argument("dehaze_library")
    parser.add_argument("--device", choices=PROFILES, default="Asteroids")
    args = parser.parse_args()
    patch_apk(args.source, args.output, args.dehaze_library, args.device)


if __name__ == "__main__":
    main()
