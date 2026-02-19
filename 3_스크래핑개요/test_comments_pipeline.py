import types
import pandas as pd
from comments_pipeline import fetch_comments, process_comments

def test_process_comments_basic():
    # 순수 함수 테스트: 네트워크 불필요
    sample = [
        {"postId": 1, "id": 1, "name": "n1", "email": "a@b.com", "body": "hello world"},
        {"postId": 1, "id": 2, "name": "n2", "email": "c@d.com", "body": "lorem ipsum dolor"},
    ]
    df = process_comments(sample)
    assert list(df.columns) >= ["postId", "id", "name", "email", "body", "length", "word_count"]
    assert int(df.loc[0, "length"]) == len("hello world")
    assert int(df.loc[0, "word_count"]) == 2

def test_fetch_comments_uses_params(monkeypatch):
    # 네트워크 호출을 모킹해서 안전하게 검증
    called = types.SimpleNamespace(url=None, params=None, timeout=None)
    class DummyResp:
        def json(self): return [{"postId": 99, "id": 1, "name": "n", "email": "e@x", "body": "b"}]

    def fake_get(url, params=None, timeout=None):
        called.url, called.params, called.timeout = url, params, timeout
        return DummyResp()

    import requests
    monkeypatch.setattr(requests, "get", fake_get)

    data = fetch_comments(123)
    assert called.params == {"postId": 123}
    assert isinstance(data, list) and data and data[0]["postId"] == 99
