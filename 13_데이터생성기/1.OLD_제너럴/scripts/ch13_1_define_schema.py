# ch13_1_define_schema.py
# 13회차: 생성 데이터 스키마/설정 정의(단일 책임)

from dataclasses import dataclass
from typing import List, Dict

@dataclass
class Schema:
    columns: Dict[str, str]
    categories: List[str]
    min_price_gbp: float = 5.0
    max_price_gbp: float = 60.0
    seed: int = 42
    n_rows: int = 2000

def get_schema() -> Schema:
    categories = [
        "Fiction","Nonfiction","Travel","Fantasy","Mystery","Romance",
        "Science","Business","History","Poetry","Childrens","Horror",
        "Art","Biography","Self Help","Sports and Games"
    ]
    columns = {
        "book_id": "int",
        "category": "str",
        "price_gbp": "float",
        "rating": "int",
        "stock_qty": "int",
        "is_bestseller": "bool",
    }
    return Schema(columns=columns, categories=categories)
