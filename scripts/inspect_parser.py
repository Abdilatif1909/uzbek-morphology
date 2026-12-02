#!/usr/bin/env python
# -*- coding: utf-8 -*-
from supar.parsers import Parser
import inspect

try:
    source = inspect.getsource(Parser.build)
    print(source[:2000])
except Exception as e:
    print(f"Error: {e}")

sig = inspect.signature(Parser.build)
print("\nSignature:", sig)
