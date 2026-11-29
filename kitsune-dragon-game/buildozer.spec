[app]
title = Mythical Fox Dragon
package.name = mythicalfoxdragon
package.domain = org.kitsune

source.dir = .
source.include_exts = py,png,jpg,jpeg,atlas,wav,ogg,mp3,ttf,json

version = 0.3

requirements = cython==3.0.11,python3,pygame==2.6.1,requests==2.32.3,urllib3==2.2.2,certifi==2024.7.4,idna==3.7,charset_normalizer==3.3.2

orientation = portrait
fullscreen = 0

android.permissions = INTERNET
android.api = 35
android.minapi = 28
android.ndk = 27
android.sdk_path = /home/runner/.buildozer/android/platform/android-sdk
android.ndk_path = /home/runner/.buildozer/android/platform/android-ndk-r27
android.accept_sdk_license = True
android.archs = arm64-v8a

p4a.bootstrap = sdl2
p4a.branch = develop

[buildozer]
log_level = 2
warn_on_root = 1
