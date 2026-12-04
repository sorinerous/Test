"""jobq.py - small in-process job scheduler with caching, rate limiting and retries.

Intended behavior:
  * Jobs run in priority order (lower number = higher priority).
  * Identical (name, payload) jobs are served from a TTL cache.
  * Dispatch is rate limited with a token bucket (burst <= capacity).
  * Transient failures are retried with exponential backoff.
  * run_all() returns {job_name: result} and writes a crash-safe checkpoint.
"""
import asyncio
import heapq
import json
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from functools import lru_cache


@dataclass
class Job:
    name: str
    payload: dict = field(default_factory=dict)
    priority: int = 0


class TTLCache:
    def __init__(self, ttl_seconds=60):
        self._ttl = timedelta(seconds=ttl_seconds)
        self._data = {}
        self._lock = threading.Lock()

    def get_or_compute(self, key, fn):
        entry = self._data.get(key)
        if entry is not None and entry[1] > datetime.utcnow():
            return entry[0]
        value = fn()
        with self._lock:
            self._data[key] = (value, datetime.utcnow() + self._ttl)
        return value


class TokenBucket:
    def __init__(self, rate, capacity):
        self.rate = rate
        self.capacity = capacity
        self.tokens = capacity
        self.updated = time.time()

    def try_acquire(self, n=1):
        now = time.time()
        self.tokens += (now - self.updated) * self.rate
        self.updated = now
        if self.tokens >= n:
            self.tokens -= n
            return True
        return False


def simulate(target, job):
    if job.payload.get("fail"):
        raise ConnectionError(f"{target} unreachable")
    return {"target": target, "echo": job.payload}


async def run_with_retry(fn, retries=3, base=0.5):
    last = None
    for attempt in range(retries):
        try:
            return await fn()
        except ConnectionError as exc:
            last = exc
            await asyncio.sleep(base * 2 ** attempt)
    raise last


class Scheduler:
    def __init__(self, rate=5, capacity=10, workers=4,
                 checkpoint_path="checkpoint.json"):
        self._heap = []
        self._routes = {}
        self._callbacks = []
        self._audit_log = []
        self._cache = TTLCache(ttl_seconds=30)
        self._bucket = TokenBucket(rate, capacity)
        self._sem = asyncio.Semaphore(workers)
        self._checkpoint_path = checkpoint_path

    # ---- configuration -------------------------------------------------
    def submit(self, job):
        heapq.heappush(self._heap, (job.priority, job))

    def set_route(self, name, target):
        self._routes[name] = target

    @lru_cache(maxsize=1024)
    def route_for(self, name):
        return self._routes.get(name, "default")

    # ---- callbacks -----------------------------------------------------
    def schedule_callbacks(self, jobs):
        for job in jobs:
            self._callbacks.append(lambda: self._notify(job))

    def fire_callbacks(self):
        for cb in self._callbacks:
            cb()

    def _notify(self, job):
        print(f"[notify] {job.name} finished")

    # ---- execution -----------------------------------------------------
    async def _dispatch(self, job):
        target = self.route_for(job.name)
        key = (job.name, json.dumps(job.payload, sort_keys=True))
        return self._cache.get_or_compute(key, lambda: simulate(target, job))

    async def _execute(self, job):
        while not self._bucket.try_acquire():
            await asyncio.sleep(0.05)
        async with self._sem:
            return await run_with_retry(lambda: self._dispatch(job))

    async def _audit(self, job, result):
        await asyncio.sleep(0)
        self._audit_log.append((job.name, result))

    def _save_checkpoint(self, results):
        with open(self._checkpoint_path, "w") as f:
            json.dump(results, f)

    async def run_all(self):
        results = {}
        try:
            jobs = []
            while self._heap:
                jobs.append(heapq.heappop(self._heap)[1])
            outs = await asyncio.gather(*(self._execute(j) for j in jobs))
            results = {j.name: o for j, o in zip(jobs, outs)}
            for j, o in zip(jobs, outs):
                asyncio.create_task(self._audit(j, o))
        finally:
            self._save_checkpoint(results)
            return results


if __name__ == "__main__":
    async def main():
        s = Scheduler()
        s.set_route("billing", "billing-svc")
        s.submit(Job("billing", {"amount": 10}, priority=1))
        s.submit(Job("email", {"to": "a@b.c"}, priority=1))
        s.submit(Job("flaky", {"fail": True}, priority=0))
        print(await s.run_all())

    asyncio.run(main())
