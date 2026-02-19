# ch14_3_analyze.py
# Analyzer Agent: curated -> feature + fig
#
# 목적(강의 관점):
# - "숫자 요약(KPI)"과 "차트"를 만들고, 리포트 단계가 가져다 쓰게 합니다.
# - 이 단계에서 출력 파일명을 고정하면, 리포트 자동화가 쉬워집니다.
#
# 입력:
# - data/curated/VYYYY-MM-DD/books.csv
#
# 출력:
# - data/feature/VYYYY-MM-DD/kpi_snapshot.csv
# - data/feature/VYYYY-MM-DD/top_category.csv
# - fig/VYYYY-MM-DD_price_distribution.png
# - fig/VYYYY-MM-DD_rating_distribution.png
#
# 실행:
#   python ch14_3_analyze.py

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt

from ch14_0_config import CFG
from ch14_0_utils import ensure_dir, load_state, get_virtual_date, now_iso, log_error

def main() -> int:
    state = load_state(CFG.state_file)
    vdate = get_virtual_date(state)
    vtag = vdate.strftime("V%Y-%m-%d")

    in_csv = CFG.curated_dir / vtag / "books.csv"
    feat_dir = CFG.feature_dir / vtag
    ensure_dir(feat_dir)
    ensure_dir(CFG.fig_dir)

    try:
        df = pd.read_csv(in_csv)

        df["price_gbp"] = pd.to_numeric(df.get("price_gbp"), errors="coerce")
        df["rating"]    = pd.to_numeric(df.get("rating"), errors="coerce")

        total = int(df.shape[0])
        avg_price = float(df["price_gbp"].mean()) if total else 0.0
        med_price = float(df["price_gbp"].median()) if total else 0.0
        avg_rating = float(df["rating"].mean()) if total else 0.0
        high_ratio = float((df["rating"] >= 4).mean()) if total else 0.0

        kpi = pd.DataFrame([{
            "total_books": total,
            "avg_price_gbp": round(avg_price, 2),
            "median_price_gbp": round(med_price, 2),
            "avg_rating": round(avg_rating, 2),
            "high_rating_ratio": round(high_ratio, 4),
        }])
        kpi_out = feat_dir / "kpi_snapshot.csv"
        kpi.to_csv(kpi_out, index=False, encoding="utf-8-sig")

        top_cat = (
            df["category"].fillna("Unknown").value_counts().head(10).reset_index()
        )
        top_cat.columns = ["category", "count"]
        top_out = feat_dir / "top_category.csv"
        top_cat.to_csv(top_out, index=False, encoding="utf-8-sig")

        # 가격 분포
        price = df["price_gbp"].dropna()
        plt.figure()
        plt.hist(price, bins=30)
        plt.title(f"Price Distribution ({vtag})")
        plt.xlabel("price_gbp")
        plt.ylabel("count")
        fig1 = CFG.fig_dir / f"{vtag}_price_distribution.png"
        plt.savefig(fig1, dpi=150, bbox_inches="tight")
        plt.close()

        # 평점 분포
        rating = df["rating"].dropna()
        vc = rating.value_counts().sort_index()
        plt.figure()
        plt.bar(vc.index.astype(int).astype(str), vc.values)
        plt.title(f"Rating Distribution ({vtag})")
        plt.xlabel("rating")
        plt.ylabel("count")
        fig2 = CFG.fig_dir / f"{vtag}_rating_distribution.png"
        plt.savefig(fig2, dpi=150, bbox_inches="tight")
        plt.close()

        print(f"[{now_iso()}] saved:", kpi_out)
        print(f"[{now_iso()}] saved:", top_out)
        print(f"[{now_iso()}] saved:", fig1)
        print(f"[{now_iso()}] saved:", fig2)
        return 0
    except Exception as e:
        log_path = log_error(CFG.logs_dir, "analyze", e)
        print("Analyze failed. log:", log_path)
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
