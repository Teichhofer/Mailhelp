"""Admission must remain usable while the application store is busy."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event, Thread


def test_web_acknowledges_before_another_thread_releases_the_store_lock(web):
    fields = web.form('/', kind='reject', proposal_id='elternabend')
    held, release = Event(), Event()
    def hold():
        with web.store.locked():
            held.set()
            release.wait()
    holder = Thread(target=hold)
    holder.start()
    try:
        assert held.wait(10), 'Store-lock holder did not start'
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(web.submit, fields, accept='application/json')
            try:
                # Watchdog only: the separate latency test enforces the 300 ms budget.
                response = future.result(timeout=10)
                assert response.status == 202
                assert not release.is_set() and holder.is_alive()
            finally:
                # Release before executor shutdown, including when the request blocks.
                release.set()
    finally:
        release.set()
        holder.join(6)
    assert not holder.is_alive()
