import numpy as np

class InventoryEngine:
    """
    (Part 2) 상품별 재고 상태를 '누적' 관리하기 위한 최소 시뮬레이터입니다.
    - url마다 stock/sold_total을 유지하고, 매일 판매/입고를 반영합니다.
    """
    def __init__(self, products_state: dict, seed: int):
        """(목적) 외부에서 로드한 상태(products_state)를 RNG seed와 함께 엔진에 연결합니다."""
        self.state = products_state
        self.rng = np.random.default_rng(seed)

    def ensure_product(self, url: str):
        """(목적) 상품이 상태에 없으면 초기 재고를 만들고 상태를 시작합니다."""
        if url not in self.state:
            self.state[url] = {"stock": int(self.rng.integers(10, 51)), "sold_total": 0}

    def simulate_day(self, url: str, rating):
        """(목적) 하루 판매/입고를 시뮬레이션하여 sold_qty와 남은 재고(stock)를 반환합니다."""
        self.ensure_product(url)
        cur = int(self.state[url]["stock"])

        sold = int(self.rng.integers(0, 4))
        if rating is not None and rating >= 4 and self.rng.random() < 0.45:
            sold += 1

        sold = min(sold, cur)
        cur -= sold

        if self.rng.random() < 0.05:
            cur += int(self.rng.integers(5, 21))

        self.state[url]["stock"] = cur
        self.state[url]["sold_total"] = int(self.state[url]["sold_total"]) + sold
        return sold, cur
