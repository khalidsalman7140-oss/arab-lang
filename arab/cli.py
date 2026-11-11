# -*- coding: utf-8 -*-
# مشغل لغة عرب — أوامر عربية بالكامل
import json
import os
import sys
import unicodedata

from arab.interpreter import مفسر, خطأ_تشغيل, إشارة_أرجع

النسخة = '1.0.0'

مساعدة = (
    'عرب — لغة برمجة عربية مستقلة (الإصدار ' + النسخة + ')\n'
    '\n'
    '== أوامر البرامج ==\n'
    '  عرب شغل <ملف.arab>              تشغيل برنامج عربي\n'
    '  عرب افحص <ملف.arab>             فحص الأخطاء نحوياً (JSON — لإضافة VS Code)\n'
    '  عرب تفاعلي                      بيئة عرب التفاعلية\n'
    '  عرب أنشئ <اسم_المشروع>          إنشاء مشروع عربي جديد\n'
    '\n'
    '== أوامر المكتبات ==\n'
    '  عرب ثبت مكتبة <الاسم>           تثبيت مكتبة (مثل: مكتبة_المصفوفات)\n'
    '  عرب احذف مكتبة <الاسم>          حذف مكتبة\n'
    '  عرب حدث مكتبة <الاسم>           تحديث مكتبة\n'
    '  عرب اعرض المكتبات               عرض المكتبات المثبتة والمتاحة\n'
    '  عرب معلومات المكتبة <الاسم>     تفاصيل مكتبة\n'
    '  عرب تحقق من المكتبات            فحص سلامة المكتبات المثبتة\n'
    '\n'
    '== عام ==\n'
    '  عرب اعرض الإصدار                رقم إصدار اللغة\n'
    '  عرب ساعدني                      هذه الرسالة\n'
    '\n'
    'المكتبات المتاحة: ' + 'مكتبة_المصفوفات، مكتبة_البيانات، مكتبة_الرسوم، مكتبة_الصور، مكتبة_التعلم\n'
)


def _طابق_مسار(مسار):
    if os.path.exists(مسار):
        return مسار
    مطلوب = unicodedata.normalize('NFC', مسار)
    مجلد = os.path.dirname(مسار) or '.'
    base = os.path.basename(مسار)
    if os.path.isdir(مجلد):
        for اسم in os.listdir(مجلد):
            if unicodedata.normalize('NFC', اسم) == base:
                return os.path.join(مجلد, اسم)
    return مسار


def _تشغيل_ملف(مسار):
    مسار = _طابق_مسار(مسار)
    if not os.path.exists(مسار):
        print('خطأ: الملف "' + مسار + '" غير موجود', file=sys.stderr)
        return 1
    with open(مسار, 'r', encoding='utf-8') as ملف:
        مصدر = ملف.read()
    م = مفسر()
    try:
        م.نفذ_مصدر(مصدر, مسار)
    except خطأ_تشغيل as خطأ:
        print('خطأ في السطر ' + str(خطأ.سطر) + ': ' + خطأ.رسالة, file=sys.stderr)
        return 1
    except إشارة_أرجع:
        print('خطأ: "أرجع" خارج دالة', file=sys.stderr)
        return 1
    return 0


def _فحص(مسار):
    مسار = _طابق_مسار(مسار)
    نتيجة = {'أخطاء': []}
    try:
        with open(مسار, 'r', encoding='utf-8') as ملف:
            مصدر = ملف.read()
    except OSError as خطأ:
        نتيجة['أخطاء'].append({'سطر': 1, 'رسالة': 'تعذر قراءة الملف: ' + str(خطأ)})
        print(json.dumps(نتيجة, ensure_ascii=False))
        return 1
    from arab.lexer import tokenize, خطأ_معجمي
    from arab.parser import parse, خطأ_نحوي
    try:
        parse(tokenize(مصدر))
    except (خطأ_معجمي, خطأ_نحوي) as خطأ:
        نتيجة['أخطاء'].append({'سطر': خطأ.سطر, 'رسالة': خطأ.رسالة})
        print(json.dumps(نتيجة, ensure_ascii=False))
        return 1
    print(json.dumps(نتيجة, ensure_ascii=False))
    return 0


def _تفاعلي():
    print('عرب ' + النسخة + ' — اكتب سطرًا فارغًا للتنفيذ، و"خروج" للخروج.')
    م = مفسر()
    أسطر = []
    while True:
        try:
            prompt = 'عرب> ' if not أسطر else '...  '
            سطر = input(prompt)
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if سطر.strip() == 'خروج' and not أسطر:
            break
        if سطر.strip() == '' and أسطر:
            مصدر = '\n'.join(أسطر)
            أسطر = []
            try:
                م.نفذ_مصدر(مصدر, '<تفاعلي>')
            except خطأ_تشغيل as خطأ:
                print('خطأ في السطر ' + str(خطأ.سطر) + ': ' + خطأ.رسالة)
            continue
        أسطر.append(سطر)
    return 0


def _أنشئ(اسم):
    مجلد = os.path.abspath(اسم)
    os.makedirs(مجلد, exist_ok=True)
    برنامج = os.path.join(مجلد, 'الرئيسي.arab')
    with open(برنامج, 'w', encoding='utf-8') as ملف:
        ملف.write('# مشروع ' + اسم + ' — بلغة عرب\nاجعل الاسم = اسأل("ما اسمك؟ ")\nاطبع("أهلاً بك يا", الاسم)\n\nكرر 3 مرات:\n    اطبع("لغة عرب")\n')
    with open(os.path.join(مجلد, 'مشروع.json'), 'w', encoding='utf-8') as ملف:
        json.dump({'اسم': اسم, 'لغة': 'عرب', 'إصدار': النسخة}, ملف, ensure_ascii=False, indent=2)
    print('تم إنشاء المشروع في: ' + مجلد)
    print('لتشغيله: عرب شغل "' + برنامج + '"')
    return 0


def main(وسائط=None):
    وسائط = list(وسائط) if وسائط is not None else sys.argv[1:]
    if not وسائط or وسائط[0] in ('ساعدني', 'مساعدة', '--help', '-h'):
        print(مساعدة)
        return 0
    أمر = وسائط[0]

    if أمر == 'نسخة' or (أمر == 'اعرض' and len(وسائط) >= 2 and وسائط[1] == 'الإصدار'):
        print('عرب ' + النسخة)
        return 0

    if أمر == 'شغل' or أمر == 'تشغيل':
        if len(وسائط) < 2:
            print('الاستخدام: عرب شغل <ملف.arab>', file=sys.stderr)
            return 1
        return _تشغيل_ملف(وسائط[1])

    if أمر == 'افحص':
        return _فحص(وسائط[1])

    if أمر == 'تفاعلي':
        return _تفاعلي()

    if أمر == 'أنشئ' or أمر == 'جديد':
        if len(وسائط) < 2:
            print('الاستخدام: عرب أنشئ <اسم_المشروع>', file=sys.stderr)
            return 1
        return _أنشئ(وسائط[1])

    if أمر in ('ثبت', 'احذف', 'حدث', 'معلومات') and len(وسائط) >= 3 and وسائط[1] == 'مكتبة':
        from arab import pkm
        اسم_مكتبة = وسائط[2]
        return {'ثبت': pkm.ثبت, 'احذف': pkm.احذف, 'حدث': pkm.حدث, 'معلومات': pkm.معلومات}[أمر](اسم_مكتبة)

    if أمر == 'اعرض' and len(وسائط) >= 2 and وسائط[1] == 'المكتبات':
        from arab import pkm
        return pkm.اعرض()

    if أمر == 'تحقق' and len(وسائط) >= 3 and وسائط[1] == 'من' and وسائط[2] == 'المكتبات':
        from arab import pkm
        return pkm.تحقق()

    if أمر.endswith('.arab') and os.path.exists(أمر):
        return _تشغيل_ملف(أمر)

    print('أمر غير معروف: ' + ' '.join(وسائط), file=sys.stderr)
    print(مساعدة, file=sys.stderr)
    return 1
