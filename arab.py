# -*- coding: utf-8 -*-
#!/usr/bin/env python3
# نقطة الدخول الرسمية للغة عرب
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from arab.cli import main

if __name__ == '__main__':
    sys.exit(main())
