
import threading
import time
import importlib.util
import sys

# Import the module with spaces in the filename
spec = importlib.util.spec_from_file_location("blind_module", "claude higher dificulty_blind.py")
blind_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(blind_module)

TTLCache = blind_module.TTLCache
Account = blind_module.Account
transfer = blind_module.transfer
settle = blind_module.settle
build_fee_calculators = blind_module.build_fee_calculators
summarize = blind_module.summarize
FlakyGateway = blind_module.FlakyGateway

def test_lru():
    print("Testing BUG-001: LRU Cache")
    cache = TTLCache(capacity=2, ttl=60)
    cache.put("a", 1)
    cache.put("b", 2)
    cache.get("a") # 'a' should now be most recent
    cache.put("c", 3) # 'b' should be evicted
    if cache.get("a") is None:
        print("FAIL: 'a' was evicted instead of 'b'")
        return False
    if cache.get("b") is not None:
        print("FAIL: 'b' was not evicted")
        return False
    print("PASS")
    return True

def test_deadlock():
    print("Testing BUG-002: Deadlock")
    a, b = Account("A", 100), Account("B", 100)
    t1 = threading.Thread(target=transfer, args=(a, b, 10))
    t2 = threading.Thread(target=transfer, args=(b, a, 10))
    t1.start(); t2.start()
    t1.join(0.5); t2.join(0.5)
    if t1.is_alive() or t2.is_alive():
        print("FAIL: Deadlock detected")
        return False
    print("PASS")
    return True

def test_retry_return():
    print("Testing BUG-003: Retry Return")
    acct = Account("C", 100)
    gw = FlakyGateway(failures=5) # More than 3 retries
    res = settle(acct, 10, gw)
    if res is None:
        print("FAIL: settle returned None after exhausted retries")
        return False
    print("PASS")
    return True

def test_double_deduction():
    print("Testing BUG-004: Double Deduction")
    acct = Account("D", 100)
    gw = FlakyGateway(failures=1) # Should fail once, then succeed
    settle(acct, 10, gw)
    if acct.balance != 90:
        print(f"FAIL: Balance is {acct.balance}, expected 90 (Double deduction!)")
        return False
    print("PASS")
    return True

def test_closure():
    print("Testing BUG-005: Closure Capture")
    rates = {"USD": 0.01, "EUR": 0.02, "JPY": 0.03}
    calcs = build_fee_calculators(rates)
    usd_fee = calcs["USD"](100)
    if usd_fee != 1.0:
        print(f"FAIL: USD fee is {usd_fee}, expected 1.0 (Captured last rate!)")
        return False
    print("PASS")
    return True

def test_summarize_identity():
    print("Testing BUG-006: String Identity")
    # Create a string that is likely not interned
    paid_str = "".join(["p", "a", "i", "d"])
    ledger = [f"1,10.00,{paid_str}"]
    res = summarize(ledger)
    if res["total_paid"] != 10.0:
        print(f"FAIL: Total paid is {res['total_paid']}, expected 10.0")
        return False
    print("PASS")
    return True

def test_summarize_generator():
    print("Testing BUG-007: Generator Exhaustion")
    ledger = ["1,10.00,paid", "2,5.50,pending", "3,4.50,paid"]
    res = summarize(ledger)
    if res["row_count"] != 3:
        print(f"FAIL: row_count is {res['row_count']}, expected 3")
        return False
    print("PASS")
    return True

if __name__ == "__main__":
    all_passed = True
    tests = [test_lru, test_deadlock, test_retry_return, test_double_deduction, test_closure, test_summarize_identity, test_summarize_generator]
    for test in tests:
        if not test():
            all_passed = False
    if not all_passed:
        exit(1)
    print("All tests passed!")
    exit(0)
