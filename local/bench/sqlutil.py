"""Ayuda para los tests SQL: ejecuta solucion.sql en una base SQLite en memoria."""
import pathlib, sqlite3, time

SQL = pathlib.Path(__file__).with_name("solucion.sql")


def run(schema, data, columns):
    con = sqlite3.connect(":memory:")
    con.executescript(schema)
    for table, rows in data.items():
        for r in rows:
            con.execute(f"INSERT INTO {table} VALUES ({','.join('?' * len(r))})", r)
    con.commit()
    con.execute("PRAGMA query_only=1")
    limit = time.monotonic() + 10
    con.set_progress_handler(lambda: time.monotonic() > limit, 100000)
    cur = con.execute(SQL.read_text("utf-8").strip().rstrip(";"))
    assert cur.description, "La sentencia no devuelve filas (¿no es un SELECT?)"
    got = [d[0] for d in cur.description]
    assert got == columns, f"Columnas: {got}, se esperaba {columns}"
    return cur.fetchall()
