@echo off
chcp 65001 >nul
echo جارٍ حذف لغة عرب...
rmdir /S /Q "%LOCALAPPDATA%\arab-lang" 2>nul
echo تم الحذف. يمكنك إزالة المجلد من PATH يدوياً من إعدادات النظام.
pause
