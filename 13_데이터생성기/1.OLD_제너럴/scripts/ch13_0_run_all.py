# ch13_0_run_all.py
# 13회차: 전체 실행(오케스트레이션 전용)

import subprocess
import sys
import os

def run(cmd, cwd):
    print(">", " ".join(cmd))
    subprocess.check_call(cmd, cwd=cwd)

def main():
    py = sys.executable
    root = os.path.dirname(os.path.dirname(__file__))  # .../ch13
    scripts_dir = os.path.join(root, "scripts")

    run([py, os.path.join(scripts_dir, "ch13_2_generate_basic_random.py")], cwd=root)
    run([py, os.path.join(scripts_dir, "ch13_3_generate_rule_based.py")], cwd=root)
    run([py, os.path.join(scripts_dir, "ch13_4_generate_scenario.py")], cwd=root)
    run([py, os.path.join(scripts_dir, "ch13_5_add_noise_bias.py")], cwd=root)
    run([py, os.path.join(scripts_dir, "ch13_6_save_dataset.py")], cwd=root)
    run([py, os.path.join(scripts_dir, "ch13_7_quick_validation.py")], cwd=root)

    print("DONE.")
    print("- data/ch13_generated_raw.csv")
    print("- data/ch13_generated_final.csv")
    print("- fig/ch13_price_distribution.png")
    print("- fig/ch13_rating_distribution.png")

if __name__ == "__main__":
    main()
