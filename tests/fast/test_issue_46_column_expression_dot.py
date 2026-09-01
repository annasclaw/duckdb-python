"""Regression test for duckdb/duckdb-python#46

ColumnExpression should treat single-arg string as a literal column name,
so dotted identifiers like 'b.a' resolve to a single column reference
instead of being parsed as schema.column.
"""
import duckdb


def test_column_expression_dotted_name():
    rel = duckdb.sql('select * from values (1, 2), (3, 4) df(a, "b.a")')
    # Before fix: BinderException "Referenced table 'b' not found"
    # After fix: returns the column literally named "b.a"
    res = rel.select(duckdb.ColumnExpression("b.a")).fetchall()
    assert res == [(2,), (4,)], f"unexpected: {res!r}"


def test_column_expression_simple_name_still_works():
    """Single-arg simple identifier must still resolve as before."""
    rel = duckdb.sql("select 1 as a, 2 as b, 3 as c")
    assert rel.select(duckdb.ColumnExpression("a")).fetchall() == [(1,)]
    assert rel.select(duckdb.ColumnExpression("c")).fetchall() == [(3,)]


def test_column_expression_multi_arg_qualified():
    """Multi-arg form still produces a qualified reference."""
    rel = duckdb.sql("select 1 as a, 2 as b")
    # 1-arg -> literal column name "a"
    assert rel.select(duckdb.ColumnExpression("a")).fetchall() == [(1,)]
    # 2-arg -> schema-qualified, used when an alias or join alias exists.
    # Use a CTE to make the schema prefix real.
    rel2 = duckdb.sql("with t as (select 1 as a) select * from t")
    assert rel2.select(duckdb.ColumnExpression("t", "a")).fetchall() == [(1,)]


def test_column_expression_missing_column_still_errors():
    """A non-existent literal column name should still raise BinderException."""
    import pytest
    rel = duckdb.sql("select 1 as a")
    with pytest.raises(duckdb.BinderException, match='Referenced column'):
        rel.select(duckdb.ColumnExpression("missing_col"))


if __name__ == "__main__":
    test_column_expression_simple_name_still_works()
    test_column_expression_missing_column_still_errors()
    print("OK (offline tests)")
