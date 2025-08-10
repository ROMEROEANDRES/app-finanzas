[app]

# (str) Title of your application
title = Gestor de Finanzas

# (str) Package name
package.name = gestorfinanzas

# (str) Package domain (needed for android/ios packaging)
package.domain = org.example

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let buildozer find them)
source.include_exts = py,png,jpg,kv,atlas

# (str) Application versioning
version = 0.1

# (list) List of modules to blacklist
# blacklist.txt

# (str) Presplash background color (for new android presplash)
# android.presplash_color = #FFFFFF

# (str) Icon of the application
# icon.filename = %(source.dir)s/data/icon.png

# (list) Permissions
android.permissions = INTERNET

# (list) Buid requirements
requirements = python3,kivy,android

# (int) Android API to use
android.api = 30

# (int) Minimum API required
android.minapi = 21

[buildozer]

# (int) Log level (0 = error, 1 = info, 2 = debug (default))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 1
