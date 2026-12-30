import sqlite3
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from _tools import worker_queue as queue


def setup_queue(path, home, jobs):
    db = sqlite3.connect(path)
    db.execute("pragma journal_mode=wal")
    db.execute("create table jobs(url text primary key,state text,tries integer,ready real)")
    db.executemany("insert into jobs values(?,?,?,?)", jobs)
    queue.prepare(db, home)
    return db


def test_pinned_retries_restart_and_crash(tmp_path):
    db = setup_queue(tmp_path/'q', 2, [
        ('later','pending',1,10**10), ('old','active',0,0), ('due','pending',1,0),
        ('done','saved',1,0), ('denied','review',1,0), ('new','pending',0,0)])
    assert queue.claim([db], 1, 1, 0) == (0,'new',0)
    assert queue.claim([db], 2, 2, 0) == (0,'old',0)
    queue.release([db], 1)
    assert db.execute("select worker from jobs where url='old'").fetchone() == (2,)
    assert not queue.claim([db], 3, 3, 0)
    queue.prepare(db, 2)
    assert queue.claim([db], 12, 1, 0) == (0,'new',0)
    assert {queue.claim([db], i, 2, 0)[1] for i in (2,13)} == {'due','old'}
    assert not queue.claim([db], 4, 2, 0)
    db.execute("update jobs set state='saved' where state='active'")
    assert queue.remaining([db], 2)
    assert not queue.remaining([db], 1)
    db.close()


def test_shared_work_until_exhausted(tmp_path):
    paths = [tmp_path/str(i) for i in range(3)]
    for i, path in enumerate(paths):
        setup_queue(path, i, [(str(n),'pending',0,0) for n in range([0,0,300][i])]).close()
    barrier = Barrier(6)

    def consume(worker):
        dbs = [sqlite3.connect(path) for path in paths]
        seen = []
        while True:
            item = queue.claim(dbs, worker, worker % 3, worker + len(seen))
            if item is None:
                if queue.remaining(dbs, worker % 3):
                    continue
                break
            shard, url, _ = item
            seen.append(url)
            if len(seen) == 1:
                barrier.wait(timeout=5)
            with dbs[shard]:
                assert dbs[shard].execute(
                    "update jobs set state='saved',worker=null where url=? and worker=?", (url,worker)
                ).rowcount == 1
        for db in dbs:
            db.close()
        return seen

    with ThreadPoolExecutor(6) as pool:
        batches = list(pool.map(consume, range(6)))
    assert all(batches)
    assert sorted(int(url) for batch in batches for url in batch) == list(range(300))


def test_busy_queue_does_not_stop_worker(tmp_path):
    first = setup_queue(tmp_path/'a', 0, [('a','pending',0,0)])
    second = setup_queue(tmp_path/'b', 1, [('b','pending',0,0)])
    first.execute("pragma busy_timeout=1")
    writer = sqlite3.connect(tmp_path/'a')
    try:
        writer.execute("begin immediate")
        assert queue.claim([first, second], 0, 0, 0) == (1, 'b', 0)
        queue.release([first, second], 0)
        assert second.execute("select state from jobs").fetchone() == ('pending',)
        writer.rollback()
        assert queue.claim([first, second], 1, 1, 0) == (0, 'a', 0)
    finally:
        writer.close()
        first.close()
        second.close()
