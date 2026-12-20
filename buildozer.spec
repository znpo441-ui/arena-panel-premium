
[app]

title = ARENA PANEL PREMIUM

package.name = arenapanel

package.domain = com.arena

source.dir = .

source.include_exts = py,kv,png,jpg

version = 1.0.1

requirements = python3,kivy
android.add_src = android_src
android.extra_manifest_application_arguments = android/shizuku_provider.xml
android.gradle_dependencies = dev.rikka.shizuku:api:13.1.5, dev.rikka.shizuku:provider:13.1.5
android.enable_androidx = True
android.permissions = android.permission.INTERNET, android.permission.SYSTEM_ALERT_WINDOW

orientation = portrait

fullscreen = 0

android.api = 35
android.minapi = 21
android.ndk = 28c
android.skip_update = True

p4a.branch = v2026.05.09

[buildozer]

log_level = 2

warn_on_root = 1
