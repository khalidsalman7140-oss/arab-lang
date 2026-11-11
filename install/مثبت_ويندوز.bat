@echo off
chcp 65001 >nul
title مثبت لغة عرب - ARAB
echo ==========================================
echo   مرحباً بك في مثبت لغة عرب
echo   لغة البرمجة العربية المستقلة
echo   الإصدار 1.0.0
echo   المالك: المهندس خالد سلمان
echo ==========================================
echo.
set DEST=%LOCALAPPDATA%\arab-lang
if not exist "%DEST%" mkdir "%DEST%"
echo [1/4] جارٍ نسخ ملفات المحرك...
xcopy /E /I /Y "%~dp0..\*" "%DEST%" >nul
echo [2/4] جارٍ إعداد أمر "عرب"...
(
  echo @echo off
  echo python "%DEST%\arab.py" %%*
) > "%DEST%\bin\عرب.bat"
(
  echo @echo off
  echo call "%DEST%\bin\عرب.bat" %%*
) > "%DEST%\bin\arab.bat"
echo [3/4] جارٍ إضافة عرب إلى PATH...
setx PATH "%PATH%;%DEST%\bin" >nul
echo [4/4] جارٍ اختبار التثبيت...
"%DEST%\bin\عرب.bat" اعرض الإصدار
if %errorlevel%==0 (
  echo.
  echo ==========================================
  echo   تم التثبيت بنجاح!
  echo   أعد فتح الطرفية ثم اكتب: عرب ساعدني
  echo ==========================================
) else (
  echo.
  echo فشل الاختبار — تأكد من تثبيت Python 3.
)
pause
