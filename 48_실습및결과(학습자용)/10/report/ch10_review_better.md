# Chapter 10: Model Review (API)
- generated: 2025-12-16 02:40:40
- model: gpt-4o-mini
- prompt: prompts\ch10_review_better.md
- baseline: report\ch10_baseline.txt
- mis: report\misclassified_samples.csv

# ML 실험 리뷰

## (A) 한 문장 요약
현재 모델은 고평점 책을 잘 식별하지 못하고 있으며, 저평점 책에 대한 예측은 상대적으로 정확하다.

## (B) Confusion Matrix 분석
모델은 고평점(1) 책을 잘 예측하지 못하고 있으며, 5개의 FN(실제 1인데 0으로 예측) 사례가 발생했다. 반면, FP(실제 0인데 1로 예측)는 2개로 상대적으로 적어, 고평점 책을 놓치는 문제가 더 심각하다.

## (C) Threshold 조정 효과
Threshold를 낮추면 recall이 증가하지만 precision은 감소할 가능성이 높다. 반대로 threshold를 높이면 precision은 증가하나 recall은 감소할 수 있어, 두 지표 간의 trade-off가 발생한다.

## (D) 다음 실험 제안
1. **피처 엔지니어링**: 가격과 카테고리 외에 추가적인 피처를 도입하여 모델 성능을 개선할 수 있다.
2. **모델 다양화**: 다른 알고리즘(예: Random Forest, SVM)을 사용하여 성능을 비교하고 최적의 모델을 찾는다.
3. **Threshold 최적화**: precision과 recall의 균형을 맞추기 위해 최적의 threshold를 찾는 실험을 진행한다.

## (E) 오분류 샘플 p1 해석
p1이 0.4~0.6 근처인 경우, 모델이 해당 샘플에 대해 불확실성을 가지고 있음을 나타낸다. 이는 모델이 해당 샘플의 특성을 명확히 이해하지 못하고, 예측에 대한 신뢰도가 낮다는 것을 의미한다.
