import os, json, time, tempfile
from decimal import Decimal
import pyarrow as pa
import pyarrow.parquet as pq
from sqlalchemy import text
from db.session import get_session
from utils.object_storage import put_file

BATCH = 20_000
_JSON_COLS = ("raw", "live_features")

def _to_records(rows):
    recs = []
    for r in rows:
        d = dict(r)
        for k, v in list(d.items()):
            if k in _JSON_COLS and v is not None:
                d[k] = json.dumps(v)          # jsonb → string
            elif isinstance(v, Decimal):
                d[k] = float(v)               # numeric → float (features)
        recs.append(d)
    return recs

async def _closed_batch(after_id: int):
    async with get_session() as s:
        return (await s.execute(text("""
            SELECT et.*
            FROM episode_track et
            JOIN trending_episode te ON te.episode_id = et.episode_id
            WHERE te.closed_at IS NOT NULL AND et.track_id > :after
            ORDER BY et.track_id
            LIMIT :batch
        """), {"after": after_id, "batch": BATCH})).mappings().all()

async def _delete_ids(ids: list[int]):
    async with get_session() as s:
        await s.execute(text("DELETE FROM episode_track WHERE track_id = ANY(:ids)"), {"ids": ids})
        await s.commit()

async def archive_closed_episodes() -> dict:
    total, batch_n, after = 0, 0, 0
    while True:
        rows = await _closed_batch(after)
        if not rows:
            break
        recs = _to_records(rows)
        ym = recs[0]["ts"].strftime("%Y-%m")
        batch_n += 1
        table = pa.Table.from_pylist(recs)
        with tempfile.NamedTemporaryFile(suffix=".parquet") as tmp:
            pq.write_table(table, tmp.name, compression="zstd")
            key = f"episode_track/{ym}/part-{int(time.time())}-{batch_n}.parquet"
            put_file(key, tmp.name)
        ids = [r["track_id"] for r in recs]
        await _delete_ids(ids)
        total += len(recs)
        after = max(ids)
        print(f"[archive] lote {batch_n}: {len(recs)} ticks → {key} + podados")
    return {"batches": batch_n, "ticks_archived": total}

if __name__ == "__main__":
    import asyncio
    print(asyncio.run(archive_closed_episodes()))