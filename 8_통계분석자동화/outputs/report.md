# Statistical Report (auto)

- Generated: 2025-12-15T21:24:07


## GPT 3-sentence summary

가격은 평균 34.56로, 평점과 재고 수량과 각각 약한 상관관계를 보입니다. 유의성 분석 결과, 가격과 평점 간의 상관(p=0.227)과 회귀 계수는 통계적으로 유의하지 않았습니다. 따라서 제품 가격 설정시 추가적인 데이터 분석 및 소비자 피드백을 반영하는 것이 필요합니다.


## GPT chart caption (1 line)

카테고리별 평균가격(Top-10) | Sequential Art↑, Nonfiction↑ | 극단값 주의 (P95: 56.40)


## Key results (JSON)

```json

{
  "basic_stats": {
    "price_excl_tax": {
      "count": 100,
      "missing_rate": 0.0,
      "mean": 34.5607,
      "median": 34.775000000000006,
      "std": 14.638531019680265,
      "q1": 19.8975,
      "q3": 47.9675,
      "iqr": 28.07,
      "p01": 12.8132,
      "p99": 57.318000000000005
    },
    "rating_num": {
      "count": 100,
      "missing_rate": 0.0,
      "mean": 2.93,
      "median": 3.0,
      "std": 1.4231491613156841,
      "q1": 2.0,
      "q3": 4.0,
      "iqr": 2.0,
      "p01": 1.0,
      "p99": 5.0
    },
    "stock_qty": {
      "count": 100,
      "missing_rate": 0.0,
      "mean": 17.18,
      "median": 16.0,
      "std": 1.479694208103468,
      "q1": 16.0,
      "q3": 19.0,
      "iqr": 3.0,
      "p01": 16.0,
      "p99": 20.02000000000001
    },
    "n_reviews": {
      "count": 100,
      "missing_rate": 0.0,
      "mean": 0.0,
      "median": 0.0,
      "std": 0.0,
      "q1": 0.0,
      "q3": 0.0,
      "iqr": 0.0,
      "p01": 0.0,
      "p99": 0.0
    }
  },
  "top2_tests": {
    "available": true,
    "A": "Sequential Art",
    "B": "Nonfiction",
    "welch_t": {
      "diff_mean_A_minus_B": -0.5760714285714208,
      "p": 0.9190098577793318,
      "t": -0.10279557927768208,
      "ci95": [
        -12.164313265607307,
        11.012170408464465
      ],
      "nA": 14,
      "nB": 12
    },
    "chi_square_expensive": {
      "p": 0.9757868786265219,
      "chi2": 0.0009212018140589504,
      "rates": {
        "A": 0.5,
        "B": 0.4166666666666667
      },
      "contingency": [
        [
          7,
          7
        ],
        [
          5,
          7
        ]
      ],
      "expected_min": 5.538461538461538
    },
    "mann_whitney_rating": {
      "u": 76.0,
      "p": 0.6936375359164084,
      "median_A": 3.0,
      "median_B": 3.0,
      "r": -0.08069700435584033,
      "nA": 14,
      "nB": 12
    }
  },
  "correlations_price_vs": {
    "rating_num": {
      "pearson_r": -0.12174127007413628,
      "pearson_p": 0.22758596442723897,
      "spearman_rho": -0.12204484274944345,
      "spearman_p": 0.22642008456950055,
      "n": 100
    },
    "stock_qty": {
      "pearson_r": 0.10831375014280578,
      "pearson_p": 0.2834150388658348,
      "spearman_rho": 0.09643369144149623,
      "spearman_p": 0.3398611898515669,
      "n": 100
    },
    "n_reviews": {
      "pearson_r": NaN,
      "pearson_p": NaN,
      "spearman_rho": NaN,
      "spearman_p": NaN,
      "n": 100
    }
  },
  "regressions": {
    "simple": {
      "beta1": -1.2522323076155806,
      "p_beta1": 0.22758596442723938,
      "r2": 0.014820936839263554,
      "n": 100
    },
    "multiple": {
      "r2": 0.21917549259468627,
      "n": 100,
      "coefs": [
        {
          "term": "rating_num",
          "coef": -0.8154398203976974,
          "p": 0.5544889700453723
        },
        {
          "term": "stock_qty",
          "coef": 0.8124154304118177,
          "p": 0.5883317775941194
        },
        {
          "term": "C(category)[T.Art]",
          "coef": 13.354784887733118,
          "p": 0.12230232292249703
        },
        {
          "term": "C(category)[T.Business]",
          "coef": 1.7023694573213142,
          "p": 0.8547662196593359
        }
      ]
    }
  },
  "notes": {
    "winsorize_applied": false,
    "price_column_used": "price_excl_tax",
    "n_rows": 100
  }
}

```


## Figures

- price_distribution: `fig\price_distribution.png`

- top_categories: `fig\top_categories.png`

- avg_price_by_category: `fig\avg_price_by_category.png`
