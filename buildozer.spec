[app]
title = Kargo Rota
package.name = kargorota
package.domain = com.kargorota
source.dir = .
source.include_exts = py,png,jpg,kv,atlas,json,db
version = 0.2.0

requirements = python3,kivy==2.3.0,sqlite3,requests,urllib3,certifi,charset-normalizer,idna

orientation = portrait
fullscreen = 0

android.permissions = INTERNET,ACCESS_NETWORK_STATE,ACCESS_FINE_LOCATION,ACCESS_COARSE_LOCATION
android.api = 33
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True
android.archs = arm64-v8a, armeabi-v7a
android.allow_backup = True

[buildozer]
log_level = 2
warn_on_root = 0
