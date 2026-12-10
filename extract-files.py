#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: Paranoid Android
# SPDX-License-Identifier: Apache-2.0
#

from extract_utils.fixups_blob import blob_fixup, blob_fixups_user_type
from extract_utils.fixups_lib import lib_fixups, lib_fixups_user_type
from extract_utils.main import ExtractUtils
from extract_utils_camera.module import ExtractUtilsCameraModule


def lib_fixup_system_ext_suffix(lib: str, partition: str, *args, **kwargs):
    return f'{lib}_{partition}' if partition == 'system_ext' else None


lib_fixups: lib_fixups_user_type = {
    **lib_fixups,
    ('libcamera_identity_shim',): lib_fixup_system_ext_suffix,
}


blob_fixups: blob_fixups_user_type = {
    'system_ext/priv-app/NTCamera/NTCamera.apk': blob_fixup()
        .apktool_patch('patches/NTCamera-C5.0.patch'),
    'system_ext/lib64/libofflineproc_jni.so': blob_fixup()
        .replace_needed('libcamera_client.so', 'libntcam_client.so')
        .add_needed('libcamera_identity_shim.so'),
    'system_ext/lib64/libntcam_client.so': blob_fixup()
        .fix_soname(),
    'vendor/etc/init/vendor.noth.hardware.camera-service.rc': blob_fixup()
        .regex_replace(r'\n\s*task_profiles NtCamAlgoCapacity', ''),
    # Keep the camera working when the phone's model or manufacturer is spoofed.
    'vendor/bin/hw/vendor.noth.hardware.camera-service': blob_fixup()
        .add_needed('libcamera_identity_shim.so'),
    'vendor/lib64/vendor.noth.hardware.camera-service-impl.so': blob_fixup()
        .add_needed('libui_shim.so'),
}  # fmt: skip


module = ExtractUtilsCameraModule(
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=[
        'vendor/nothing/frogger',
    ],
)

if __name__ == '__main__':
    ExtractUtils.device(module).run()
