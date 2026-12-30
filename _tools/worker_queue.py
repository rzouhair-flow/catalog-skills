"""Pull one URL at a time across SQLite queues. Evidence stays in its source database."""
import sqlite3
import time


def prepare(db, home):
    # Only the supervisor holding the run lock may recover stale claims at startup.
    with db:
        columns = {row[1] for row in db.execute("pragma table_info(jobs)")}
        for column in ("route", "worker"):
            if column not in columns:
                db.execute(f"alter table jobs add column {column} integer")
        db.execute("create index if not exists by_route on jobs(state,route,ready)")
        db.execute("update jobs set route=? where route is null and (tries>0 or state='active')", (home,))
        db.execute("update jobs set state='pending',worker=null where state='active'")


def release(queues, worker):
    """Recover only a departed worker's claims. Retain the original connection."""
    for db in queues:
        if not db.execute("select 1 from jobs where state='active' and worker=? limit 1", (worker,)).fetchone():
            continue
        with db:
            db.execute("update jobs set state='pending',worker=null where state='active' and worker=?", (worker,))


def claim(queues, worker, route, start):
    now = time.time()
    # Due retries first. NULL routes are unstarted and available to any free worker.
    for owner in (route, None):
        for offset in range(len(queues)):
            shard = (start + offset) % len(queues)
            db = queues[shard]
            item = db.execute(
                "select url,tries from jobs where state='pending' and route is ? and ready<=? "
                "order by ready limit 1", (owner, now)
            ).fetchone()
            if item:
                try:
                    with db:
                        changed = db.execute(
                            "update jobs set state='active',route=?,worker=? "
                            "where url=? and state='pending' and route is ? and ready<=? and tries=?",
                            (route, worker, item[0], owner, now, item[1])
                        ).rowcount
                except sqlite3.OperationalError as exc:
                    if getattr(exc, 'sqlite_errorcode', 0) & 255 != sqlite3.SQLITE_BUSY:
                        raise
                    continue
                if changed:
                    return shard, *item
    return None


def remaining(queues, route):
    return any(db.execute(
        "select 1 from jobs where state in ('pending','active') and (route is null or route=?) limit 1",
        (route,)
    ).fetchone() for db in queues)
