# -*- coding: utf-8 -*-
# مدير مكتبات لغة عرب — تثبيت/حذف/تحديث/عرض بواجهة عربية كاملة
import importlib
import importlib.util
import json
import os
import subprocess
import sys

بيت_عرب = os.environ.get('ARAB_HOME') or os.path.join(os.path.expanduser('~'), '.عرب')
مجلد_المكتبات = os.path.join(بيت_عرب, 'مكتبات')



مصفوفات = """# -*- coding: utf-8 -*-
# مكتبة_المصفوفات — واجهة عربية فوق NumPy
import numpy as _np

def أنشئ(قائمة):
    return _np.array(قائمة)

def أصفار(شكل):
    return _np.zeros(شكل)

def أحادية(عدد):
    return _np.ones(عدد)

def عشوائية(*شكل):
    return _np.random.rand(*شكل)

def جمع(أ, ب):
    return أ + ب

def ضرب_مصفوفات(أ, ب):
    return _np.dot(أ, ب)

def شكل(مصفوفة):
    return مصفوفة.shape

def متوسط(مصفوفة):
    return float(_np.mean(مصفوفة))

def مجموع(مصفوفة):
    return float(_np.sum(مصفوفة))

def أكبر(مصفوفة):
    return float(_np.max(مصفوفة))

def أصغر(مصفوفة):
    return float(_np.min(مصفوفة))

def معكوس(مصفوفة):
    return _np.linalg.inv(مصفوفة)

def نقل(مصفوفة):
    return مصفوفة.T
"""

بيانات = """# -*- coding: utf-8 -*-
# مكتبة_البيانات — واجهة عربية فوق Pandas
import pandas as _pd

def أنشئ_جدول(بيانات):
    return _pd.DataFrame(بيانات)

def اقرأ_سي_اس_في(مسار):
    return _pd.read_csv(مسار)

def اكتب_سي_اس_في(جدول, مسار):
    جدول.to_csv(مسار, index=False)
    return مسار

def رؤوس(جدول):
    return list(جدول.columns)

def وصف(جدول):
    return جدول.describe()

def مجموع_عمود(جدول, عمود):
    return float(جدول[عمود].sum())

def متوسط_عمود(جدول, عمود):
    return float(جدول[عمود].mean())

def فرز(جدول, عمود):
    return جدول.sort_values(عمود)

def اختر_أعمدة(جدول, أعمدة):
    return جدول[أعمدة]

def صفوف(جدول, عدد=5):
    return جدول.head(عدد)
"""

رسوم = """# -*- coding: utf-8 -*-
# مكتبة_الرسوم — واجهة عربية فوق Matplotlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as _plt

def خط(س, ص, عنوان=''):
    _plt.figure()
    _plt.plot(س, ص)
    if عنوان:
        _plt.title(عنوان)
    _plt.tight_layout()
    return _plt.gcf()

def أعمدة(س, ص, عنوان=''):
    _plt.figure()
    _plt.bar(س, ص)
    if عنوان:
        _plt.title(عنوان)
    _plt.tight_layout()
    return _plt.gcf()

def دائرة(قيم, تسميات):
    _plt.figure()
    _plt.pie(قيم, labels=تسميات, autopct='%1.1f%%')
    _plt.tight_layout()
    return _plt.gcf()

def احفظ(شكل, مسار):
    شكل.savefig(مسار, dpi=100)
    return مسار
"""

صور = """# -*- coding: utf-8 -*-
# مكتبة_الصور — واجهة عربية فوق Pillow
from PIL import Image as _Image
from PIL import ImageFilter as _F

def افتح(مسار):
    return _Image.open(مسار)

def حجم(صورة):
    return صورة.size

def احفظ(صورة, مسار):
    صورة.save(مسار)
    return مسار

def غيّر_الحجم(صورة, عرض, ارتفاع):
    return صورة.resize((عرض, ارتفاع))

def رمادي(صورة):
    return صورة.convert('L')

def أدر(صورة, زاوية):
    return صورة.rotate(زاوية)

def ضبابي(صورة):
    return صورة.filter(_F.BLUR)
"""

تعلم = """# -*- coding: utf-8 -*-
# مكتبة_التعلم — واجهة عربية فوق Scikit-learn
import numpy as _np
from sklearn.linear_model import LinearRegression as _Lin


class نموذج_انحدار:
    def __init__(ذات):
        ذات._نموذج = _Lin()

    def درّب(ذات, س, ص):
        ذات._نموذج.fit(_np.array(س).reshape(-1, 1), ص)
        return ذات

    def تنبأ(ذات, قيم):
        return ذات._نموذج.predict(_np.array(قيم).reshape(-1, 1)).tolist()


def انحدار_خطي():
    return نموذج_انحدار()
"""

السجل = {
    'مكتبة_المصفوفات': {'إصدار': '1.0.0', 'وصف': 'الحساب العلمي والمصفوفات — مبنية على NumPy', 'اعتماديات': ['numpy'], 'المصدر': مصفوفات},
    'مكتبة_البيانات': {'إصدار': '1.0.0', 'وصف': 'تحليل البيانات والجداول — مبنية على Pandas', 'اعتماديات': ['pandas'], 'المصدر': بيانات},
    'مكتبة_الرسوم': {'إصدار': '1.0.0', 'وصف': 'الرسوم البيانية — مبنية على Matplotlib', 'اعتماديات': ['matplotlib'], 'المصدر': رسوم},
    'مكتبة_الصور': {'إصدار': '1.0.0', 'وصف': 'معالجة الصور — مبنية على Pillow', 'اعتماديات': ['PIL'], 'المصدر': صور},
    'مكتبة_التعلم': {'إصدار': '1.0.0', 'وصف': 'تعلم الآلة — مبنية على Scikit-learn', 'اعتماديات': ['sklearn', 'numpy'], 'المصدر': تعلم},
}


def _تأكد_مجلد():
    os.makedirs(مجلد_المكتبات, exist_ok=True)


def _مسار(اسم):
    return os.path.join(مجلد_المكتبات, اسم + '.py')


def _مسار_بطاقة(اسم):
    return os.path.join(مجلد_المكتبات, اسم + '.json')


def مثبتة(اسم):
    return os.path.exists(_مسار(اسم))


def حمّل(اسم):
    توقيع = 'arab_pkg_' + اسم
    if توقيع in sys.modules:
        return sys.modules[توقيع]
    spec = importlib.util.spec_from_file_location(توقيع, _مسار(اسم))
    وحدة = importlib.util.module_from_spec(spec)
    sys.modules[توقيع] = وحدة
    spec.loader.exec_module(وحدة)
    return وحدة


def _الاعتماديات_جاهزة(اعتماديات):
    return [س for س in اعتماديات if importlib.util.find_spec(س) is None]


def ثبت(اسم):
    if اسم not in السجل:
        print('خطأ: المكتبة "' + اسم + '" غير موجودة في السجل الرسمي.')
        print('المتاح: ' + '، '.join(sorted(السجل)))
        return 1
    _تأكد_مجلد()
    بيانات_م = السجل[اسم]
    ناقصة = _الاعتماديات_جاهزة(بيانات_م['اعتماديات'])
    if ناقصة:
        print('جارٍ تجهيز الاعتماديات الداخلية: ' + '، '.join(ناقصة) + ' ...')
        نتيجة = subprocess.run([sys.executable, '-m', 'pip', 'install', *ناقصة])
        if نتيجة.returncode != 0:
            print('فشل تجهيز الاعتماديات — تحقق من الإنترنت.')
            return 1
    with open(_مسار(اسم), 'w', encoding='utf-8') as ملف:
        ملف.write(بيانات_م['المصدر'])
    with open(_مسار_بطاقة(اسم), 'w', encoding='utf-8') as ملف:
        json.dump({'اسم': اسم, 'إصدار': بيانات_م['إصدار'], 'وصف': بيانات_م['وصف'], 'اعتماديات': بيانات_م['اعتماديات']}, ملف, ensure_ascii=False, indent=2)
    try:
        حمّل(اسم)
    except Exception as خطأ:
        os.remove(_مسار(اسم))
        print('فشل التحقق من التثبيت: ' + str(خطأ))
        return 1
    print('تم تثبيت مكتبة "' + اسم + '" الإصدار ' + بيانات_م['إصدار'] + ' بنجاح.')
    return 0


def احذف(اسم):
    if not مثبتة(اسم):
        print('المكتبة "' + اسم + '" غير مثبتة أصلاً.')
        return 1
    os.remove(_مسار(اسم))
    if os.path.exists(_مسار_بطاقة(اسم)):
        os.remove(_مسار_بطاقة(اسم))
    توقيع = 'arab_pkg_' + اسم
    if توقيع in sys.modules:
        del sys.modules[توقيع]
    print('تم حذف مكتبة "' + اسم + '".')
    return 0


def حدث(اسم):
    if not مثبتة(اسم):
        print('المكتبة "' + اسم + '" غير مثبتة — استخدم: عرب ثبت مكتبة ' + اسم)
        return 1
    return ثبت(اسم)


def اعرض():
    _تأكد_مجلد()
    print('== المكتبات المثبتة ==')
    وجدت = False
    for اسم in sorted(السجل):
        if مثبتة(اسم):
            with open(_مسار_بطاقة(اسم), encoding='utf-8') as ملف:
                بطاقة = json.load(ملف)
            print('  [مثبتة] ' + اسم + ' — ' + بطاقة['إصدار'] + ' — ' + بطاقة['وصف'])
            وجدت = True
    if not وجدت:
        print('  (لا شيء)')
    print('== المتاح للتثبيت ==')
    for اسم in sorted(السجل):
        حالة = 'مثبتة' if مثبتة(اسم) else 'غير مثبتة'
        print('  [' + حالة + '] ' + اسم + ' — ' + السجل[اسم]['وصف'])
    return 0


def معلومات(اسم):
    if اسم not in السجل:
        print('خطأ: المكتبة "' + اسم + '" غير موجودة.')
        return 1
    ب = السجل[اسم]
    print('الاسم: ' + اسم)
    print('الإصدار: ' + ب['إصدار'])
    print('الوصف: ' + ب['وصف'])
    print('الحالة: ' + ('مثبتة' if مثبتة(اسم) else 'غير مثبتة'))
    print('الاعتماديات: ' + '، '.join(ب['اعتماديات']))
    return 0


def تحقق():
    _تأكد_مجلد()
    نجاح = True
    for اسم in sorted(السجل):
        if not مثبتة(اسم):
            continue
        ناقصة = _الاعتماديات_جاهزة(السجل[اسم]['اعتماديات'])
        if ناقصة:
            print('[فاشلة] ' + اسم + ' — ناقص: ' + '، '.join(ناقصة))
            نجاح = False
            continue
        try:
            حمّل(اسم)
            print('[سليمة] ' + اسم + ' — ' + السجل[اسم]['إصدار'])
        except Exception as خطأ:
            print('[فاشلة] ' + اسم + ' — ' + str(خطأ))
            نجاح = False
    if نجاح:
        print('كل المكتبات المثبتة سليمة.')
        return 0
    return 1
