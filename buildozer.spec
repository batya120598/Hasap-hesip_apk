[app]
title = Hasap
package.name = hasap
package.domain = org.batyr
source.dir = .
source.include_exts = py,png,jpg,kv,ttf
version = 0.1
requirements = python3,kivy==2.3.0,sqlite3
orientation = portrait
fullscreen = 0
android.permissions = WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
android.api = 33
android.minapi = 21
android.archs = arm64-v8a
android.accept_sdk_license = True

[buildozer]
log_level = 2
