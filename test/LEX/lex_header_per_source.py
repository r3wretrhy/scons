#!/usr/bin/env python
#
# SPDX-License-Identifier: MIT
#
# Copyright The SCons Foundation

"""LEX_HEADER_FILE and LEX_TABLES_FILE expand once per source.

A substitution or callable stored on the environment must not be
replaced by the first source's path. The second lex file then keeps
its own header and tables file.
"""

import os
import sysconfig

import TestSCons
from TestCmd import IS_WINDOWS

_python_ = TestSCons._python_

test = TestSCons.TestSCons()
test.dir_fixture('fixture/lex_header_per_source')
test.file_fixture('mylex.py')

test.run(arguments=f'PYTHON={_python_}', stderr=None)


def lex_output(header, tables=None):
    # mylex.py records the options it was given, in argv order.
    text = f' -x --header-file={header}'
    if tables:
        text += f' --tables-file={tables}'
    text += ' -t'
    if IS_WINDOWS and sysconfig.get_platform() not in ('mingw',):
        text = ' --nounistd' + text
    return text


def expect_generated(src_line, out_path, header, tables=None):
    test.must_match(out_path, f'{src_line}\n{lex_output(header, tables)}\n', mode='r')
    test.must_match(header, 'lex header\n', mode='r')
    if tables:
        test.must_match(tables, 'lex table\n', mode='r')


expect_generated('ccc.l', 'ccc.c', 'ccc.hh')
expect_generated('ddd.l', 'ddd.c', 'ddd.hh')
expect_generated(
    'aaa.l',
    os.path.join('sub', 'aaa.c'),
    os.path.join('sub', 'aaa.h'),
    os.path.join('sub', 'aaa.tbl'),
)
expect_generated(
    'bbb.l',
    os.path.join('sub', 'bbb.c'),
    os.path.join('sub', 'bbb.h'),
    os.path.join('sub', 'bbb.tbl'),
)
expect_generated(
    'eee.l',
    os.path.join('sub', 'eee.c'),
    os.path.join('sub', 'eee.hpp'),
)
expect_generated(
    'fff.l',
    os.path.join('sub', 'fff.c'),
    os.path.join('sub', 'fff.hpp'),
)

test.run(arguments=f'-c PYTHON={_python_}', stderr=None)
for path in (
    'ccc.hh',
    'ddd.hh',
    os.path.join('sub', 'aaa.h'),
    os.path.join('sub', 'aaa.tbl'),
    os.path.join('sub', 'bbb.h'),
    os.path.join('sub', 'bbb.tbl'),
    os.path.join('sub', 'eee.hpp'),
    os.path.join('sub', 'fff.hpp'),
):
    test.must_not_exist(test.workpath(path))

test.pass_test()
