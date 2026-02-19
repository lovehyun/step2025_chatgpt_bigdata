# Chapter 10: Model Review (API)
- generated: 2025-12-16 02:04:51
- model: gpt-4o-mini
- prompt: prompts\ch10_review.md
- baseline: report\ch10_baseline.txt
- mis: report\misclassified_samples.csv

# ML 실험 리뷰

## (A) 한 문장 요약
현재 모델은 클래스 0에 대해 상대적으로 높은 성능을 보이나, 클래스 1에 대한 예측 성능이 매우 낮아 전반적인 성능이 저조하다.

## (B) Confusion Matrix 분석
Confusion matrix에 따르면, 모델은 클래스 1에서 5개의 False Negative (FN)를 발생시켰고, 이는 모델이 클래스 1을 제대로 식별하지 못하고 있다는 것을 의미한다. 반면, 클래스 0에 대한 False Positive (FP)는 2개로 상대적으로 적어, 클래스 0에 대한 예측은 비교적 안정적이다.

## (C) Threshold 조정 시 Precision/Recall 변화
Threshold를 낮추면 recall이 증가할 가능성이 높지만 precision은 감소할 수 있다, 이는 더 많은 양성 예측을 생성하기 때문입니다. 반대로 threshold를 높이면 precision은 증가할 수 있지만 recall은 감소할 수 있어, 양성 예측의 신뢰도가 높아지지만 놓치는 사례가 많아질 수 있다.

## (D) 다음 실험 제안
1. **Threshold 조정 실험**: 다양한 threshold를 설정하여 precision과 recall의 균형을 맞추는 최적의 값을 찾기 위해. 
2. **모델 아키텍처 변경**: 더 복잡한 모델(예: 딥러닝 모델)로 전환하여 클래스 1에 대한 예측 성능을 개선하기 위해.
3. **데이터 증강**: 클래스 1의 샘플을 늘려 모델이 더 많은 학습 기회를 갖도록 하여 성능을 향상시키기 위해.

## (E) 오분류 샘플에서 p1이 0.4~0.6 근처인 케이스 설명
p1이 0.4~0.6인 경우는 모델이 해당 샘플을 양성으로 분류할지 음성으로 분류할지에 대한 확신이 낮음을 나타낸다. 이는 경계선에 있는 샘플로, 모델이 이들에 대해 더 많은 학습이 필요함을 시사한다.
