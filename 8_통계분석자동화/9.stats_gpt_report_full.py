# 실행 전: pip install pandas numpy scipy statsmodels matplotlib python-dotenv openai

# 1) .env에 OPENAI_API_KEY 넣고
# 2) 실행
# python stats_gpt_report.py --csv books.csv --winsorize

# stats_gpt_report.py
# 목적: books.csv(도서 스냅샷)로 통계/검정/상관·회귀를 수행하고,
#      OpenAI API(Responses)로 3문장 보고문 + 차트 캡션을 자동 생성하여 report.md로 저장합니다.

import os
import json
import argparse
from datetime import datetime

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from scipy import stats
from scipy.stats import mstats
import statsmodels.formula.api as smf

from dotenv import load_dotenv
from openai import OpenAI


# ---------------------------
# 유틸
# ---------------------------
def ensure_dir(path: str) -> None:
    os.makedirs(path, exist_ok=True)


def safe_num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s, errors="coerce")


def map_rating(df: pd.DataFrame) -> pd.DataFrame:
    """
    rating_num이 없으면 rating_text(예: "One","Two"... 또는 "1","2"... 등)에서 만들어 봅니다.
    """
    if "rating_num" in df.columns:
        df["rating_num"] = safe_num(df["rating_num"])
        return df

    if "rating" in df.columns and "rating_text" not in df.columns:
        # 어떤 데이터는 rating 컬럼에 텍스트/숫자가 섞여 있을 수 있어 보조 처리
        df["rating_text"] = df["rating"].astype(str)

    if "rating_text" in df.columns:
        mp = {
            "One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5,
            "1": 1, "2": 2, "3": 3, "4": 4, "5": 5,
        }
        df["rating_num"] = df["rating_text"].astype(str).str.strip().map(mp)
        df["rating_num"] = safe_num(df["rating_num"])
    else:
        df["rating_num"] = np.nan
    return df


def standardize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    본문에서 사용하는 핵심 컬럼명을 최대한 맞춥니다:
    - price_excl_tax
    - stock_qty
    - n_reviews
    - category
    - title
    """
    rename_candidates = {
        "price_gbp": "price_excl_tax",
        "price": "price_excl_tax",
        "stock": "stock_qty",
        "stock_count": "stock_qty",
        "reviews": "n_reviews",
        "review_count": "n_reviews",
        "num_reviews": "n_reviews",
    }
    for k, v in rename_candidates.items():
        if k in df.columns and v not in df.columns:
            df = df.rename(columns={k: v})

    # 타입 보정
    if "price_excl_tax" in df.columns:
        df["price_excl_tax"] = safe_num(df["price_excl_tax"])
    else:
        df["price_excl_tax"] = np.nan

    if "stock_qty" in df.columns:
        df["stock_qty"] = safe_num(df["stock_qty"]).astype("Float64")
    else:
        df["stock_qty"] = pd.Series([pd.NA] * len(df), dtype="Float64")

    if "n_reviews" in df.columns:
        df["n_reviews"] = safe_num(df["n_reviews"]).fillna(0).astype(int)
    else:
        df["n_reviews"] = 0

    if "category" not in df.columns:
        df["category"] = "Unknown"

    if "title" not in df.columns:
        df["title"] = "Untitled"

    df = map_rating(df)
    return df


def add_synthetic_month(df: pd.DataFrame, seed: int = 42) -> pd.DataFrame:
    """
    month가 없으면 교육용 합성 month를 생성합니다(월×카테고리 KPI 실습용).
    """
    if "month" in df.columns:
        df["month"] = df["month"].astype(str)
        return df

    rng = np.random.default_rng(seed)
    months = ["2025-01", "2025-02", "2025-03", "2025-04"]
    df["month"] = rng.choice(months, size=len(df), replace=True)
    return df


def winsorize_series(s: pd.Series, limits=(0.01, 0.01)) -> pd.Series:
    s2 = s.dropna().astype(float).to_numpy()
    if len(s2) == 0:
        return s
    w = mstats.winsorize(s2, limits=limits)
    out = s.copy()
    out.loc[s.dropna().index] = np.asarray(w)
    return out


# ---------------------------
# KPI / 분석
# ---------------------------
def make_kpi(df: pd.DataFrame) -> pd.DataFrame:
    """
    월×카테고리 KPI 테이블 생성
    """
    # 고가 여부(중앙값 초과)
    med_price = df["price_excl_tax"].median(skipna=True)
    df["is_expensive"] = (df["price_excl_tax"] > med_price).astype("Int64")

    g = df.groupby(["month", "category"], dropna=False)
    out = g.agg(
        n_titles=("title", "count"),
        avg_price=("price_excl_tax", "mean"),
        median_rating=("rating_num", "median"),
        total_stock=("stock_qty", "sum"),
        sum_reviews=("n_reviews", "sum"),
        p95_price=("price_excl_tax", lambda s: s.quantile(0.95)),
        share_expensive=("is_expensive", "mean"),
    ).reset_index()

    return out


def compute_basic_stats(df: pd.DataFrame) -> dict:
    """
    기술통계 + 결측율 + 극단값 요약
    """
    stats_dict = {}
    for col in ["price_excl_tax", "rating_num", "stock_qty", "n_reviews"]:
        s = df[col]
        stats_dict[col] = {
            "count": int(s.notna().sum()),
            "missing_rate": float(s.isna().mean()),
        }
        if pd.api.types.is_numeric_dtype(s):
            q1 = float(s.quantile(0.25)) if s.notna().any() else np.nan
            q3 = float(s.quantile(0.75)) if s.notna().any() else np.nan
            iqr = q3 - q1 if np.isfinite(q1) and np.isfinite(q3) else np.nan
            stats_dict[col].update({
                "mean": float(s.mean(skipna=True)) if s.notna().any() else np.nan,
                "median": float(s.median(skipna=True)) if s.notna().any() else np.nan,
                "std": float(s.std(skipna=True)) if s.notna().any() else np.nan,
                "q1": q1, "q3": q3, "iqr": float(iqr) if np.isfinite(iqr) else np.nan,
                "p01": float(s.quantile(0.01)) if s.notna().any() else np.nan,
                "p99": float(s.quantile(0.99)) if s.notna().any() else np.nan,
            })
    return stats_dict


def top2_category_tests(df: pd.DataFrame) -> dict:
    """
    상위 2개 카테고리 기반:
    - Welch t-test(가격 평균 차이)
    - 카이제곱(고가 비율 차이)
    - Mann–Whitney U(평점 분포 차이)
    """
    res = {"available": False}

    top2 = df["category"].value_counts().index[:2].tolist()
    if len(top2) < 2:
        return res

    A, B = top2[0], top2[1]
    a_price = df.loc[df["category"] == A, "price_excl_tax"].dropna()
    b_price = df.loc[df["category"] == B, "price_excl_tax"].dropna()

    if len(a_price) < 2 or len(b_price) < 2:
        return res

    # Welch t-test
    t_stat, p_val = stats.ttest_ind(a_price, b_price, equal_var=False)

    # 95% CI for mean difference (approx; Welch-Satterthwaite)
    diff = float(a_price.mean() - b_price.mean())
    va = float(a_price.var(ddof=1))
    vb = float(b_price.var(ddof=1))
    na = len(a_price)
    nb = len(b_price)
    se = np.sqrt(va / na + vb / nb)
    dfw_num = (va / na + vb / nb) ** 2
    dfw_den = (va / na) ** 2 / (na - 1) + (vb / nb) ** 2 / (nb - 1)
    dfw = dfw_num / dfw_den if dfw_den != 0 else (na + nb - 2)
    ci = stats.t.interval(0.95, dfw, loc=diff, scale=se) if np.isfinite(dfw) else (np.nan, np.nan)

    # 고가 여부(중앙값 초과)
    med_price = df["price_excl_tax"].median(skipna=True)
    df2 = df.copy()
    df2["is_expensive"] = (df2["price_excl_tax"] > med_price).fillna(False)

    a_exp = df2.loc[df2["category"] == A, "is_expensive"]
    b_exp = df2.loc[df2["category"] == B, "is_expensive"]
    # 2x2 contingency
    cont = np.array([
        [int(a_exp.sum()), int((~a_exp).sum())],
        [int(b_exp.sum()), int((~b_exp).sum())],
    ])
    chi2, p_chi, dof, expected = stats.chi2_contingency(cont)

    rA = float(a_exp.mean()) if len(a_exp) else np.nan
    rB = float(b_exp.mean()) if len(b_exp) else np.nan

    # 평점 분포 (Mann–Whitney U)
    a_rat = df.loc[df["category"] == A, "rating_num"].dropna()
    b_rat = df.loc[df["category"] == B, "rating_num"].dropna()
    mw = None
    if len(a_rat) >= 2 and len(b_rat) >= 2:
        u_stat, p_mw = stats.mannwhitneyu(a_rat, b_rat, alternative="two-sided")
        # 효과크기 r(근사): z / sqrt(N)
        # scipy는 z를 직접 주지 않으므로 정규근사로 계산
        n1, n2 = len(a_rat), len(b_rat)
        mu = n1 * n2 / 2
        sigma = np.sqrt(n1 * n2 * (n1 + n2 + 1) / 12)
        z = (u_stat - mu) / sigma if sigma != 0 else np.nan
        r = float(z / np.sqrt(n1 + n2)) if np.isfinite(z) else np.nan
        mw = {
            "u": float(u_stat),
            "p": float(p_mw),
            "median_A": float(a_rat.median()),
            "median_B": float(b_rat.median()),
            "r": r,
            "nA": int(n1),
            "nB": int(n2),
        }

    res = {
        "available": True,
        "A": A, "B": B,
        "welch_t": {
            "diff_mean_A_minus_B": diff,
            "p": float(p_val),
            "t": float(t_stat),
            "ci95": [float(ci[0]), float(ci[1])] if ci is not None else [np.nan, np.nan],
            "nA": int(len(a_price)),
            "nB": int(len(b_price)),
        },
        "chi_square_expensive": {
            "p": float(p_chi),
            "chi2": float(chi2),
            "rates": {"A": rA, "B": rB},
            "contingency": cont.tolist(),
            "expected_min": float(np.min(expected)) if expected is not None else np.nan,
        },
        "mann_whitney_rating": mw,
    }
    return res


def correlations(df: pd.DataFrame) -> dict:
    """
    Pearson/Spearman 상관 (price vs rating/stock/reviews)
    """
    out = {}
    base = df[["price_excl_tax", "rating_num", "stock_qty", "n_reviews"]].copy()
    base = base.dropna(subset=["price_excl_tax"])
    for x in ["rating_num", "stock_qty", "n_reviews"]:
        sub = base[["price_excl_tax", x]].dropna()
        if len(sub) < 3:
            out[x] = None
            continue
        pr, pp = stats.pearsonr(sub["price_excl_tax"], sub[x])
        sr, sp = stats.spearmanr(sub["price_excl_tax"], sub[x])
        out[x] = {
            "pearson_r": float(pr), "pearson_p": float(pp),
            "spearman_rho": float(sr), "spearman_p": float(sp),
            "n": int(len(sub)),
        }
    return out


def regressions(df: pd.DataFrame) -> dict:
    """
    - 단순회귀: price ~ rating
    - 다중회귀: price ~ rating + stock + C(category)
    """
    res = {"simple": None, "multiple": None}

    dfm = df.copy()
    dfm = dfm.dropna(subset=["price_excl_tax"])

    # 단순회귀
    simple_df = dfm.dropna(subset=["rating_num"])
    if len(simple_df) >= 10:
        m1 = smf.ols("price_excl_tax ~ rating_num", data=simple_df).fit()
        res["simple"] = {
            "beta1": float(m1.params.get("rating_num", np.nan)),
            "p_beta1": float(m1.pvalues.get("rating_num", np.nan)),
            "r2": float(m1.rsquared),
            "n": int(m1.nobs),
        }

    # 다중회귀 (강건표준오차 HC1)
    multi_df = dfm.dropna(subset=["rating_num", "stock_qty", "category"])
    if len(multi_df) >= 30:
        m2 = smf.ols("price_excl_tax ~ rating_num + stock_qty + C(category)", data=multi_df).fit(cov_type="HC1")
        # 주요 계수 일부만 뽑기 (rating_num, stock_qty, 카테고리 더미 상위 2개)
        params = m2.params.to_dict()
        pvals = m2.pvalues.to_dict()

        # category 더미는 많을 수 있어 상위 2개만
        cat_keys = [k for k in params.keys() if k.startswith("C(category)[T.")]
        cat_keys = cat_keys[:2]

        picked = ["rating_num", "stock_qty"] + cat_keys
        coef_table = []
        for k in picked:
            if k in params:
                coef_table.append({
                    "term": k,
                    "coef": float(params[k]),
                    "p": float(pvals.get(k, np.nan)),
                })

        res["multiple"] = {
            "r2": float(m2.rsquared),
            "n": int(m2.nobs),
            "coefs": coef_table,
        }

    return res


# ---------------------------
# 시각화
# ---------------------------
def plot_price_distribution(df: pd.DataFrame, fig_dir: str) -> str:
    path = os.path.join(fig_dir, "price_distribution.png")
    s = df["price_excl_tax"].dropna()
    plt.figure()
    plt.hist(s, bins=20)
    plt.title("Price distribution (price_excl_tax)")
    plt.xlabel("price_excl_tax")
    plt.ylabel("count")
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    return path


def plot_top_categories(df: pd.DataFrame, fig_dir: str, topn: int = 10) -> str:
    path = os.path.join(fig_dir, "top_categories.png")
    vc = df["category"].value_counts().head(topn)
    plt.figure()
    plt.bar(vc.index.astype(str), vc.values)
    plt.title(f"Top-{topn} categories by count")
    plt.xlabel("category")
    plt.ylabel("count")
    plt.xticks(rotation=45, ha="right")
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    return path


def plot_avg_price_by_category(df: pd.DataFrame, fig_dir: str, topn: int = 10) -> str:
    path = os.path.join(fig_dir, "avg_price_by_category.png")
    topcats = df["category"].value_counts().head(topn).index
    sub = df[df["category"].isin(topcats)].copy()
    g = sub.groupby("category")["price_excl_tax"].mean().sort_values(ascending=False)

    plt.figure()
    plt.bar(g.index.astype(str), g.values)
    plt.title(f"Avg price by category (Top-{topn})")
    plt.xlabel("category")
    plt.ylabel("avg price_excl_tax")
    plt.xticks(rotation=45, ha="right")
    plt.savefig(path, dpi=150, bbox_inches="tight")
    plt.close()
    return path


# ---------------------------
# OpenAI API (Responses)
# ---------------------------
def gpt_text(system: str, user: str, model: str) -> str:
    """
    OpenAI Responses API로 텍스트 생성
    - 공식 Python SDK 예시: client.responses.create(..., input=...) :contentReference[oaicite:1]{index=1}
    """
    client = OpenAI()
    resp = client.responses.create(
        model=model,
        input=[
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
    )
    # SDK는 output_text 속성 제공(문서 예시 기준) :contentReference[oaicite:2]{index=2}
    return getattr(resp, "output_text", "").strip()


def build_3sentence_prompt(payload: dict) -> tuple[str, str]:
    system = "역할: 데이터 분석 코파일럿. 출력은 한국어로 간결하게."
    user = (
        "아래 JSON은 통계/검정/회귀 결과 요약이다.\n"
        "지시:\n"
        "1) 3문장으로만 작성.\n"
        "2) 문장1: 방향·크기(가능하면 diff/계수/상관)\n"
        "3) 문장2: 유의성(p)·불확실성(CI/R²/효과크기)\n"
        "4) 문장3: 실무 권고 1줄\n"
        "금지: 숫자만 나열, 과장된 해석, 원인 단정.\n\n"
        f"JSON:\n{json.dumps(payload, ensure_ascii=False, indent=2)}"
    )
    return system, user


def build_caption_prompt(chart_title: str, meta: dict) -> tuple[str, str]:
    system = "역할: 데이터 분석 코파일럿. 출력은 한국어."
    user = (
        f"아래 메타/수치 요약을 기반으로 '{chart_title}' 차트의 캡션 1줄을 작성해 주세요.\n"
        "형식: 제목 | 핵심 2포인트(↑/↓ 또는 높음/낮음) | 주의 1개(표본수/극단값)\n"
        "제한: 50자 내.\n\n"
        f"meta:\n{json.dumps(meta, ensure_ascii=False, indent=2)}"
    )
    return system, user


# ---------------------------
# 리포트 저장
# ---------------------------
def write_report_md(out_path: str, results: dict, gpt_report: str, gpt_caption: str, figs: dict) -> None:
    lines = []
    lines.append(f"# Statistical Report (auto)\n")
    lines.append(f"- Generated: {datetime.now().isoformat(timespec='seconds')}\n")
    lines.append("\n## GPT 3-sentence summary\n")
    lines.append(gpt_report.strip() + "\n")
    lines.append("\n## GPT chart caption (1 line)\n")
    lines.append(gpt_caption.strip() + "\n")

    lines.append("\n## Key results (JSON)\n")
    lines.append("```json\n")
    lines.append(json.dumps(results, ensure_ascii=False, indent=2))
    lines.append("\n```\n")

    lines.append("\n## Figures\n")
    for k, p in figs.items():
        lines.append(f"- {k}: `{p}`\n")

    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


# ---------------------------
# main
# ---------------------------
def main():
    load_dotenv()  # 사용자 선호: 항상 포함

    parser = argparse.ArgumentParser()
    parser.add_argument("--csv", default="books.csv", help="input csv path (default: books.csv)")
    parser.add_argument("--outdir", default="outputs", help="output directory")
    parser.add_argument("--figdir", default="fig", help="figure directory")
    parser.add_argument("--model", default="gpt-4o-mini", help="OpenAI model (default: gpt-4o-mini)")
    parser.add_argument("--winsorize", action="store_true", help="apply winsorize to price_excl_tax for stability")
    args = parser.parse_args()

    if not os.path.exists(args.csv):
        raise FileNotFoundError(f"CSV not found: {args.csv}")

    ensure_dir(args.outdir)
    ensure_dir(args.figdir)

    # 1) Load & schema
    df = pd.read_csv(args.csv)
    df = standardize_columns(df)
    df = add_synthetic_month(df)

    # 2) Optional winsorize for price (보고용으로 원본도 유지)
    if args.winsorize:
        df["price_excl_tax_w"] = winsorize_series(df["price_excl_tax"], limits=(0.01, 0.01))
    else:
        df["price_excl_tax_w"] = df["price_excl_tax"]

    # 3) Analysis
    basic = compute_basic_stats(df)
    kpi = make_kpi(df)
    tests = top2_category_tests(df)
    corr = correlations(df)
    regr = regressions(df)

    # 4) Figures
    figs = {
        "price_distribution": plot_price_distribution(df.assign(price_excl_tax=df["price_excl_tax_w"]), args.figdir),
        "top_categories": plot_top_categories(df, args.figdir, topn=10),
        "avg_price_by_category": plot_avg_price_by_category(df.assign(price_excl_tax=df["price_excl_tax_w"]), args.figdir, topn=10),
    }

    # 5) Prepare payload for GPT (핵심만)
    payload = {
        "basic_stats": basic,
        "top2_tests": tests,
        "correlations_price_vs": corr,
        "regressions": regr,
        "notes": {
            "winsorize_applied": bool(args.winsorize),
            "price_column_used": "price_excl_tax_w" if args.winsorize else "price_excl_tax",
            "n_rows": int(len(df)),
        }
    }

    # 6) Call OpenAI API
    # API Key는 환경변수 OPENAI_API_KEY로 로드되어야 합니다. :contentReference[oaicite:3]{index=3}
    if not os.getenv("OPENAI_API_KEY"):
        raise RuntimeError("OPENAI_API_KEY is not set. Put it in your .env or environment variables.")

    sys1, usr1 = build_3sentence_prompt(payload)
    gpt_report = gpt_text(sys1, usr1, model=args.model)

    # 캡션용 메타(예: 평균가 상/하위, 표본수, p95)
    topcats = df["category"].value_counts().head(2).index.tolist()
    meta = {
        "chart": "Avg price by category (Top-10)",
        "n_rows": int(len(df)),
        "top2_categories": topcats,
        "p95_price": float(df["price_excl_tax_w"].quantile(0.95)) if df["price_excl_tax_w"].notna().any() else None,
    }
    sys2, usr2 = build_caption_prompt("카테고리별 평균가격(Top-10)", meta)
    gpt_caption = gpt_text(sys2, usr2, model=args.model)

    # 7) Save KPI table & report
    kpi_path = os.path.join(args.outdir, "kpi_by_month.csv")
    kpi.to_csv(kpi_path, index=False, encoding="utf-8-sig")

    report_path = os.path.join(args.outdir, "report.md")
    write_report_md(report_path, payload, gpt_report, gpt_caption, figs)

    print("[OK] Saved:")
    print(" -", kpi_path)
    print(" -", report_path)
    for k, p in figs.items():
        print(f" - {k}: {p}")


if __name__ == "__main__":
    main()
