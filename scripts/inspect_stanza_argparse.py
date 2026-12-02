#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Get Stanza parser build_argparse
"""
from stanza.models import parser as parser_module
import inspect

# Get build_argparse function
source = inspect.getsource(parser_module.build_argparse)
print("Stanza parser build_argparse source (first 150 lines):")
lines = source.split('\n')
for i, line in enumerate(lines[:150]):
    print(line)
