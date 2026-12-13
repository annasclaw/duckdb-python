import sys
from collections.abc import MutableMapping

import pandas as pd
import pytest

import duckdb


class NonDictMapping(MutableMapping):
    """A Mapping that is deliberately not a dict, mirroring temporalio's _ThreadLocalSysModules."""

    def __init__(self, backing):
        self._backing = backing

    def __getitem__(self, key):
        return self._backing[key]

    def __setitem__(self, key, value):
        self._backing[key] = value

    def __delitem__(self, key):
        del self._backing[key]

    def __iter__(self):
        return iter(self._backing)

    def __len__(self):
        return len(self._backing)


@pytest.fixture
def non_dict_sys_modules():
    original = sys.modules
    sys.modules = NonDictMapping(original)
    try:
        yield original
    finally:
        sys.modules = original


def test_from_df_with_non_dict_sys_modules(non_dict_sys_modules):
    con = duckdb.connect()
    df = pd.DataFrame({'a': [1, 2, 3]})
    assert con.from_df(df).fetchall() == [(1,), (2,), (3,)]


def test_df_with_non_dict_sys_modules(non_dict_sys_modules):
    con = duckdb.connect()
    result = con.sql('select 42 as x').df()
    assert list(result.columns) == ['x']
    assert result['x'].tolist() == [42]

