"""Verify Vol.02 mathematical models and generate high-precision SVG figures."""

from __future__ import annotations

import math
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "data" / "issues" / "vol-02" / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def verify_bayes() -> dict:
    """Verify Bayes base-rate fallacy, Yangcheon case, and sequential odds updates."""
    n = 240
    p = 0.05
    sens = 0.95
    spec = 0.95
    fpr = 1.0 - spec

    users = n * p
    non_users = n * (1.0 - p)
    tp = users * sens
    fn = users * (1.0 - sens)
    fp = non_users * fpr
    tn = non_users * spec
    ppv = tp / (tp + fp)

    assert math.isclose(users, 12.0)
    assert math.isclose(non_users, 228.0)
    assert math.isclose(tp, 11.4)
    assert math.isclose(fp, 11.4)
    assert math.isclose(ppv, 0.50)

    # Yangcheon 240-student case: 170 flagged, 10 self-reported
    yc_n, yc_flag, yc_self = 240, 170, 10
    yc_non = yc_n - yc_self
    yc_fp = yc_flag - yc_self
    yc_fpr = yc_fp / yc_non
    yc_ppv = yc_self / yc_flag
    assert math.isclose(yc_fpr, 160 / 230, rel_tol=1e-9)
    assert math.isclose(yc_ppv, 10 / 170, rel_tol=1e-9)

    # Sequential odds update
    prior_odds = p / (1.0 - p)
    lr1 = sens / fpr
    post1_odds = prior_odds * lr1
    post1_prob = post1_odds / (1.0 + post1_odds)
    lr2 = 10.0
    post2_odds = post1_odds * lr2
    post2_prob = post2_odds / (1.0 + post2_odds)
    assert math.isclose(lr1, 19.0)
    assert math.isclose(post1_prob, 0.50)
    assert math.isclose(post2_prob, 10.0 / 11.0)

    def ppv_fn(prev: float, s: float, f: float) -> float:
        denom = s * prev + f * (1.0 - prev)
        return (s * prev) / denom if denom > 0 else 0.0

    return {
        "n": n,
        "users": users,
        "non_users": non_users,
        "tp": tp,
        "fn": fn,
        "fp": fp,
        "tn": tn,
        "ppv": ppv,
        "yc_fpr": yc_fpr,
        "yc_ppv": yc_ppv,
        "lr1": lr1,
        "lr2": lr2,
        "post2_prob": post2_prob,
        "ppv_fn": ppv_fn,
    }


def verify_csat() -> dict:
    nd = NormalDist(0.0, 1.0)
    z04 = nd.inv_cdf(0.96)
    phi04 = nd.pdf(z04)
    bin_km = phi04 * 0.05
    bin_inq = phi04 * 0.10
    assert math.isclose(z04, 1.750686, abs_tol=1e-4)
    assert math.isclose(phi04, 0.08617, abs_tol=1e-3)
    pct_change_perfect = (605 - 780) / 780 * 100.0
    assert math.isclose(pct_change_perfect, -22.4359, abs_tol=0.05)
    return {
        "z04": z04,
        "phi04": phi04,
        "bin_km_pct": bin_km * 100.0,
        "bin_inq_pct": bin_inq * 100.0,
        "pct_change_perfect": pct_change_perfect,
        "total_2026_est": round(21797 / 0.0462),
        "total_2027": 488134,
        "nd": nd,
    }


def verify_mercator() -> list[tuple[float, str, float]]:
    pts = [
        (0.0, "적도 (0°)", 1.0 / (math.cos(math.radians(0.0)) ** 2)),
        (37.5, "서울 (37.5°)", 1.0 / (math.cos(math.radians(37.5)) ** 2)),
        (51.5, "런던 (51.5°)", 1.0 / (math.cos(math.radians(51.5)) ** 2)),
        (60.0, "60° (정확히 4배)", 1.0 / (math.cos(math.radians(60.0)) ** 2)),
        (72.0, "그린란드 (72°)", 1.0 / (math.cos(math.radians(72.0)) ** 2)),
        (75.0, "북극권 인근 (75°)", 1.0 / (math.cos(math.radians(75.0)) ** 2)),
    ]
    assert math.isclose(pts[3][2], 4.0, rel_tol=1e-9)
    return pts


def verify_bonferroni() -> dict:
    log10_seq = 64000 * math.log10(4.0)
    alpha = 0.05
    n_hyp = 270
    fwer = 1.0 - (1.0 - alpha) ** n_hyp
    exp_fp = n_hyp * alpha
    bonf_alpha = alpha / n_hyp
    prelim_rate = 4 / 270 * 100.0
    assert math.isclose(exp_fp, 13.5)
    assert fwer > 0.999998
    return {
        "log10_seq": log10_seq,
        "alpha": alpha,
        "n_hyp": n_hyp,
        "fwer": fwer,
        "exp_fp": exp_fp,
        "bonf_alpha": bonf_alpha,
        "prelim_rate": prelim_rate,
    }


def build_fig_bayes_grid(b: dict) -> str:
    """Left-right SVG: 240-student icon array + 2x2 contingency table showing PPV=50%."""
    w, h = 920, 420
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="240명 학급 단위 격자로 본 AI 판별기 기저율 오류">',
        "<defs><style>",
        '  .t { font-family: "IBM Plex Sans KR", sans-serif; font-size: 14.5px; font-weight: 700; fill: #14171C; }',
        '  .s { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11.5px; fill: #4E5560; }',
        '  .lbl { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11px; font-weight: 700; }',
        '  .mono { font-family: "JetBrains Mono", sans-serif; font-size: 12px; font-weight: 700; }',
        "</style></defs>",
        f'<rect width="{w}" height="{h}" rx="12" fill="#F6F3EB"/>',
        '<text x="30" y="32" class="t">정확도 95% AI 판별기를 240명 학급(실제 사용률 5%)에 적용했을 때 일어나는 일</text>',
        '<text x="30" y="50" class="s">민감도 95% · 특이도 95%(위양성률 5%)일 때, 적발된 약 23명 중 절반은 무고한 학생입니다 (양성예측도 PPV = 50.0%)</text>',
        '<rect x="30" y="66" width="510" height="312" rx="8" fill="#FCFBF8" stroke="#D8D2C5"/>',
    ]

    # 20 columns x 12 rows = 240 dots
    cols, rows = 20, 12
    gx0, gy0, dx, dy = 56, 98, 23.8, 21.5
    for idx in range(240):
        r = idx // cols
        c = idx % cols
        cx = gx0 + c * dx
        cy = gy0 + r * dy
        if idx < 11:
            col = "#0E6BA8"  # True Positive (11.4 -> 11 dots)
        elif idx == 11:
            col = "#93C5E8"  # False Negative (~0.6 -> 1 light blue dot)
        elif idx < 23:
            col = "#D94E28"  # False Positive (11.4 -> 11 dots)
        else:
            col = "#D5D9DF"  # True Negative (216.6 -> 217 dots)
        lines.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="6.6" fill="{col}"/>')

    # Legend under dot grid
    ly = 362
    for lx, col, txt in [
        (52, "#0E6BA8", "진양성 TP ≈ 11.4"),
        (178, "#93C5E8", "미탐 FN ≈ 0.6"),
        (292, "#D94E28", "위양성(오탐) FP ≈ 11.4"),
        (444, "#C0C6CF", "정상 TN ≈ 216.6"),
    ]:
        lines.append(f'<circle cx="{lx}" cy="{ly-4}" r="5" fill="{col}"/>')
        lines.append(f'<text x="{lx+10}" y="{ly}" class="s">{txt}</text>')

    # Right 2x2 table + PPV bar
    rx = 562
    lines.append(f'<rect x="{rx}" y="66" width="328" height="312" rx="8" fill="#FFFFFF" stroke="#D8D2C5"/>')
    lines.append(f'<text x="{rx+18}" y="94" class="t" font-size="13">2×2 분할표 (전체 N = 240명)</text>')

    # Table grid
    tx, ty = rx + 18, 112
    cw = [96, 98, 98]
    rh = 44
    headers = ["구분", "판별기 양성(+)", "판별기 음성(-)"]
    for i, htxt in enumerate(headers):
        xx = tx + sum(cw[:i])
        lines.append(f'<rect x="{xx}" y="{ty}" width="{cw[i]}" height="32" fill="#ECE7DA" stroke="#CFC8B8"/>')
        lines.append(f'<text x="{xx+cw[i]/2:.1f}" y="{ty+20}" text-anchor="middle" class="lbl" fill="#15181C">{htxt}</text>')

    table_rows = [
        ("실제 사용 (12명)", "TP = 11.4", "FN = 0.6", "#E8F2F9", "#0E6BA8"),
        ("비사용 (228명)", "FP = 11.4", "TN = 216.6", "#FCEEE9", "#D94E28"),
    ]
    for ri, (rlbl, v1, v2, bg1, fg1) in enumerate(table_rows):
        yy = ty + 32 + ri * rh
        lines.append(f'<rect x="{tx}" y="{yy}" width="{cw[0]}" height="{rh}" fill="#FBF9F4" stroke="#CFC8B8"/>')
        lines.append(f'<text x="{tx+8}" y="{yy+26}" class="lbl" fill="#3D434D">{rlbl}</text>')
        lines.append(f'<rect x="{tx+cw[0]}" y="{yy}" width="{cw[1]}" height="{rh}" fill="{bg1}" stroke="#CFC8B8"/>')
        lines.append(f'<text x="{tx+cw[0]+cw[1]/2:.1f}" y="{yy+27}" text-anchor="middle" class="mono" fill="{fg1}">{v1}</text>')
        lines.append(f'<rect x="{tx+cw[0]+cw[1]}" y="{yy}" width="{cw[2]}" height="{rh}" fill="#FFFFFF" stroke="#CFC8B8"/>')
        lines.append(f'<text x="{tx+cw[0]+cw[1]+cw[2]/2:.1f}" y="{yy+27}" text-anchor="middle" class="mono" fill="#525965">{v2}</text>')

    # PPV Ratio bar
    lines.append(f'<text x="{rx+18}" y="264" class="lbl" fill="#15181C">양성 판정자 22.8명 중 실제 사용자 비율 (PPV)</text>')
    lines.append(f'<rect x="{rx+18}" y="276" width="146" height="32" rx="4" fill="#0E6BA8"/>')
    lines.append(f'<rect x="{rx+164}" y="276" width="146" height="32" rx="4" fill="#D94E28"/>')
    lines.append(f'<text x="{rx+91}" y="296" text-anchor="middle" class="lbl" fill="#FFF">실제 50.0% (11.4명)</text>')
    lines.append(f'<text x="{rx+237}" y="296" text-anchor="middle" class="lbl" fill="#FFF">오탐 50.0% (11.4명)</text>')
    lines.append(f'<rect x="{rx+18}" y="322" width="292" height="40" rx="6" fill="#F4FAF7" stroke="#157A58"/>')
    lines.append(f'<text x="{rx+28}" y="346" class="lbl" fill="#157A58">P(사용 | +) = 11.4 / (11.4 + 11.4) = 0.50</text>')

    lines.append(
        '<text x="30" y="402" class="s">※ 원 점 개수는 240명 정수 표현을 위해 TP=11, FN=1, FP=11, TN=217로 반올림 시각화했으며, 분할표는 기댓값(소수 첫째 자리)을 표시했습니다.</text>'
    )
    lines.append("</svg>")
    return "\n".join(lines)


def build_fig_ppv_curves(b: dict) -> str:
    """Line chart: Base rate P(A) vs PPV P(A|+) for FPR=1%, 5%, 10% (Sensitivity=95%)."""
    w, h = 900, 420
    ox, oy, pw, ph = 80, 62, 760, 286

    def px(prev: float) -> float:
        return ox + prev / 0.50 * pw

    def py(ppv: float) -> float:
        return oy + ph - ppv * ph

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="실제 AI 사용률에 따른 양성예측도 곡선">',
        "<defs><style>",
        '  .t { font-family: "IBM Plex Sans KR", sans-serif; font-size: 14.5px; font-weight: 700; fill: #14171C; }',
        '  .s { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11.5px; fill: #525965; }',
        '  .ax { font-family: "JetBrains Mono", sans-serif; font-size: 10.5px; fill: #4E5560; }',
        '  .badge { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11px; font-weight: 700; }',
        "</style></defs>",
        f'<rect width="{w}" height="{h}" rx="12" fill="#F6F3EB"/>',
        '<text x="30" y="30" class="t">실제 AI 사용률(기저율)에 따른 양성예측도 P(A|+) 변화 (민감도 95% 고정)</text>',
        '<text x="30" y="48" class="s">사용률이 낮은 교실일수록 위양성률이 조금만 높아져도 판별기 지목의 신뢰도가 급격히 무너집니다</text>',
        f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="6" fill="#FCFBF8" stroke="#D8D2C5"/>',
    ]

    for yv in (0.0, 0.25, 0.5, 0.75, 1.0):
        yy = py(yv)
        lines.append(f'<line x1="{ox}" y1="{yy:.1f}" x2="{ox+pw}" y2="{yy:.1f}" stroke="#ECE8DF"/>')
        lines.append(f'<text x="{ox-8}" y="{yy+4:.1f}" text-anchor="end" class="ax">{int(yv*100)}%</text>')
    for xv in (0.0, 0.05, 0.10, 0.20, 0.30, 0.40, 0.50):
        xx = px(xv)
        lines.append(f'<line x1="{xx:.1f}" y1="{oy}" x2="{xx:.1f}" y2="{oy+ph}" stroke="#ECE8DF"/>')
        lines.append(f'<text x="{xx:.1f}" y="{oy+ph+18}" text-anchor="middle" class="ax">{int(xv*100)}%</text>')

    prevs = [i * 0.005 for i in range(101)]
    curves = [
        (0.01, "#157A58", "위양성률 1% (초정밀)"),
        (0.05, "#0E6BA8", "위양성률 5% (정확도 95%)"),
        (0.10, "#D94E28", "위양성률 10% (일반 상용)"),
    ]
    for fpr, col, _ in curves:
        pts = " ".join(f"{px(p):.1f},{py(b['ppv_fn'](p, 0.95, fpr)):.1f}" for p in prevs)
        lines.append(f'<polyline fill="none" stroke="{col}" stroke-width="2.8" points="{pts}"/>')

    # Highlight p=5% vertical marker
    x05 = px(0.05)
    lines.append(f'<line x1="{x05:.1f}" y1="{oy}" x2="{x05:.1f}" y2="{oy+ph}" stroke="#4E5560" stroke-width="1.2" stroke-dasharray="4 3"/>')
    for fpr, col, dy in [(0.01, "#157A58", -12), (0.05, "#0E6BA8", 18), (0.10, "#D94E28", 18)]:
        pv = b["ppv_fn"](0.05, 0.95, fpr)
        yy = py(pv)
        lines.append(f'<circle cx="{x05:.1f}" cy="{yy:.1f}" r="5" fill="{col}" stroke="#FFF" stroke-width="1.5"/>')
        lines.append(f'<text x="{x05+8:.1f}" y="{yy+dy:.1f}" class="badge" fill="{col}">p=5% → {pv*100:.1f}%</text>')

    # Legend
    lx, ly = ox + pw - 235, oy + ph - 98
    lines.append(f'<rect x="{lx}" y="{ly}" width="218" height="80" rx="6" fill="rgba(255,255,255,0.95)" stroke="#D8D2C5"/>')
    for i, (fpr, col, lbl) in enumerate(curves):
        lines.append(f'<line x1="{lx+12}" y1="{ly+20+i*22}" x2="{lx+36}" y2="{ly+20+i*22}" stroke="{col}" stroke-width="2.8"/>')
        lines.append(f'<text x="{lx+44}" y="{ly+24+i*22}" class="s">{lbl}</text>')

    # Annotation box for Yangcheon case
    lines.append(f'<rect x="{ox+260}" y="{oy+16}" width="320" height="44" rx="6" fill="#FFF3EE" stroke="#D94E28"/>')
    lines.append(f'<text x="{ox+272}" y="{oy+35}" class="badge" fill="#B63A17">양천구 고교 실사례(240명 중 지목 170명·자진 10명)</text>')
    lines.append(f'<text x="{ox+272}" y="{oy+52}" class="s" fill="#6E2E1C">최악 가정 시 위양성률 69.6% · 양성예측도 단 5.9%</text>')

    lines.append(f'<text x="{ox+pw/2:.1f}" y="{oy+ph+42}" text-anchor="middle" class="s">집단 내 실제 AI 사용률 p = P(A)</text>')
    lines.append(f'<text x="24" y="{oy+ph/2:.1f}" text-anchor="middle" transform="rotate(-90 24 {oy+ph/2:.1f})" class="s">양성예측도 P(A | +)</text>')
    lines.append("</svg>")
    return "\n".join(lines)


def build_fig_radar_csat_step(c: dict) -> str:
    """Normal tail Z >= 1.5 showing 4% continuous cutoff vs discrete standard score steps."""
    w, h = 900, 380
    ox, oy, pw, ph = 72, 62, 500, 240
    z_min, z_max = 1.2, 2.3
    y_max = 0.22
    nd = c["nd"]

    def px(z: float) -> float:
        return ox + (z - z_min) / (z_max - z_min) * pw

    def py(d: float) -> float:
        return oy + ph - (d / y_max) * ph

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="수능 1등급 연속 정규분포 4퍼센트와 정수 표준점수 계단 점프">',
        "<defs><style>",
        '  .t { font-family: "IBM Plex Sans KR", sans-serif; font-size: 14px; font-weight: 700; fill: #14171C; }',
        '  .s { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11px; fill: #4E5560; }',
        '  .ax { font-family: "JetBrains Mono", sans-serif; font-size: 10px; fill: #4E5560; }',
        '  .b { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11px; font-weight: 700; }',
        "</style></defs>",
        f'<rect width="{w}" height="{h}" rx="12" fill="#F6F3EB"/>',
        '<text x="30" y="30" class="t">수능 1등급이 4%를 넘는 이유: 연속 정규곡선 vs 정수 표준점수 계단(동점자 전원 1등급)</text>',
        '<text x="30" y="48" class="s">국·수(S=20Z+100)는 1점당 ΔZ=0.05, 탐구(S=10Z+50)는 ΔZ=0.10으로 계급폭이 2배 넓어 동점자 초과 폭이 커집니다</text>',
        f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="6" fill="#FCFBF8" stroke="#D8D2C5"/>',
    ]

    # Discrete bins of width dZ=0.05 starting near z=1.60..2.10
    for k in range(12):
        zb = 1.60 + k * 0.05
        zm = zb + 0.025
        hval = nd.pdf(zm)
        is_1st = zb >= 1.70
        fill = "rgba(217,78,40,0.28)" if (1.70 <= zb < 1.75) else ("rgba(14,107,168,0.24)" if is_1st else "rgba(180,186,196,0.22)")
        stroke = "#D94E28" if (1.70 <= zb < 1.75) else ("#0E6BA8" if is_1st else "#B5BCC6")
        lines.append(f'<rect x="{px(zb):.1f}" y="{py(hval):.1f}" width="{px(zb+0.05)-px(zb):.1f}" height="{oy+ph-py(hval):.1f}" fill="{fill}" stroke="{stroke}" stroke-width="1"/>')

    # Continuous normal PDF curve
    zs = [z_min + i * 0.01 for i in range(111)]
    pts = " ".join(f"{px(z):.1f},{py(nd.pdf(z)):.1f}" for z in zs)
    lines.append(f'<polyline fill="none" stroke="#15181C" stroke-width="2.4" points="{pts}"/>')

    # z_0.04 line
    xz = px(c["z04"])
    lines.append(f'<line x1="{xz:.1f}" y1="{oy}" x2="{xz:.1f}" y2="{oy+ph}" stroke="#157A58" stroke-width="2.2" stroke-dasharray="5 3"/>')
    lines.append(f'<text x="{xz+4:.1f}" y="{oy+18}" class="b" fill="#157A58">이론 4.00%선</text>')
    lines.append(f'<text x="{xz+4:.1f}" y="{oy+34}" class="ax" fill="#157A58">z = {c["z04"]:.3f}</text>')

    # Callout for tie jump
    lines.append(f'<text x="{px(1.725):.1f}" y="{oy+ph-12}" text-anchor="middle" class="b" fill="#B63A17">동점</text>')
    for zv in (1.2, 1.4, 1.6, 1.8, 2.0, 2.2):
        lines.append(f'<text x="{px(zv):.1f}" y="{oy+ph+16}" text-anchor="middle" class="ax">{zv:.1f}</text>')
    lines.append(f'<text x="{ox+pw/2:.1f}" y="{oy+ph+38}" text-anchor="middle" class="s">표준화 점수 Z (국·수 1점 간격 ΔZ = 0.05)</text>')

    # Right panel: 2026 vs 2027 verified CSAT summary
    rx = ox + pw + 22
    lines.append(f'<rect x="{rx}" y="{oy}" width="284" height="{ph}" rx="8" fill="#FFF" stroke="#D8D2C5"/>')
    lines.append(f'<text x="{rx+16}" y="{oy+28}" class="t" font-size="12.5">실측 데이터 비교 (2026 vs 2027 수능)</text>')
    lines.append(f'<text x="{rx+16}" y="{oy+56}" class="b" fill="#0E6BA8">● 2026 수학 1등급 (128점컷)</text>')
    lines.append(f'<text x="{rx+24}" y="{oy+74}" class="s">21,797명 (4.62%) · 만점 780명 (139점)</text>')
    lines.append(f'<text x="{rx+16}" y="{oy+104}" class="b" fill="#D94E28">● 2027 수학 (응시 488,134명)</text>')
    lines.append(f'<text x="{rx+24}" y="{oy+122}" class="s">만점 605명 (-22.4%) · 1등급컷 127점</text>')
    lines.append(f'<text x="{rx+16}" y="{oy+152}" class="b" fill="#157A58">● 2027 선택과목 비율</text>')
    # Horizontal stacked bar
    bx, by, bw = rx + 16, oy + 164, 250
    lines.append(f'<rect x="{bx}" y="{by}" width="{bw*0.6415:.1f}" height="22" fill="#0E6BA8"/>')
    lines.append(f'<rect x="{bx+bw*0.6415:.1f}" y="{by}" width="{bw*0.3321:.1f}" height="22" fill="#D94E28"/>')
    lines.append(f'<rect x="{bx+bw*0.9736:.1f}" y="{by}" width="{bw*0.0264:.1f}" height="22" fill="#157A58"/>')
    lines.append(f'<text x="{bx}" y="{by+38}" class="s">확통 64.15% · 미적 33.21% · 기하 2.63%</text>')
    lines.append(f'<text x="{bx}" y="{by+60}" class="s" fill="#B63A17" font-weight="700">탐구(ΔZ=0.10) 예: 생윤 1등급 7.36%</text>')

    lines.append("</svg>")
    return "\n".join(lines)


def build_fig_radar_mercator(pts: list[tuple[float, str, float]]) -> str:
    w, h = 880, 340
    ox, oy, pw, ph = 148, 58, 670, 224
    max_val = 16.0

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="메르카토르 도법 위도별 면적 확대율 sec 제곱 그래프">',
        "<defs><style>",
        '  .t { font-family: "IBM Plex Sans KR", sans-serif; font-size: 14px; font-weight: 700; fill: #14171C; }',
        '  .s { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11.5px; fill: #4E5560; }',
        '  .mono { font-family: "JetBrains Mono", sans-serif; font-size: 11px; font-weight: 700; }',
        "</style></defs>",
        f'<rect width="{w}" height="{h}" rx="12" fill="#F6F3EB"/>',
        '<text x="30" y="30" class="t">메르카토르 도법의 위도별 면적 확대율: A_map / A_true = sec²(φ)</text>',
        '<text x="30" y="48" class="s">수능·모평 세계지도 10장 모두 메르카토르 계열 — 고위도로 갈수록 면적이 폭증해 아프리카(그린란드의 ~14배)가 작아 보입니다</text>',
        f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="6" fill="#FCFBF8" stroke="#D8D2C5"/>',
    ]

    bh = 24
    gap = 12
    for i, (lat, label, ratio) in enumerate(pts):
        yy = oy + 14 + i * (bh + gap)
        bw = (ratio / max_val) * (pw - 95)
        col = "#157A58" if lat < 40 else ("#0E6BA8" if lat <= 60 else "#D94E28")
        lines.append(f'<text x="{ox-10}" y="{yy+16}" text-anchor="end" class="s" font-weight="700">{label}</text>')
        lines.append(f'<rect x="{ox+8}" y="{yy}" width="{bw:.1f}" height="{bh}" rx="4" fill="{col}"/>')
        lines.append(f'<text x="{ox+16+bw:.1f}" y="{yy+16}" class="mono" fill="{col}">{ratio:.2f}배</text>')

    lines.append(f'<text x="{ox}" y="{oy+ph+24}" class="s">※ 위도 60°에서는 cos(60°)=1/2 이므로 면적 확대율이 정확히 sec²(60°) = 4배가 됩니다. (대안: 등면적 도법 이퀄어스)</text>')
    lines.append("</svg>")
    return "\n".join(lines)


def build_fig_radar_bonferroni(bf: dict) -> str:
    w, h = 880, 340
    ox, oy, pw, ph = 82, 58, 500, 214

    def px(n_val: float) -> float:
        return ox + (n_val / 280.0) * pw

    def py(prob: float) -> float:
        return oy + ph - prob * ph

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="가설 수 N 증가에 따른 다중 검정 위양성 확률 폭증 곡선">',
        "<defs><style>",
        '  .t { font-family: "IBM Plex Sans KR", sans-serif; font-size: 14px; font-weight: 700; fill: #14171C; }',
        '  .s { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11px; fill: #4E5560; }',
        '  .ax { font-family: "JetBrains Mono", sans-serif; font-size: 10.5px; fill: #4E5560; }',
        '  .b { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11px; font-weight: 700; }',
        "</style></defs>",
        f'<rect width="{w}" height="{h}" rx="12" fill="#F6F3EB"/>',
        '<text x="30" y="30" class="t">다중 가설 검정의 함정: 가설 N개에서 우연 유의(위양성)가 1건 이상 나올 확률</text>',
        '<text x="30" y="48" class="s">FWER = 1 - (1 - 0.05)^N — 개별 유의수준 5%를 그대로 쓰면 가설 270개에서는 우연 적발이 사실상 100%입니다</text>',
        f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="6" fill="#FCFBF8" stroke="#D8D2C5"/>',
    ]

    for yv in (0.0, 0.25, 0.5, 0.75, 1.0):
        yy = py(yv)
        lines.append(f'<line x1="{ox}" y1="{yy:.1f}" x2="{ox+pw}" y2="{yy:.1f}" stroke="#ECE8DF"/>')
        lines.append(f'<text x="{ox-8}" y="{yy+4:.1f}" text-anchor="end" class="ax">{int(yv*100)}%</text>')
    for nv in (1, 50, 100, 150, 200, 270):
        xx = px(nv)
        lines.append(f'<text x="{xx:.1f}" y="{oy+ph+16}" text-anchor="middle" class="ax">{nv}</text>')

    ns = [1] + [i * 5 for i in range(1, 55)] + [270]
    pts_raw = " ".join(f"{px(n):.1f},{py(1.0 - 0.95**n):.1f}" for n in ns)
    pts_bonf = " ".join(f"{px(n):.1f},{py(1.0 - (1.0 - 0.05/n)**n):.1f}" for n in ns)

    lines.append(f'<polyline fill="none" stroke="#D94E28" stroke-width="2.9" points="{pts_raw}"/>')
    lines.append(f'<polyline fill="none" stroke="#157A58" stroke-width="2.6" stroke-dasharray="5 3" points="{pts_bonf}"/>')

    lines.append(f'<circle cx="{px(270):.1f}" cy="{py(bf["fwer"]):.1f}" r="5.5" fill="#D94E28" stroke="#FFF" stroke-width="1.5"/>')
    lines.append(f'<text x="{px(270)-10:.1f}" y="{py(bf["fwer"])+20:.1f}" text-anchor="end" class="b" fill="#D94E28">N=270: 99.9999%</text>')
    lines.append(f'<text x="{px(160):.1f}" y="{py(0.05)-10:.1f}" text-anchor="middle" class="b" fill="#157A58">본페로니 보정 (≈ 5% 이하 유지)</text>')

    rx = ox + pw + 22
    lines.append(f'<rect x="{rx}" y="{oy}" width="254" height="{ph}" rx="8" fill="#FFF" stroke="#D8D2C5"/>')
    lines.append(f'<text x="{rx+16}" y="{oy+28}" class="t" font-size="12.5">앤트로픽 270개 가설 검산</text>')
    lines.append(f'<text x="{rx+16}" y="{oy+58}" class="s">• 염기서열(64,000자) 조합</text>')
    lines.append(f'<text x="{rx+24}" y="{oy+76}" class="ax" fill="#0E6BA8">4^64000 ≈ 10^38,532</text>')
    lines.append(f'<text x="{rx+16}" y="{oy+106}" class="s">• 보정 전 기대 위양성 수</text>')
    lines.append(f'<text x="{rx+24}" y="{oy+124}" class="ax" fill="#D94E28">270 × 0.05 = 13.5건</text>')
    lines.append(f'<text x="{rx+16}" y="{oy+154}" class="s">• 본페로니 보정 유의수준 α\'</text>')
    lines.append(f'<text x="{rx+24}" y="{oy+172}" class="ax" fill="#157A58">0.05 / 270 ≈ 1.85×10^-4</text>')
    lines.append(f'<text x="{rx+16}" y="{oy+200}" class="s">• 예비 근거 4건 비율: {bf["prelim_rate"]:.2f}%</text>')

    lines.append(f'<text x="{ox+pw/2:.1f}" y="{oy+ph+38}" text-anchor="middle" class="s">검정하는 가설의 개수 N</text>')
    lines.append("</svg>")
    return "\n".join(lines)


def main() -> None:
    b = verify_bayes()
    c = verify_csat()
    m = verify_mercator()
    bf = verify_bonferroni()

    print("=== [Vol.02] Mathematical Verification Report ===")
    print(f"Bayes (N=240, p=5%, sens=spec=95%): TP={b['tp']:.1f}, FP={b['fp']:.1f}, PPV={b['ppv']*100:.2f}%")
    print(f"Yangcheon worst-case (170 flagged, 10 self): FPR={b['yc_fpr']*100:.2f}%, PPV={b['yc_ppv']*100:.2f}%")
    print(f"Sequential odds (LR1={b['lr1']:.0f}, LR2={b['lr2']:.0f}): P2={b['post2_prob']*100:.2f}%")
    print(f"CSAT: z_0.04={c['z04']:.4f}, phi={c['phi04']:.5f}, binKM={c['bin_km_pct']:.3f}%, binInq={c['bin_inq_pct']:.3f}%, perfectChg={c['pct_change_perfect']:.2f}%")
    print("Mercator sec^2:", [(lbl, round(val, 2)) for _, lbl, val in m])
    print(f"Bonferroni: 4^64000 ~ 10^{bf['log10_seq']:.0f}, FWER={bf['fwer']*100:.4f}%, E[FP]={bf['exp_fp']:.1f}, alpha'={bf['bonf_alpha']:.6f}")

    outputs = {
        "fig-bayes-grid.svg": build_fig_bayes_grid(b),
        "fig-ppv-curves.svg": build_fig_ppv_curves(b),
        "fig-radar-csat-step.svg": build_fig_radar_csat_step(c),
        "fig-radar-mercator.svg": build_fig_radar_mercator(m),
        "fig-radar-bonferroni.svg": build_fig_radar_bonferroni(bf),
    }
    for fname, content in outputs.items():
        fp = ASSETS_DIR / fname
        fp.write_text(content, encoding="utf-8")
        print(f"Generated {fp.name} ({len(content)} chars)")


if __name__ == "__main__":
    main()
