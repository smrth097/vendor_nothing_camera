#
# Automatically generated file. DO NOT MODIFY
#

PRODUCT_SOONG_NAMESPACES += \
    vendor/nothing/camera

PRODUCT_COPY_FILES += \
    vendor/nothing/camera/proprietary/system/etc/sysconfig/nothing-hiddenapi-package-allowlist.xml:$(TARGET_COPY_OUT_SYSTEM)/etc/sysconfig/nothing-hiddenapi-package-allowlist.xml \
    vendor/nothing/camera/proprietary/system_ext/etc/permissions/privapp-permissions-NTCamera.xml:$(TARGET_COPY_OUT_SYSTEM_EXT)/etc/permissions/privapp-permissions-NTCamera.xml \
    vendor/nothing/camera/proprietary/vendor/etc/camera/Arabicfont/NotoNaskhArabic.ttf:$(TARGET_COPY_OUT_VENDOR)/etc/camera/Arabicfont/NotoNaskhArabic.ttf \
    vendor/nothing/camera/proprietary/vendor/etc/camera/NdotFont/Ndot-55.otf:$(TARGET_COPY_OUT_VENDOR)/etc/camera/NdotFont/Ndot-55.otf \
    vendor/nothing/camera/proprietary/vendor/etc/camera/Robotofont/Roboto-55.ttf:$(TARGET_COPY_OUT_VENDOR)/etc/camera/Robotofont/Roboto-55.ttf \
    vendor/nothing/camera/proprietary/vendor/etc/camera/SansCJKFont/NotoSansCJK.ttc:$(TARGET_COPY_OUT_VENDOR)/etc/camera/SansCJKFont/NotoSansCJK.ttc \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/amber/config.json:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/amber/config.json \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/amber/content.json:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/amber/content.json \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/amber/effect_content.json:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/amber/effect_content.json \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/amber/filter.png:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/amber/filter.png \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/amber/filter_effect3.fs:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/amber/filter_effect3.fs \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/amber/filter_effect3.vs:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/amber/filter_effect3.vs \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/amber/params.json:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/amber/params.json \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/analog/config.json:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/analog/config.json \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/analog/content.json:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/analog/content.json \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/analog/effect_content.json:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/analog/effect_content.json \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/analog/filter.png:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/analog/filter.png \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/analog/filter_effect3.fs:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/analog/filter_effect3.fs \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/analog/filter_effect3.vs:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/analog/filter_effect3.vs \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/analog/params.json:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/analog/params.json \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/chrome/config.json:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/chrome/config.json \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/chrome/content.json:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/chrome/content.json \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/chrome/effect_content.json:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/chrome/effect_content.json \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/chrome/filter.png:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/chrome/filter.png \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/chrome/filter_effect3.fs:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/chrome/filter_effect3.fs \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/chrome/filter_effect3.vs:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/chrome/filter_effect3.vs \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/chrome/params.json:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/chrome/params.json \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/disco/disco-lut.png:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/disco/disco-lut.png \
    vendor/nothing/camera/proprietary/vendor/etc/camera/filter/disco/disco.png:$(TARGET_COPY_OUT_VENDOR)/etc/camera/filter/disco/disco.png \
    vendor/nothing/camera/proprietary/vendor/etc/init/vendor.noth.hardware.camera-service.rc:$(TARGET_COPY_OUT_VENDOR)/etc/init/vendor.noth.hardware.camera-service.rc

PRODUCT_PACKAGES += \
    libcameradecision \
    vendor.noth.hardware.camera-V1-ndk \
    vendor.noth.hardware.camera-service-impl \
    libntcam_client \
    libofflineproc_jni \
    vendor.noth.hardware.camera-service.xml \
    vendor.noth.hardware.camera-service

PRODUCT_PACKAGES += \
    vendor_etc_camera_Ndotfont_Ndot-55_otf \
    vendor_etc_camera_SansCJKfont_NotoSansCJK_ttc
