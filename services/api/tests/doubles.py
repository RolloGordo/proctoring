"""Cliente de Supabase de mentira.

Reproduce lo justo de la interfaz encadenada de PostgREST que usan nuestros
adaptadores: `client.table(t).select(c).eq(k, v).limit(n).order(c).execute()` y
`client.table(t).insert(row).execute()`.

Es un doble, no un emulador: no valida tipos ni restricciones de PostgreSQL. Lo
que prueba es **nuestro codigo** — que mandemos los nombres de columna correctos,
que filtremos y ordenemos por lo que toca, y que la traduccion fila <-> entidad
sea de ida y vuelta.
"""

from __future__ import annotations

from typing import Any


def _valor(row: dict[str, Any], column: str) -> Any:
    """El valor de una columna, o de una clave de JSON con `columna->>clave`.

    Como en PostgREST, `->>` devuelve el valor como texto, y `None` si falta.
    """
    if "->>" not in column:
        return row.get(column)
    columna, clave = column.split("->>", 1)
    documento = row.get(columna)
    return documento.get(clave) if isinstance(documento, dict) else None


class FakeResponse:
    def __init__(self, data: list[dict[str, Any]]) -> None:
        self.data = data


class FakeTable:
    def __init__(
        self, rows: list[dict[str, Any]] | None = None, max_rows: int | None = None
    ) -> None:
        #: Como `max_rows` de PostgREST: recorta cada respuesta sin avisar.
        self.max_rows = max_rows
        self.rows: list[dict[str, Any]] = [dict(row) for row in (rows or [])]
        #: Lo insertado, para comprobar la forma exacta de la fila.
        self.inserted: list[dict[str, Any]] = []
        #: Cuantas consultas de lectura recibio, para comprobar las caches.
        self.select_count = 0
        #: Las columnas que se pidieron en el ultimo select.
        self.selected_columns: str | None = None


class FakeQueryBuilder:
    def __init__(self, table: FakeTable) -> None:
        self._table = table
        self._filters: list[tuple[str, Any]] = []
        self._orders: list[tuple[str, bool]] = []
        self._limit: int | None = None
        self._range: tuple[int, int] | None = None
        self._insert: dict[str, Any] | None = None
        self._update: dict[str, Any] | None = None
        self._upsert: tuple[dict[str, Any], list[str]] | None = None
        self._nulls: list[str] = []

    def select(self, columns: str = "*") -> FakeQueryBuilder:
        self._table.selected_columns = columns
        return self

    def insert(self, row: dict[str, Any]) -> FakeQueryBuilder:
        self._insert = row
        return self

    def upsert(self, row: dict[str, Any], on_conflict: str = "id") -> FakeQueryBuilder:
        self._upsert = (row, [c.strip() for c in on_conflict.split(",")])
        return self

    def update(self, values: dict[str, Any]) -> FakeQueryBuilder:
        self._update = values
        return self

    def is_(self, column: str, value: str) -> FakeQueryBuilder:
        """Solo `is null`, que es lo que usan los adaptadores."""
        assert value == "null", "el doble solo entiende is_(columna, 'null')"
        self._nulls.append(column)
        return self

    def eq(self, column: str, value: Any) -> FakeQueryBuilder:
        self._filters.append((column, value))
        return self

    def limit(self, count: int) -> FakeQueryBuilder:
        self._limit = count
        return self

    def order(self, column: str, desc: bool = False) -> FakeQueryBuilder:
        # Como PostgREST, cada order() añade un criterio de desempate.
        self._orders.append((column, desc))
        return self

    def range(self, start: int, end: int) -> FakeQueryBuilder:
        self._range = (start, end)
        return self

    def execute(self) -> FakeResponse:
        if self._insert is not None:
            self._table.rows.append(dict(self._insert))
            self._table.inserted.append(dict(self._insert))
            return FakeResponse([dict(self._insert)])

        if self._upsert is not None:
            fila, claves = self._upsert
            for existente in self._table.rows:
                if all(str(existente.get(c)) == str(fila.get(c)) for c in claves):
                    existente.update(fila)
                    return FakeResponse([dict(existente)])
            self._table.rows.append(dict(fila))
            return FakeResponse([dict(fila)])

        if self._update is not None:
            cambiadas = [row for row in self._table.rows if self._coincide(row)]
            for row in cambiadas:
                row.update(self._update)
            # Como PostgREST con `return=representation`: devuelve las filas tocadas.
            return FakeResponse([dict(row) for row in cambiadas])

        self._table.select_count += 1
        rows = [row for row in self._table.rows if self._coincide(row)]
        # Orden estable: del último criterio al primero.
        for column, desc in reversed(self._orders):

            def clave(row: dict[str, Any], c: str = column) -> str:
                return str(row[c])

            rows = sorted(rows, key=clave, reverse=desc)
        if self._range is not None:
            rows = rows[self._range[0] : self._range[1] + 1]
        if self._limit is not None:
            rows = rows[: self._limit]
        if self._table.max_rows is not None:
            rows = rows[: self._table.max_rows]
        return FakeResponse([dict(row) for row in rows])

    def _coincide(self, row: dict[str, Any]) -> bool:
        # PostgREST compara en texto por la URL, asi que el doble hace lo mismo.
        return all(
            str(_valor(row, column)) == str(value) for column, value in self._filters
        ) and all(row.get(column) is None for column in self._nulls)


class FakeSupabaseClient:
    """Sustituye a `supabase.Client` en las pruebas."""

    def __init__(
        self, tables: dict[str, list[dict[str, Any]]] | None = None, max_rows: int | None = None
    ) -> None:
        self.tables: dict[str, FakeTable] = {
            name: FakeTable(rows, max_rows) for name, rows in (tables or {}).items()
        }

    def table(self, name: str) -> FakeQueryBuilder:
        if name not in self.tables:
            self.tables[name] = FakeTable()
        return FakeQueryBuilder(self.tables[name])
