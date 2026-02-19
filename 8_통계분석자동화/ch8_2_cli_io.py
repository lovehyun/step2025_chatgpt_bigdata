# ch8_2_cli_io.py

# (8-2) --csv 등의 옵션을 통합한 입출력(로컬만) 코드
# 파일: ch8_2_cli_io.py
# 목적: --csv, --outdir, --winsorize 같은 CLI 옵션/폴더/CSV 로드/저장만 테스트

# python ch8_2_cli_io.py --csv books.csv --outdir data --head 10 --winsorize

import os
import argparse
import pandas as pd
from dotenv import load_dotenv

def ensure_dir(p: str) -> None:
    os.makedirs(p, exist_ok=True)

def main():
    load_dotenv()  # 습관화: 환경변수는 항상 로드

    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", default="books.csv")
    ap.add_argument("--outdir", default="data")
    ap.add_argument("--head", type=int, default=5)
    ap.add_argument("--winsorize", action="store_true")
    args = ap.parse_args()

    if not os.path.exists(args.csv):
        raise FileNotFoundError(f"CSV not found: {args.csv}")

    ensure_dir(args.outdir)

    df = pd.read_csv(args.csv)

    # 최소한의 컬럼 체크(없어도 실행은 되게)
    print("columns:", list(df.columns))
    print(df.head(args.head))

    out_path = os.path.join(args.outdir, "ch8_cli_io_head.csv")
    df.head(args.head).to_csv(out_path, index=False, encoding="utf-8-sig")

    print("OK saved:", out_path)
    print("winsorize flag:", args.winsorize)

if __name__ == "__main__":
    main()



# winsorize(윈저라이즈)가 뭔가요?
# => 윈저라이즈는 **극단값(아웃라이어)을 제거하지 않고, 상/하단 극단값을 “경계값으로 캡핑(대체)”**하는 방법입니다.
# 예를 들어 price_gbp에서:
#  - 하위 1% 값이 10
#  - 상위 99% 값이 60 이라면
# 윈저라이즈(1% 기준)는 이렇게 바뀝니다:
#  - 10보다 작은 값은 10으로 올림
#  - 60보다 큰 값은 60으로 내림
#  - 나머지는 그대로
# 즉, 데이터 개수는 그대로 유지하면서 극단값이 평균/분산을 과하게 흔드는 걸 완화합니다.
