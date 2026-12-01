[app]

# اسم التطبيق
title = حاسبة المثلث

# اسم الحزمة (أحرف إنجليزية صغيرة بدون مسافات)
package.name = trianglecalc

# نطاق الحزمة
package.domain = org.example

# مجلد المصدر وامتدادات الملفات المضمّنة
source.dir = .
source.include_exts = py,png,jpg,kv,atlas

# إصدار التطبيق
version = 0.1

# المكتبات المطلوبة لتشغيل التطبيق
requirements = python3,kivy

# إعدادات الاتجاه والواجهة
orientation = portrait
fullscreen = 0

# إعدادات أندرويد
android.api = 33
android.minapi = 21
android.ndk = 25b
android.accept_sdk_license = True
android.archs = arm64-v8a, armeabi-v7a

[buildozer]

# مستوى السجل (0 = أقل، 1 = متوسط، 2 = مفصل)
log_level = 2

# تحذير عند التشغيل بصلاحيات الجذر (root)
warn_on_root = 1
