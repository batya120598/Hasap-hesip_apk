[app]
title = Hasap
package.name = hasap
package.domain = org.batyr
source.dir = .
source.include_exts = py,png,jpg,kv,ttf
version = 0.1
requirements = hostpython3==3.11.5,python3==3.11.5,kivy==2.3.0,sqlite3
orientation = portrait
fullscreen = 0
android.permissions = WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.api = 33
android.minapi = 21
android.archs = arm64-v8a, armeabi-v7a
android.accept_sdk_license = True
p4a.branch = v2024.01.21
[buildozer]
log_level = 2
