[app]

title = Mythical Fox Dragon
package.name = mythicalfoxdragon
package.domain = org.kitsune

source.dir = .
source.include_exts = py,png,jpg,jpeg,atlas,wav,ogg,mp3,ttf,json

version = 0.1

requirements = python3==3.11.10,pygame==2.6.0,urllib3,certifi,idna,charset-normalizer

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

[buildozer]

log_level = 2
warn_on_root = 1
