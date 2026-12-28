"""Optional: copy the finished tables into ClickHouse through its HTTP interface.

The tables must already exist (see clickhouse/schema.sql).
Run:  python -m cognistream.load_clickhouse
"""
import os
import urllib.error
import urllib.parse
import urllib.request

from .warehouse import TABLES, parquet_path


def send(query: str, body: bytes = b"") -> str:
    url = os.environ.get("CLICKHOUSE_URL", "http://127.0.0.1:8123")
    request = urllib.request.Request(
        f"{url}/?{urllib.parse.urlencode({'query': query})}", data=body, method="POST",
        headers={"X-ClickHouse-User": os.environ.get("CLICKHOUSE_USER", "cognistream"),
                 "X-ClickHouse-Key": os.environ.get("CLICKHOUSE_PASSWORD", "local-demo-only")})
    try:
        with urllib.request.urlopen(request, timeout=60) as response:
            return response.read().decode().strip()
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"ClickHouse refused the query: {error.read().decode()[:500]}") from error


def load_clickhouse() -> None:
    """Replace the contents, so running it twice never makes duplicates."""
    for table in TABLES:
        send(f"TRUNCATE TABLE cognistream.{table}")
        send(f"INSERT INTO cognistream.{table} FORMAT Parquet", parquet_path(table).read_bytes())
        print(f"ClickHouse {table}: {send(f'SELECT count() FROM cognistream.{table}')} rows")


if __name__ == "__main__":
    load_clickhouse()
