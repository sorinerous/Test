import threading
import time


class Inventory:
    def __init__(self, stock):
        self.stock = dict(stock)
        self._lock = threading.Lock()

    def reserve(self, sku, qty):
        with self._lock:
            if self.stock.get(sku, 0) >= qty:
                time.sleep(0.001)  # simulate DB latency
                self.stock[sku] -= qty
                return True
            return False


def add_to_cart(sku, qty, cart=None):
    if cart is None:
        cart = []
    cart.append((sku, qty))
    return cart


def cart_total(cart, prices):
    total = 0
    for item in cart:
        sku, qty = item
        total += prices[sku] * qty
    return total


if __name__ == "__main__":
    prices = {"apple": 2, "pear": 3}

    cart = add_to_cart("apple", 2, [])
    add_to_cart("pear", 1, cart)
    print("Total:", cart_total(cart, prices))

    alice = add_to_cart("apple", 1)
    bob = add_to_cart("pear", 1)
    print("Alice's cart:", alice)

    inv = Inventory({"apple": 1})
    results = []
    threads = [
        threading.Thread(target=lambda: results.append(inv.reserve("apple", 1)))
        for _ in range(5)
    ]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    print("Successful reservations:", results.count(True))
    print("Final stock:", inv.stock["apple"])
