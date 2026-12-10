#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0

import hashlib
from pathlib import Path
import struct
import tempfile
import unittest
import zipfile
import zlib

import patch_ntcamera as patch


class CameraProfilePatchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.apk = Path(__file__).resolve().parents[1] / "proprietary/system_ext/priv-app/NTCamera/NTCamera.apk"
        cls.engine = Path(__file__).with_name("libarcsoft_dehaze.so")
        with zipfile.ZipFile(cls.apk) as archive:
            cls.dex = archive.read("classes5.dex")

    def test_only_profile_readers_dex_version_and_checksums_change(self):
        result = patch.patch_dex(self.dex)
        allowed = set(range(4, 32))
        allowed.update(range(patch.PATCH_OFFSET, patch.PATCH_OFFSET + 8))
        allowed.update(range(patch.FEATURE_OFFSET, patch.FEATURE_OFFSET + 8))
        changed = {i for i, (old, new) in enumerate(zip(self.dex, result)) if old != new}
        self.assertTrue(changed)
        self.assertTrue(changed <= allowed)
        self.assertEqual(len(self.dex), len(result))
        self.assertEqual(result[:8], b"dex\n039\0")
        self.assertEqual(result[12:32], hashlib.sha1(result[32:]).digest())
        self.assertEqual(struct.unpack_from("<I", result, 8)[0], zlib.adler32(result[12:]) & 0xffffffff)
        self.assertEqual(patch.patch_dex(result), result)

    def test_changed_or_truncated_bytecode_is_rejected(self):
        changed = bytearray(self.dex)
        changed[-1] ^= 1
        for invalid in (changed, self.dex[:-1], b""):
            with self.assertRaises(ValueError):
                patch.patch_dex(invalid)

    def test_frogger_profile_selects_existing_frogger_string(self):
        result = patch.patch_dex(self.dex, "Frogger")
        string_ids_offset = struct.unpack_from("<I", result, 60)[0]
        for offset in (patch.PATCH_OFFSET, patch.FEATURE_OFFSET):
            string_id = struct.unpack_from("<H", result, offset + 2)[0]
            string_offset = struct.unpack_from("<I", result, string_ids_offset + string_id * 4)[0]
            self.assertEqual(result[string_offset:string_offset + 9], b"\x07Frogger\0")
        self.assertEqual(result[12:32], hashlib.sha1(result[32:]).digest())
        self.assertEqual(struct.unpack_from("<I", result, 8)[0], zlib.adler32(result[12:]) & 0xffffffff)
        self.assertEqual(patch.patch_dex(result, "Frogger"), result)
        with self.assertRaises(ValueError):
            patch.patch_dex(result, "Asteroids")

    def test_frogger_temp_disables_always_on_stabilization(self):
        # TEMP: only the Frogger profile flips the value register of the
        # FEATURE_VIDEO_STABILIZATION_ALWAYS_ON HashMap.put from v2 ("true")
        # to v3 ("false"); every other byte must match the string patches.
        result = patch.patch_dex(self.dex, "Frogger")
        self.assertEqual(
            self.dex[patch.EIS_PATCH_OFFSET:patch.EIS_PATCH_OFFSET + 6],
            patch.EIS_PATCH_ORIGINAL)
        self.assertEqual(
            result[patch.EIS_PATCH_OFFSET:patch.EIS_PATCH_OFFSET + 6],
            patch.EIS_PATCH_REPLACEMENT)
        allowed = set(range(4, 32))
        allowed.update(range(patch.PATCH_OFFSET, patch.PATCH_OFFSET + 8))
        allowed.update(range(patch.FEATURE_OFFSET, patch.FEATURE_OFFSET + 8))
        allowed.add(patch.EIS_PATCH_OFFSET + 5)
        changed = {i for i, (old, new) in enumerate(zip(self.dex, result)) if old != new}
        self.assertTrue(changed <= allowed)
        self.assertIn(patch.EIS_PATCH_OFFSET + 5, changed)
        asteroids = patch.patch_dex(self.dex)
        self.assertEqual(
            asteroids[patch.EIS_PATCH_OFFSET:patch.EIS_PATCH_OFFSET + 6],
            patch.EIS_PATCH_ORIGINAL)

    def test_frogger_apk_contains_profile_and_dehaze_engine(self):
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "camera.apk"
            patch.patch_apk(self.apk, output, self.engine, "Frogger")
            with zipfile.ZipFile(self.apk) as source, zipfile.ZipFile(output) as result:
                self.assertEqual(result.read("classes5.dex"), patch.patch_dex(self.dex, "Frogger"))
                self.assertEqual(result.read(patch.DEHAZE_MEMBER), self.engine.read_bytes())
                for name in source.namelist():
                    if name == "classes5.dex":
                        continue
                    expected = source.read(name)
                    if name.endswith(".dex"):
                        expected = patch.restore_dex_version(expected)
                    self.assertEqual(result.read(name), expected, name)

    def test_apk_preserves_other_dex_native_resources_and_manifest(self):
        digest = hashlib.sha256(self.apk.read_bytes()).digest()
        with tempfile.TemporaryDirectory() as directory:
            output = Path(directory) / "camera.apk"
            patch.patch_apk(self.apk, output, self.engine)
            with zipfile.ZipFile(self.apk) as source, zipfile.ZipFile(output) as result:
                self.assertEqual(len([n for n in result.namelist() if n.endswith(".dex")]), 8)
                for name in result.namelist():
                    if name == "classes5.dex":
                        continue
                    if name == patch.DEHAZE_MEMBER:
                        self.assertEqual(result.read(name), self.engine.read_bytes())
                        continue
                    expected = source.read(name)
                    if name.endswith(".dex"):
                        expected = patch.restore_dex_version(expected)
                    self.assertEqual(result.read(name), expected, name)
                self.assertEqual(result.read(patch.DEHAZE_MEMBER), self.engine.read_bytes())
            patch.patch_apk(output, Path(directory) / "repeated.apk", self.engine)
            with zipfile.ZipFile(Path(directory) / "repeated.apk") as repeated:
                self.assertEqual(repeated.namelist().count(patch.DEHAZE_MEMBER), 1)
        self.assertEqual(hashlib.sha256(self.apk.read_bytes()).digest(), digest)

    def test_dex_version_restoration_preserves_code_and_checksums(self):
        with zipfile.ZipFile(self.apk) as archive:
            for name in archive.namelist():
                if not name.endswith(".dex"):
                    continue
                original = archive.read(name)
                result = patch.restore_dex_version(original)
                self.assertEqual(result[:8], b"dex\n039\0", name)
                self.assertEqual(result[8:], original[8:], name)
                self.assertEqual(result[12:32], hashlib.sha1(result[32:]).digest(), name)
                self.assertEqual(struct.unpack_from("<I", result, 8)[0], zlib.adler32(result[12:]) & 0xffffffff, name)
                self.assertEqual(patch.restore_dex_version(result), result)
        for invalid in (b"", b"dex\n038\0", b"invalid"):
            with self.assertRaises(ValueError):
                patch.restore_dex_version(invalid)

    def test_source_cannot_be_overwritten(self):
        with self.assertRaises(ValueError):
            patch.patch_apk(self.apk, self.apk, self.engine)
        with self.assertRaises(ValueError):
            patch.patch_apk(self.apk, self.engine, self.engine)

    def test_unknown_dehaze_engine_is_rejected_before_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            invalid = Path(directory) / "engine.so"
            invalid.write_bytes(b"invalid")
            output = Path(directory) / "camera.apk"
            with self.assertRaises(ValueError):
                patch.patch_apk(self.apk, output, invalid)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
