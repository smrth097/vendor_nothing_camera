# Nothing Camera for Nothing Phone (4a)

This checkout adapts [Fuzail Mansuri's camera port at eb66088b](https://github.com/fuzailmansuri/vendor_nothing_camera/tree/eb66088bbbe8ef83fe507de68f05b6846932ca5f)
for Frogger. Device integration follows the [seventeen-yaap camera changes](https://github.com/fuzailmansuri/android_device_nothing_asteroids/commit/71e4ff33cc5cdf37e925688d65f018e922ae7cb0),
with the EXIF model and SDK 36 app-policy requirements checked against
[crDroid's Frogger integration](https://github.com/crdroidandroid/android_device_nothing_frogger/commit/66cfcce3751cc438ddfabccd0e2154e41cc44aed).

The build-time APK fixup selects the existing **Frogger** product and feature
maps, retains the dehaze engine, and restores stock's DEX 039 headers after
apktool rebuilt them as 035. ART rejects the APK's private interface methods
under DEX 035; normal build-time dexpreopt remains enabled. Other bytecode and
native libraries remain intact. The device's `nothing-fwk` supplies the reflected
feature constants and reads Frogger's existing vendor/SKU feature masks.

The Soong namespace imports `vendor/nothing/frogger`. Its QNN stub and 104
existing photo filters are marked `EXTRACT_ONLY` here so each installed file
and module has one owner. The camera package installs the lazy `media.offline`
service through `nothing-camera.mk`; generated vendor files can be regenerated
without losing the service.

Include `BoardConfigCamera.mk` after `hardware/nothing/config.mk` so the camera
package setting overrides the common hardware default.

Frogger's post-processing clients use Nothing's extended HIDL interface under
`vendor.qti.hardware.camera.postproc@1.0-nothing.so`. Comparison with the local
Frogger C5.0-261023-2145 dump confirms that renaming its stock interface and
fixing the SONAME reproduces the blob obtained from the
[reference vendor snapshot](https://github.com/fuzailmansuri/proprietary_vendor_nothing_asteroids/tree/e2e71b4a0b719d502d14af1dd8cb043980f02487).
Its exports cover all 32 interface symbols imported by Frogger's two clients.
Its SHA-256 is `8f291c7c27c2ad1e56cb93d565a596f96d59f59b44121c98cf635a6753f342da`.
The Asteroids portrait instruction patch does not match Frogger's library and
is omitted from the Frogger extractor.

The ten camera/zoom libraries omitted from the Frogger device blob list are
restored from [bun1a-dev's pinned Frogger vendor snapshot](https://gitlab.com/crdroidandroid/proprietary_vendor_nothing_frogger/-/commit/57c590fa8b4c140c8f1c6c6a3c4c1bd6a8f8095f).
Their byte counts and SHA-256 values match the source blobs/LFS objects. They
belong to `vendor/nothing/frogger`; its eight large camera libraries use Git
LFS. The camera policy labels the public libraries for loading in the app.
All ten also match Frogger's C5.0-261023-2145 dump byte for byte.

The extraction list maps Frogger's `Ndotfont` and `SansCJKfont` source directories
to the capitalized paths used by this port, with lowercase aliases for Frogger's
watermark node. Its Arabic watermark font is included from the same dump.
The newer APK, decision JNI, algorithm HAL and six filter files are pinned to
the upstream camera drop;
normal extraction preserves them from this checkout when using the older
Frogger dump. Refresh those pins together when updating the camera release.
The camera cleanup override accepts the current extract-utils firmware argument
and removes only extracted files, preserving the camera repository's sources.

Run `python3 -m unittest -v test_patch_ntcamera` from `app/` to check the two
profile patches, checksums, input validation and APK contents. A device test
with SELinux enforcing is still needed for capture, lenses, video and glyph
lighting.

The description below records the upstream Asteroids implementation used as
the reference. The optional BoardConfig and product includes also apply to
this Frogger checkout.

## Upstream Asteroids reference

**Assisted by LLM**

Nothing Camera (`com.nothing.camera`) for the Nothing Phone (3a) / (3a) Pro
(asteroids), as a drop-in extract-utils vendor repository.
Clone to `vendor/nothing/camera` and run `git lfs pull`.

The current drop uses Nothing OS `Asteroids_C5.0-261106-1007`, including
NTCamera **17.0.00.78.04** (version code `170007804`). The APK targets SDK 36.

## Integration

```make
# BoardConfig.mk
-include vendor/nothing/camera/BoardConfigCamera.mk

# device.mk
$(call inherit-product-if-exists, vendor/nothing/camera/nothing-camera.mk)
```

Both are optional includes, so the device still builds without this repo
(Aperture keeps working, Nothing Camera is simply absent).

## Requirements

This repo is not enough on its own. The build also needs:

- Android 17: the sepolicy uses `platform_app_36`, the domain platform signed
  apps targeting SDK 36 run in. It does not exist on older releases.
- A `libui_shim` module in the tree, linked by
  `vendor.noth.hardware.camera-service-impl.so`.
- `nothing-fwk` in the device tree with `com.nothing.NtFeaturesUtils`
  exposing the feature ids the app reads by reflection
  (`NTF_QCOM = 59`, `NTF_MTK = 60`, `NTF_PONG = 62`, `NTF_PACMAN = 63`,
  `NTF_TETRIS = 64`, `NTF_ASTEROIDS = 80`, `NTF_ASTEROIDS_PLUS = 86`,
  `NTF_IND = 88`, `NTF_JPN = 89`, `NTF_DRAGONITE = 110`,
  `NTF_BACKGROUND_RES_LIMIT = 115`, `NTF_LINEAR_VIBRATOR = 139`),
  and falling back to `ro.vendor.nothing.feature.diff.{device,plus}.Asteroids`
  when no prop exists for `Build.DEVICE`.
- The Nothing feature props, readable by `platform_app` and
  `platform_app_36` (`get_prop(..., vendor_nothing_feature_prop)`):

  ```
  ro.vendor.nothing.feature.base=0x1004458438124a040126b4247b97ffL
  ro.vendor.nothing.feature.diff.device.Asteroids=0xa80c901acc038d140ad44002d8842080L
  ro.vendor.nothing.feature.diff.plus.Asteroids=0x4000000000000000000000L
  ```

  These are the port's ODM-owned masks. Keep their device/SKU selection when
  updating; importing every stock feature bit can select Nothing OS features
  that the ROM does not implement.
- Nothing's common sepolicy, for the `vendor_ntf_file` type and
  `com.nothing.camera.postproc.IPostProcService/default` labelled
  `vendor_hal_camera_service`.
- `hal_camera_default` with its stock QTI permissions (DSP,
  `vendor_camera_prop`, postproc hwservice). No changes to the QTI vendor
  sepolicy are needed.
- The device's vendor tree (`vendor/nothing/asteroids`, imported by this
  repo's soong namespace for `libntcamcore` and friends), extracted with the
  rules below.

The device tree also needs the extract rules listed under
[Device-tree side](#device-tree-side-not-in-this-repo), all of which patch stock
blobs that belong to the device.

## Contents

| Path | |
|---|---|
| `NTCamera.apk` | stored with Git LFS (`git lfs pull` after cloning). Built from `app/Android.bp` (symlinked APK) with DEX 039 headers restored and build-time dexpreopt enabled. See `patches/NTCamera.md` for its bytecode changes. |
| `libcameradecision.so` | camera decision native library required by NTCamera on launch |
| `libofflineproc_jni` | NTCamera's JNI for `media.offline` |
| `offlineproc/` | `libofflineproc_shim`: `IOfflineProcService`/`IOfflineProcClient` (AIDL reconstructed from Nothing's `libcamera_client`, same transaction codes and vtables) plus `OfflineParameters` and `OfflineProcClient` with Nothing's object layout. `ntcam_offlineproc`: lazy `media.offline` service. |
| `libntcam_client` | system_ext client library `libofflineproc_jni` links against |
| `app/libarcsoft_dehaze.so` | compatible engine retained from the previous APK and bundled by the Asteroids genrule |
| `shims/libntcam_session_shim` | prebuilt, see below |
| `shims/libglyph_lights_shim` | wraps `vendor.qti.hardware.lights.service` (`ILights`) to expose Nothing Camera glyph light IDs `105`, `106`, and `120` via `ILightsExtension` |
| `vendor.noth.hardware.camera-service` | Nothing's algorithm HAL (`INtCamService`), run in `hal_camera_default` (QTI camera provider domain) |
| `sepolicy/` | Mirrors the stock policy for the above, plus the `platform_app`/`platform_app_36` client rules |

### Why `media.offline` exists

The JNI polls `getService("media.offline")` in an endless 500 ms loop until the
service appears. Nothing OS publishes it from cameraserver and backs it with
`/vendor/lib64/libofflinepostprocclient.so`, which Phone (3a) firmware does not
ship, so stock answers `initOffline()` with `-EINVAL` and NTCamera processes in
the camera HAL. `ntcam_offlineproc` answers the same way, and starts only while
the camera holds it.

## Updating

```sh
./extract-files.py <path to Nothing OS dump>   # regenerates makefiles too
```

Use a dump of the matching release, with `system`, `system_ext` and `vendor`.
The APK, JNI and QNN stub come from that stock dump. The stock
`system/lib64/libcamera_client.so` is copied to
`system_ext/lib64/libntcam_client.so` with its SONAME fixed; JNI's dependency
is renamed to match. The algorithm-service V1 manifest is copied from stock's
`vendor.noth.hardware.camera-service-v1.xml` to the existing module path.

Extraction applies [NTCamera-C5.0.patch](patches/NTCamera-C5.0.patch).
The APK entry records both its stock SHA1
(`8ca1c7afb3154d57f0d879520e69f4091ac9a441`) and fixed SHA1
(`5d3a69b33738e9aab66f8c5bb42e3dfec8952723`), so a stale patched APK is not
mistaken for the current input. Refresh both hashes and review the patch when
changing releases. [NTCamera.md](patches/NTCamera.md) also describes the separate
Asteroids profile fixup performed by `app/patch_ntcamera.py`. That fixup also
bundles the previous APK's dehaze engine: the new stock APK omits it even though
the dehaze wrapper changes only its build ID. Its packaged `libmpbase.so`
dependency is byte-identical to the previous APK. The engine is hash-checked
before insertion so this update preserves the existing enhancement path.

The new client library requires `libcameracompatbilityinfo` and
`lib-camera-compatibility-info-api` from Android 17. Keep the device provider's
existing postproc interface relink and session shim: updating only the APK or
replacing the shim with a sibling-device binary does not establish compatibility.

Before accepting another drop, compare native dependencies, framework lookups,
feature selection, permissions and VINTF declarations. Static extraction and
bytecode checks cannot establish working capture. On a built device with
SELinux enforcing, verify cold start, every lens, portrait, HDR/night, video,
saved output and capture while pausing/reopening the app.

## Device-tree side (not in this repo)

Add these to the device's `extract-files.py` so they survive re-extraction:

```python
lib_fixups = {
    ...
    ('libntcam_session_shim', 'libglyph_lights_shim'): lib_fixup_remove,  # modules live here, keep the device buildable without them
}

blob_fixups = {
    # Nothing extended IPostProcSession with release() under the same package
    # version, so the QTI interface library breaks the in-HAL post-processing
    # path (camerapostprocservice) for every capture. Ship Nothing's under its
    # own name and relink its users to it.
    'vendor/lib64/vendor.qti.hardware.camera.postproc@1.0-nothing.so': blob_fixup()
        .fix_soname(),
    (
        'vendor/lib64/libntofflinepostproc.so',
        'vendor/lib64/vendor.qti.hardware.camera.postproc@1.0-service-impl.so',
    ): blob_fixup()
        .replace_needed('vendor.qti.hardware.camera.postproc@1.0.so', 'vendor.qti.hardware.camera.postproc@1.0-nothing.so'),
    # Load libntcam_session_shim first: it wraps hw_get_module() and tags
    # sessions from com.nothing.camera with package_name/activity_name so
    # CamX selects the Nothing pipeline.
    'vendor/bin/hw/vendor.qti.camera.provider-service_64': blob_fixup()
        .add_needed('libntcam_session_shim.so'),
    # Load libglyph_lights_shim so NTCamera can drive glyph lights via LightsManager.
    'vendor/bin/hw/vendor.qti.hardware.lights.service': blob_fixup()
        .add_needed('libglyph_lights_shim.so'),
    # Portrait: fall back to the /data/vendor/camera calibration files.
    'vendor/lib64/camera/node/com.nothing.node.bokehhdr.so': blob_fixup()
        .binary_regex_replace(b'\xb7\x83\x5d\xf8\x77\xf1\xff\xb4', b'\xb7\x83\x5d\xf8\xb7\xf6\xff\xb4'),
}
```

and in `proprietary-files.txt`:

```
vendor/bin/hw/vendor.qti.camera.provider-service_64;DISABLE_CHECKELF
vendor/bin/hw/vendor.qti.hardware.lights.service;DISABLE_CHECKELF
vendor/lib64/libntofflinepostproc.so
vendor/lib64/vendor.qti.hardware.camera.postproc@1.0-service-impl.so
vendor/lib64/vendor.qti.hardware.camera.postproc@1.0.so:vendor/lib64/vendor.qti.hardware.camera.postproc@1.0-nothing.so
```

`DISABLE_CHECKELF` is needed because the provider's new `DT_NEEDED` lives in
this repo, outside the device's soong namespace.

## Credits

- Omkar Chandorkar - repository layout, extract-utils
  camera module and the libcamera_client shim approach, from
  [ThankYouMario/proprietary_vendor_nothing_camera@b61fb25c76](https://github.com/ThankYouMario/proprietary_vendor_nothing_camera/commit/b61fb25c762a8101420f243772b089e1b6d6c0aa)
- Fuzail Mansuri - original NT-cam port and the NTCamera bytecode
  patches,
  [9982113fcf](https://github.com/fuzailmansuri/NT-cam/commit/9982113fcf4e60ba6d4c7c76e73f1f28ce8b5ac6)
- rbnj - `libglyph_lights_shim` and repository sanitization
- Stock Nothing OS firmware (permissions, SELinux policy, reference binaries) from
  [leddaz-dump-stash/nothing_asteroids_dump@6c10386180](https://github.com/leddaz-dump-stash/nothing_asteroids_dump/tree/6c10386180c83031c983f569c3c956ebfe8a9c27)
- Current C5.0 camera drop from
  [spike0en/nothing_archive: Asteroids_C5.0-261106-1007](https://github.com/spike0en/nothing_archive/releases/tag/Asteroids_C5.0-261106-1007).
  The extracted system, system_ext, vendor and odm images matched the release's
  published SHA256 checksums.
