[app]
title = Mythical Fox Dragon
package.name = mythicalfoxdragon
package.domain = org.kitsune

source.dir = .
source.include_exts = py,png,jpg,jpeg,atlas,wav,ogg,mp3,ttf,json

version = 0.1

requirements = cython==0.29.36,python3==3.11.7,pygame==2.5.2,requests==2.31.0,urllib3==2.0.7,certifi==2023.11.17,idna==3.6,charset_normalizer==3.3.2

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 31
android.minapi = 21
android.ndk = 25b
android.sdk_path = /home/runner/.buildozer/android/platform/android-sdk
android.ndk_path = /home/runner/.buildozer/android/platform/android-ndk-r25b
android.accept_sdk_license = True
android.archs = arm64-v8a

p4a.bootstrap = sdl2
p4a.branch = v2024.01.21

[buildozer]
log_level = 2
warn_on_root = 1
