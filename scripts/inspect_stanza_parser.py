#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Get Stanza parser help
"""
import sys
import io
from contextlib import redirect_stdout, redirect_stderr

# Redirect output to prevent Unicode errors
old_stdout = sys.stdout
old_stderr = sys.stderr
sys.stdout = io.StringIO()
sys.stderr = io.StringIO()

try:
    from stanza.models import parser as parser_module
    import inspect
    
    # Get parse_args function
    source = inspect.getsource(parser_module.parse_args)
    
    sys.stdout = old_stdout
    sys.stderr = old_stderr
    
    print("Stanza parser parse_args source (first 100 lines):")
    lines = source.split('\n')
    for i, line in enumerate(lines[:100]):
        print(line)
        
except Exception as e:
    sys.stdout = old_stdout
    sys.stderr = old_stderr
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
