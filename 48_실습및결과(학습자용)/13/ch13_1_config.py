# ch13_1_config.py
# 13회차: 데이터 생성기 설정/스키마(단일 책임)
#
# 목적:
# - "어떤 데이터를 만들 것인가"를 코드로 고정합니다.
# - 이후 파일들은 이 설정을 가져다 써서, 생성/저장/시각화의 일관성을 유지합니다.

from dataclasses import dataclass
from typing import List

@dataclass
class GenConfig:
    n_orders: int = 5000
    start_date: str = "2025-01-01"
    end_date: str   = "2025-01-31"   # end 포함
    categories: List[str] = None
    min_price: float = 5.0
    max_price: float = 60.0
    seed: int = 42

def default_categories() -> List[str]:
    return [
        "Travel","Mystery","Historical Fiction","Sequential Art","Classics",
        "Philosophy","Romance","Womens Fiction","Fiction","Childrens",
        "Religion","Nonfiction","Music","Default","Science","Sports and Games",
        "Fantasy","New Adult","Young Adult","Science Fiction",
        "Poetry","Paranormal","Art","Psychology","Autobiography","Parenting",
        "Adult Fiction","Humor","Horror","History","Food and Drink","Christian Fiction",
        "Business","Biography","Thriller","Contemporary","Spirituality","Academic",
        "Self Help","Historical","Christian","Suspense","Short Stories","Novels",
        "Health","Politics","Cultural","Erotica","Crime"
    ]

WEEKDAY_NAMES_KR = ["월","화","수","목","금","토","일"]

BASE_HOUR_WEIGHTS = [
    0.3,0.2,0.15,0.1,0.1,0.15,
    0.4,0.8,1.2,1.0,0.9,1.0,
    1.4,1.2,1.1,1.0,1.1,1.4,
    1.8,2.0,1.7,1.2,0.8,0.5
]

WEEKDAY_SCALE = {0:0.95,1:0.95,2:1.00,3:1.05,4:1.15,5:1.30,6:1.20}
EVENING_BOOST_BY_WEEKDAY = {0:1.00,1:1.00,2:1.00,3:1.05,4:1.15,5:1.25,6:1.10}

def hour_weights_for_weekday(weekday: int) -> List[float]:
    scale = WEEKDAY_SCALE.get(weekday, 1.0)
    eve_boost = EVENING_BOOST_BY_WEEKDAY.get(weekday, 1.0)
    w = []
    for h, base in enumerate(BASE_HOUR_WEIGHTS):
        v = base * scale
        if 18 <= h <= 21:
            v *= eve_boost
        w.append(v)
    return w
