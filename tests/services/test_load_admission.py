"""Measure admission separately from parallel coverage and thread startup."""
from concurrent.futures import ThreadPoolExecutor
from threading import Event, Thread
from time import perf_counter


def test_web_acknowledges_within_300_ms_while_the_store_is_locked(web):
    fields = web.form('/', kind='reject', proposal_id='elternabend')
    held, release = Event(), Event()

    def hold():
        with web.store.locked():
            held.set()
            release.wait()

    def submit():
        started = perf_counter()
        response = web.submit(fields, accept='application/json')
        return response, perf_counter() - started

    holder = Thread(target=hold)
    holder.start()
    try:
        assert held.wait(10), 'Store-lock holder did not start'
        with ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(submit)
            try:
                response, elapsed = future.result(timeout=10)
                assert response.status == 202
                assert not release.is_set() and holder.is_alive()
                print(f'ADMISSION_LOCKED seconds={elapsed:.6f} budget=0.300')
                assert elapsed < 0.3, f'Admission took {elapsed:.3f} s (budget: 0.300 s)'
            finally:
                release.set()
    finally:
        release.set()
        holder.join(6)
    assert not holder.is_alive()
