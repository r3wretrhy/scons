#!/usr/bin/env python
#
# MIT License
#
# Copyright The SCons Foundation
#
# Permission is hereby granted, free of charge, to any person obtaining
# a copy of this software and associated documentation files (the
# "Software"), to deal in the Software without restriction, including
# without limitation the rights to use, copy, modify, merge, publish,
# distribute, sublicense, and/or sell copies of the Software, and to
# permit persons to whom the Software is furnished to do so, subject to
# the following conditions:
#
# The above copyright notice and this permission notice shall be included
# in all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY
# KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE
# WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
# NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE
# LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
# OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION
# WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

"""
Test building multiple CompilationDatabase targets in parallel (-j4).
"""

import json

import TestSCons

test = TestSCons.TestSCons()

test.write('a.c', 'int a(void) { return 1; }\n')
test.write('b.c', 'int b(void) { return 2; }\n')

test.write('SConstruct', """
env = Environment(tools=['default', 'compilation_db'])
env.Object('a.c')
env.Object('b.c')
env.CompilationDatabase('db1.json')
env.CompilationDatabase('db2.json')
env.CompilationDatabase('db3.json')
env.CompilationDatabase('db4.json')
""")

test.run(arguments='-j4 db1.json db2.json db3.json db4.json')

for name in ('db1.json', 'db2.json', 'db3.json', 'db4.json'):
    data = json.loads(test.read(name, mode='r'))
    files = sorted(entry['file'] for entry in data)
    assert files == ['a.c', 'b.c'], f"{name}: unexpected files {files}"

test.pass_test()
