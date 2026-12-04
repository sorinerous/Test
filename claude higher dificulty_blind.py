import threading
import time
from collections import OrderedDict


class TTLCache:
    """Least-recently-used cache whose entries also expire after `ttl` seconds."""

    def __init__(self, capacity, ttl):
        self.capacity = capacity
        self.ttl = ttl
        self._data = OrderedDict()
        self._lock = threading.Lock()

    def get(self, key):
        with self._lock:
            item = self._data.get(key)
            if item is None:
                return None
            value, expires = item
            if time.monotonic() > expires:
                del self._data[key]
                return None
            self._data.move_to_end(key)
            return value

    def put(self, key, value):
        with self._lock:
            if key in self._data:
                self._data.move_to_end(key)
            self._data[key] = (value, time.monotonic() + self.ttl)
            if len(self._data) > self.capacity:
                self._data.popitem(last=False)


class Account:
    def __init__(self, acct_id, balance):
        self.id = acct_id
        self.balance = balance
        self.lock = threading.Lock()


def transfer(src, dst, amount):
    if src.id == dst.id:
        return False
    first, second = (src, dst) if src.id < dst.id else (dst, src)
    with first.lock:
        time.sleep(0.01)  # simulate validation latency
        with second.lock:
            if src.balance < amount:
                return False
            src.balance -= amount
            dst.balance += amount
            return True


def retry(times):
    def decorator(fn):
        def wrapper(*args, **kwargs):
            for _ in range(times):
                try:
                    return fn(*args, **kwargs)
                except ConnectionError:
                    time.sleep(0.01)
        return wrapper
    return decorator


class FlakyGateway:
    def __init__(self, failures):
        self.failures = failures
        self.sent = []

    def send(self, amount):
        if self.failures > 0:
            self.failures -= 1
            raise ConnectionError("timeout")
        self.sent.append(amount)


@retry(3)
def settle(account, amount, gateway):
    gateway.send(amount)
    with account.lock:
        account.balance -= amount
    return True


def build_fee_calculators(rates):
    calculators = {}
    for currency, rate in rates.items():
        calculators[currency] = lambda amount, r=rate: amount * r
    return calculators


def parse_ledger(lines):
    return (line.strip().split(",") for line in lines)


def summarize(lines):
    rows = list(parse_ledger(lines))
    total = sum(float(r[1]) for r in rows if r[2] == "paid")
    return {"total_paid": total, "row_count": len(rows)}


if __name__ == "__main__":
    cache = TTLCache(capacity=2, ttl=60)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a")
    cache.put("c", 3)
    print("Cache has 'a':", cache.get("a") is not None)

    a, b = Account("A", 100), Account("B", 100)
    t1 = threading.Thread(target=transfer, args=(a, b, 10), daemon=True)
    t2 = threading.Thread(target=transfer, args=(b, a, 10), daemon=True)
    t1.start(); t2.start()
    t1.join(1); t2.join(1)
    print("Deadlocked:", t1.is_alive() or t2.is_alive())

    acct = Account("C", 100)
    gw = FlakyGateway(failures=2)
    settle(acct, 10, gw)
    print("Balance:", acct.balance, "Sent:", gw.sent)

    acct2 = Account("D", 100)
    gw2 = FlakyGateway(failures=5)
    print("Result:", settle(acct2, 10, gw2))
    print("Balance:", acct2.balance, "Sent:", gw2.sent)

    calcs = build_fee_calculators({"USD": 0.01, "EUR": 0.02, "JPY": 0.03})
    print("USD fee on 100:", calcs["USD"](100))

    ledger = ["1,10.00,paid", "2,5.50,pending", "3,4.50,paid"]
    print(summarize(ledger))
