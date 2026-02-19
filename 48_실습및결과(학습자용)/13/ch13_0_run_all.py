# ch13_0_run_all.py
# 13회차: 전체 실행(오케스트레이션 전용)
#
# 목적(강의자료 관점):
# - scripts 폴더 없이, 프로젝트 루트에서 바로 실행합니다.
# - 결과물만 data/, fig/ 폴더에 생성합니다.

import subprocess
import sys

def run(cmd):
    print(">", " ".join(cmd))
    subprocess.check_call(cmd)

def main():
    py = sys.executable

    run([py, "ch13_2_generate_purchases.py",
         "--n_orders", "5000",
         "--start", "2025-01-01",
         "--end", "2025-01-31",
         "--out", "data/ch13_purchases_raw.csv"])

    run([py, "ch13_3_add_noise_anomalies.py",
         "--in_csv", "data/ch13_purchases_raw.csv",
         "--out", "data/ch13_purchases_noisy.csv",
         "--noise_rate", "0.01"])

    run([py, "ch13_4_visualize_time_patterns.py",
         "--csv", "data/ch13_purchases_raw.csv",
         "--fig_dir", "fig"])

    print("DONE.")
    print("- data/ch13_purchases_raw.csv")
    print("- data/ch13_purchases_noisy.csv")
    print("- fig/ch13_orders_by_day.png")
    print("- fig/ch13_orders_by_hour.png")
    print("- fig/ch13_heatmap_weekday_hour.png")

if __name__ == "__main__":
    main()
