import numpy as np

class InventoryEngine:
    """
    Minimal stateful inventory simulator (low complexity on purpose).

    State schema per product_url:
      { "stock": int, "sold_total": int }
    """
    def __init__(self, products_state: dict, seed: int):
        self.state = products_state
        self.rng = np.random.default_rng(seed)

    def ensure_product(self, url: str):
        if url not in self.state:
            self.state[url] = {"stock": int(self.rng.integers(10, 51)), "sold_total": 0}

    def simulate_day(self, url: str, rating):
        self.ensure_product(url)
        cur = int(self.state[url]["stock"])

        # base sales 0~3
        sold = int(self.rng.integers(0, 4))

        # better ratings sell slightly more often
        if rating is not None and rating >= 4 and self.rng.random() < 0.45:
            sold += 1

        sold = min(sold, cur)
        cur -= sold

        # occasional restock
        if self.rng.random() < 0.05:
            cur += int(self.rng.integers(5, 21))

        self.state[url]["stock"] = cur
        self.state[url]["sold_total"] = int(self.state[url]["sold_total"]) + sold
        return sold, cur
