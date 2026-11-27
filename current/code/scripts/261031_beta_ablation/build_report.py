"""Generate the beta-removal interpretation directly from saved numeric tables."""
from pathlib import Path
import json

from shared import OUT, load_csv

NAMES = {"A": "A 유지", "effect": "효과 후보 추가", "regulator": "조절 후보 추가"}


def table(headers, rows):
    def cell(value):
        return str(value).replace("|", "/")
    return "\n".join([
        "| " + " | ".join(headers) + " |",
        "|" + "|".join("---" for _ in headers) + "|",
        *["| " + " | ".join(cell(v) for v in row) + " |" for row in rows],
    ])


def selection_text(rows):
    descriptions = []
    for row in rows:
        lo, hi = float(row["lambda_lo"]), float(row["lambda_hi"])
        bound = f"{lo:.2f}–{hi:.2f}" if hi != float("inf") else f"{lo:.2f}–∞"
        names = "·".join(NAMES[n] for n in row["winners"].split("|"))
        descriptions.append(f"{names}: {bound}")
    return "; ".join(descriptions)


def main():
    contrasts = load_csv("beta_contrasts.csv")
    choices = load_csv("choice_intervals.csv")
    summaries = load_csv("direction_sizes.csv")
    checks = json.loads((OUT / "verification.json").read_text())
    spec = json.loads((OUT / "settings.json").read_text())
    index = {(float(r["alpha"]), float(r["rho"]), float(r["q"]), r["response"]): r
             for r in contrasts}
    line_numbers = {(float(r["alpha"]), float(r["rho"]), float(r["q"]), r["response"]): n
                    for n, r in enumerate(contrasts, 2)}
    representative = []
    input_rows = []
    choice_rows = []
    for alpha in (.25, .5):
        for q in (.05, .28):
            r = index[(alpha, 1., q, "K3")]
            g = index[(alpha, 1., q, "input")]
            representative.append([
                alpha, q, f'{float(r["mean_off"]):.6f}', f'{float(r["mean_on"]):.6f}',
                f'{float(r["ratio_off_a"]):.4f}', f'{float(r["ratio_on_a"]):.4f}',
                f'{100 * (1 - float(r["ratio_on_off"])):.2f}%',
            ])
            input_rows.append([alpha, q, f'{float(g["ratio_off_a"]):.4f}',
                               f'{float(g["ratio_on_a"]):.4f}',
                               f'{float(r["ratio_on_a"]):.4f}'])
            envelopes = []
            for beta in (0., .8):
                rows = [r for r in choices if float(r["alpha"]) == alpha
                        and float(r["rho"]) == 1. and float(r["q"]) == q
                        and r["response"] == "K3" and float(r["beta_max"]) == beta]
                envelopes.append(selection_text(rows))
            choice_rows.append([alpha, q, *envelopes])
    whole_grid = []
    for r in summaries:
        if r["response"] != "K3":
            continue
        on = int(r["joint_on_only"]) + int(r["joint_both"])
        off = int(r["joint_off_only"]) + int(r["joint_both"])
        whole_grid.append([
            r["rho"], r["alpha"],
            f'{float(r["ratio_on_off_min"]):.4f}–{float(r["ratio_on_off_max"]):.4f}',
            f'{off}/57', f'{on}/57',
        ])
    baseline = index[(.25, 1., .05, "K3")]
    parts = [
        "# β_max 단독 제거: 공유 흡수 변동 감쇠가 평균·variance·선택에 더하는 기여",
        "실행일: 2026-10-31. 고정된 가상 Figure 7 모형의 제거 대조다.",
        "## 핵심 판단",
        "**공유 Y의 명시적 감쇠 항은 현재 α=.25·ρ=1 설정에서 평균 증가만 남는 후보를 "
        "평균 증가·최종 variance 감소가 함께 성립하는 후보로 바꾼다.** "
        "β=0에서도 α의 흡수 변화는 남지만 이 조건에서는 안정화가 성립하지 않는다. "
        "β=.8은 같은 후보의 평균을 조금 낮추면서 절대 variance도 낮춘다. "
        "그 평균은 A보다 높게 유지되므로, 충분히 큰 λ에서는 기존 A로 돌아가던 선택도 "
        "조절 후보 유지로 달라진다. 이 판단의 조건별 원값은 beta_contrasts.csv와 "
        "choice_intervals.csv에 있다.",
        "## 같은 α·q에서의 직접 비교",
        f'아래는 s=.19·ρ=1·K=3이다. A 평균은 {float(baseline["mean_a"]):.6f}, '
        f'variance는 {float(baseline["var_a"]):.8f}다. V/V_A는 같은 반응의 A 대비 비이며, '
        "β 항에 의한 V 감소는 β=0의 동일 조절 후보 대비 감소율이다. 두 분모를 구별한다.",
        table(["α", "q", "평균 β=0", "평균 β=.8", "V/V_A β=0", "V/V_A β=.8",
               "β 항에 의한 V 감소"], representative),
        "대표 네 행의 원값 위치: " + " · ".join(
            f"beta_contrasts.csv:{line_numbers[(alpha, 1., q, 'K3')]}"
            for alpha in (.25, .5) for q in (.05, .28)) + ".",
        "α=.25에서는 β=.8을 넣은 후에도 평균이 A보다 높고, 최종 variance가 A보다 작다. "
        "α=.5·q=.28에서는 β 항이 같은 후보의 variance를 낮춰도 A보다 작은 수준에는 "
        "도달하지 못한다. 조절 항의 이득과 A 대비 최종 성공은 다른 판단이다.",
        "자료: [전체 β 차분](beta_contrasts.csv), "
        "[사전 지정 대표값](representatives.csv), [세 후보 전체 모멘트](moments.csv).",
        "## 포화 전 입력에서도 무엇이 달라졌는가",
        table(["α", "q", "G variance 비 β=0", "G variance 비 β=.8",
               "F variance 비 β=.8"], input_rows),
        "α=.25에서는 β 항을 넣으면 G도 A보다 덜 흔들리므로 최종 F의 포화만으로 "
        "성공이 만들어진 경우가 아니다. α=.5·q=.05의 G는 여전히 A보다 크게 흔들리며 "
        "F만 작아진다. 따라서 두 설정을 같은 종류의 상쇄 성공으로 묶지 않는다. "
        "흡수와 표적 관계 자체의 비선형성은 남아 있다.",
        "## 전체 조건의 방향과 크기",
        "q=0–.28의 57개 값을 모두 계산했다. 아래 성립은 같은 반응의 A 대비 평균 유지와 "
        "variance 감소가 함께 맞는 격자점 수다. 모형 격자의 개수이며 실제 본초의 성공률이 아니다.",
        table(["ρ", "α", "V_β=.8/V_β=0 범위", "공동 성립 β=0", "공동 성립 β=.8"],
              whole_grid),
        "K=3에서 ρ=.7·1의 모든 α·q는 β 항을 넣을 때 같은 후보의 variance가 줄고 "
        "평균도 조금 낮아졌다. ρ=0에서는 β 전후가 정확히 같았다. "
        "α=0은 평균 유지가 실패하고, α=.75는 β를 넣어도 최종 variance가 A보다 크다. "
        "ρ=1·α=.5의 공동 성립은 저장한 q≤.235의 48개 점에서 나타났고 q≥.24의 9개 점에서는 "
        "실패했다. 연속 경계의 위치를 이 격자만으로 확정하지 않는다.",
        "K=.5 포화 대조에서는 다른 결과도 있다. ρ=.7·1에서 β 항을 넣으면 최종 평균도 "
        "높아지고 variance는 작아졌다. α>0인 조건은 β=0에서도 이미 공동 성립했다. "
        "따라서 β 항이 모든 출력 설정에서 성공의 필수조건이거나 평균 손실을 항상 만든다고 "
        "일반화하지 않는다. 같은 G의 변화도 세 반응의 전체 표에서 확인할 수 있다.",
        "방향·최솟값·중앙값·최댓값은 [전체 집계](direction_sizes.csv), q의 낮음·중간·높음 "
        "각 19점은 [조건별 집계](q_strata.csv), 전체 차분의 8구간 histogram 원표는 "
        "[크기 분포](delta_histograms.csv)에 있다. β 전후 추가 배합의 총 명목량은 2로 같고 "
        "A 단독은 1이다. 총량을 새로 바꾸지 않아 실제 바뀐 q·α·ρ로 층화했다.",
        "## 후보 선택은 어떻게 달라졌는가",
        "각 β 조건에서 A·효과 후보·조절 후보의 U=μ−λV를 모든 λ≥0에서 비교했다. "
        "아래 숫자는 무차원 F 척도의 λ 경계이며 임상 선호 가중치가 아니다. "
        "표의 범위 내부에서는 표시한 후보가 최대이고 경계에서는 동률이다.",
        table(["α", "q", "β=0에서의 선택과 λ", "β=.8에서의 선택과 λ"], choice_rows),
        "α=.25에서는 β 항이 있을 때 큰 λ에서도 조절 후보가 A보다 유리하다. "
        "β 항이 없을 때는 평균 이득에도 variance 비용이 남아 충분히 큰 λ에서 A로 돌아간다. "
        "α=.5·q=.28에서는 β 항이 조절 후보의 선택 범위를 크게 넓히지만, "
        "그 variance가 A보다 커서 아주 큰 λ에서는 여전히 A가 선택된다. "
        "‘variance 감소 실패’를 ‘후보가 어떤 선호에서도 무가치하다’로 읽을 수 없는 이유다.",
        "λ=0은 평균만의 비교다. α=β=0에서는 조절 후보가 A와 동일한 효용 곡선이어서 "
        "A와 조절 후보를 공동 선택으로 기록했다. "
        "β=.8과 0의 후보를 한꺼번에 넣는 네 후보 선택이 아니라 두 모형 구조의 "
        "세 후보 선택을 비교한 결과다.",
        "자료: [전체 λ 구간](choice_intervals.csv), [선택이 다른 구간](choice_changes.csv), "
        "[조건별 순서·경계 변화](choice_case_summary.csv), [층별 집계](choice_summary.csv).",
        "## 이 항이 하는 일",
        "후보 노출 d와 p=d/(.25+d)는 β 전후에 같다. 기존 모형에서 β만 바꾸면 다음 식이 정확하다.",
        r"""
$$
R_A(\beta)-R_A(0)
=-0.5\,s\rho\,\beta\,p(1-\alpha p)Y.
$$
""",
        "Y가 양수인 높은 공유 흡수 조건에서는 A 흡수를 낮추고, Y가 음수인 낮은 조건에서는 "
        "A 흡수를 높인다. 후보가 직접 표적 입력을 더하지 않아도 기존 A의 조건별 반응을 "
        "압축하는 관계다. p는 Y와 후보 제조 변동 q에 따라 함께 변하므로 "
        "이 압축의 크기 자체도 변한다. 위 식은 p를 Y와 독립이라고 가정한 미분식이 아니다.",
        "α를 고정한 이번 대조는 β 항의 추가 기여를 분리한다. α가 만드는 "
        "R_A=(1−αp)R_pre+αp 관계도 민감도를 줄일 수 있으므로 β=0을 모든 조절 제거라고 "
        "부르지 않는다. G·F와 평균의 결과를 따로 계산해야 실제 선택 가치가 정해진다.",
        "## 방법·재현·검증",
        "기존 A량과 후보량은 각각 1, 후보 제조 성분은 .5+qZ, A 성분은 1+.2X다. "
        "기존 Figure 7의 여덟 독립 외생 좌표 X·Z·Y·U_A·U_B·W₁·W₂·W_F는 "
        "Unif[−√3,√3]이고 β 전후 같은 적분점을 사용했다. 기본 흡수율은 .5, "
        "후단 표적·기능 잡음 크기는 .12이며 전체 전방 함수는 원본을 그대로 호출했다. "
        "같은 A량과 α를 유지하되 A의 실제 흡수·표적 노출은 β가 바꿀 수 있다.",
        "주 계산은 seed 261029의 32,768점이며, 대표 q=.05·.28은 seed 261030·261031의 "
        "131,072점으로 반복했다. 같은 G를 input·K3·K05에서 평가했다. "
        "평균 유지·variance 감소의 수치 허용오차는 각각 10⁻⁷이다. "
        "s=.19는 앞선 사후 선정 단면을 유지했으며 새로 고른 성공 설정이 아니다. "
        "사전 조건은 [DESIGN.md](../../../code/scripts/261031_beta_ablation/DESIGN.md), "
        "실행 전 모수·해시는 [settings.json](settings.json)에 있다.",
        f'전체 {checks["moments_rows"]:,}행 모멘트와 {checks["contrast_rows"]:,}행 β 차분을 '
        f'검사했다. 기존 β=.8의 {checks["original_rows_reproduced"]:,}행과 '
        f'최대 차이는 {checks["max_original_error"]:.1g}였다. '
        f'대응 variance 항등식 최대 오차는 {checks["max_paired_variance_identity_error"]:.2g}, '
        f'흡수 차분의 정확식 최대 오차는 {checks["max_exact_uptake_change_identity_error"]:.2g}다.',
        f'대표값의 독립 seed 대조에서 {checks["repeat_choice_sequences_unchanged"]}개 '
        '선택 순서는 모두 같았고, λ 경계의 최대 상대 차이는 '
        f'{100 * checks["max_relative_switch_shift"]:.3f}%였다. '
        'α=.25·.5, 두 q·두 β의 8개 설정은 독립 4·5점 곱 구적법과 대조했다. '
        '자세한 수치 오차는 [검증 기록](verification.json)에 보존했다. '
        '적분점 수는 생물학적 n이 아니며 실제 본초 기전·임상 효과의 검증과 구별한다.',
        "재현 명령은 프로젝트 루트에서 다음 순서다.",
        "    python3 code/scripts/261031_beta_ablation/run_beta_ablation.py\n"
        "    python3 code/scripts/261031_beta_ablation/summarize.py\n"
        "    python3 code/scripts/261031_beta_ablation/verify.py\n"
        "    python3 code/scripts/261031_beta_ablation/build_report.py",
        "코드·함수·필드는 [README](../../../code/scripts/261031_beta_ablation/README.md)와 "
        "[define](../../../code/scripts/261031_beta_ablation/define.md)에 정리했다. "
        "핵심 model·moments·utility_intervals를 import했으며 원본 계산을 다시 구현하지 않았다. "
        "기존 모형·결과 해시가 유지됐다.",
        "## 논문에 더하는 판단",
        "이번 대조로 현재 모형의 ‘조절 후보가 왜 유리한가’를 더 구체적으로 설명할 수 있다. "
        "**같은 α와 후보 변동에서 공유 조건의 전달을 줄이는 항이 있어야 평균 이득과 "
        "절대 variance 감소가 함께 성립하는 조건이 있고, 그 항의 제거는 큰 λ에서의 "
        "후보 선택까지 바꾼다.** 한편 후보 자체 변동이나 큰 흡수 수준 변화가 남으면 "
        "그 항이 작동해도 최종 안정화는 실패할 수 있다. "
        "이는 β가 있는 가상 후보가 모든 상황에서 우수하다는 주장보다 구체적인 비교 결과다.",
        "Figure 7에서 α=.25의 긍정적 성공, α=.5의 후보 변동에 따른 실패와 선택 경계를 "
        "이 대조와 함께 읽게 하는 것이 적절하다. 실제 원고·figure의 배치 변경은 이번 계산과 별도다.",
    ]
    (OUT / "report.md").write_text("\n\n".join(parts) + "\n")
    print(OUT / "report.md")


if __name__ == "__main__":
    main()
