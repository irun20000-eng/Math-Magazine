"""Verify Vol.01 mathematical models and generate high-precision SVG figures."""

from __future__ import annotations

import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS_DIR = ROOT / "data" / "issues" / "vol-01" / "assets"
ASSETS_DIR.mkdir(parents=True, exist_ok=True)


def verify_lattice_math() -> dict:
    """Compute and verify 2D lattice basis reduction & Babai rounding metrics."""
    # B = [[3, -1], [1, 3]], columns b1=(3,1), b2=(-1,3)
    b1 = (3, 1)
    b2 = (-1, 3)
    det_b = b1[0] * b2[1] - b1[1] * b2[0]
    norm_b1 = math.hypot(*b1)
    norm_b2 = math.hypot(*b2)
    hadamard_b = math.sqrt(abs(det_b) / (norm_b1 * norm_b2))

    # Unimodular U = [[5, 4], [6, 5]]
    u = ((5, 4), (6, 5))
    det_u = u[0][0] * u[1][1] - u[0][1] * u[1][0]
    assert det_u == 1, f"Expected det(U)=1, got {det_u}"

    # B' = B * U
    bp1 = (b1[0] * u[0][0] + b2[0] * u[1][0], b1[1] * u[0][0] + b2[1] * u[1][0])
    bp2 = (b1[0] * u[0][1] + b2[0] * u[1][1], b1[1] * u[0][1] + b2[1] * u[1][1])
    det_bp = bp1[0] * bp2[1] - bp1[1] * bp2[0]
    assert det_bp == det_b, "Determinant invariance failed"

    norm_bp1 = math.hypot(*bp1)
    norm_bp2 = math.hypot(*bp2)
    hadamard_bp = math.sqrt(abs(det_bp) / (norm_bp1 * norm_bp2))

    # Target t = (11, 8)
    t = (11, 8)

    # Good basis inverse: (1/det_b) * [[b2[1], -b2[0]], [-b1[1], b1[0]]] * t
    c_good = (
        (b2[1] * t[0] - b2[0] * t[1]) / det_b,
        (-b1[1] * t[0] + b1[0] * t[1]) / det_b,
    )
    z_good = (round(c_good[0]), round(c_good[1]))
    v_good = (z_good[0] * b1[0] + z_good[1] * b2[0], z_good[0] * b1[1] + z_good[1] * b2[1])
    err_good = math.hypot(t[0] - v_good[0], t[1] - v_good[1])

    # Bad basis inverse: (1/det_bp) * [[bp2[1], -bp2[0]], [-bp1[1], bp1[0]]] * t
    c_bad = (
        (bp2[1] * t[0] - bp2[0] * t[1]) / det_bp,
        (-bp1[1] * t[0] + bp1[0] * t[1]) / det_bp,
    )
    z_bad = (round(c_bad[0]), round(c_bad[1]))
    v_bad = (z_bad[0] * bp1[0] + z_bad[1] * bp2[0], z_bad[0] * bp1[1] + z_bad[1] * bp2[1])
    err_bad = math.hypot(t[0] - v_bad[0], t[1] - v_bad[1])

    assert v_good == (11, 7) and math.isclose(err_good, 1.0)
    assert v_bad == (9, 3) and math.isclose(err_bad, math.sqrt(29))

    return {
        "b1": b1,
        "b2": b2,
        "det_b": det_b,
        "hadamard_b": hadamard_b,
        "bp1": bp1,
        "bp2": bp2,
        "det_bp": det_bp,
        "norm_bp1": norm_bp1,
        "norm_bp2": norm_bp2,
        "hadamard_bp": hadamard_bp,
        "t": t,
        "c_good": c_good,
        "z_good": z_good,
        "v_good": v_good,
        "err_good": err_good,
        "c_bad": c_bad,
        "z_bad": z_bad,
        "v_bad": v_bad,
        "err_bad": err_bad,
    }


def verify_crossover_math() -> dict:
    """Compute crossover dimension n* and NIST ML-KEM security gaps."""
    def bkz_classical(n: float) -> float:
        return 0.292 * n + 16.4

    def bkz_quantum(n: float) -> float:
        return 0.265 * n + 16.4

    def asymp_model(n: float) -> float:
        return 340.0 + 0.14 * n

    n_star_classical = (340.0 - 16.4) / (0.292 - 0.14)
    n_star_quantum = (340.0 - 16.4) / (0.265 - 0.14)
    y_star_classical = bkz_classical(n_star_classical)
    y_star_quantum = bkz_quantum(n_star_quantum)

    nist = {}
    for n in (512, 768, 1024):
        c_bits = bkz_classical(n)
        q_bits = bkz_quantum(n)
        a_bits = asymp_model(n)
        nist[n] = {
            "bkz_classical": c_bits,
            "bkz_quantum": q_bits,
            "asymp": a_bits,
            "gap_vs_classical": a_bits - c_bits,
        }

    return {
        "n_star_classical": n_star_classical,
        "y_star_classical": y_star_classical,
        "n_star_quantum": n_star_quantum,
        "y_star_quantum": y_star_quantum,
        "nist": nist,
        "bkz_classical": bkz_classical,
        "bkz_quantum": bkz_quantum,
        "asymp_model": asymp_model,
    }


def verify_venn_math() -> dict:
    """Verify [B-1] youth AI multiple-response set bounds."""
    total_youth = 1017
    ai_rate = 0.70
    a_rate = 0.63
    b_rate = 0.77
    min_inter = round((a_rate + b_rate - 1.0) * 100, 1)
    max_inter = round(min(a_rate, b_rate) * 100, 1)
    assert math.isclose(min_inter, 40.0)
    assert math.isclose(max_inter, 63.0)
    return {
        "total_youth": total_youth,
        "ai_users_approx": round(total_youth * ai_rate),
        "min_inter": min_inter,
        "max_inter": max_inter,
        "min_total": round(ai_rate * min_inter, 1),
        "max_total": round(ai_rate * max_inter, 1),
    }


def build_fig_lattice_basis(m: dict) -> str:
    """Generate left-right comparison SVG for Good vs Bad lattice basis & Babai rounding."""
    w, h = 920, 440
    # Coordinate mapping for each panel (420x320 plot area)
    # Visible math box: x in [0, 15], y in [0, 13]
    x_min, x_max = 0.0, 15.0
    y_min, y_max = 0.0, 12.5

    def make_panel(ox: float, oy: float, pw: float, ph: float, mode: str) -> list[str]:
        def px(x: float) -> float:
            return ox + (x - x_min) / (x_max - x_min) * pw

        def py(y: float) -> float:
            return oy + ph - (y - y_min) / (y_max - y_min) * ph

        lines: list[str] = []
        # Panel background
        lines.append(
            f'<rect x="{ox:.1f}" y="{oy:.1f}" width="{pw:.1f}" height="{ph:.1f}" '
            f'rx="8" fill="#FCFBF8" stroke="#D8D2C5" stroke-width="1.2"/>'
        )
        # Integer grid subtle lines
        for gx in range(1, 15):
            lines.append(
                f'<line x1="{px(gx):.1f}" y1="{oy:.1f}" x2="{px(gx):.1f}" y2="{oy+ph:.1f}" '
                f'stroke="#EFECE4" stroke-width="0.8"/>'
            )
        for gy in range(1, 13):
            lines.append(
                f'<line x1="{ox:.1f}" y1="{py(gy):.1f}" x2="{ox+pw:.1f}" y2="{py(gy):.1f}" '
                f'stroke="#EFECE4" stroke-width="0.8"/>'
            )

        # Fundamental domain shifted near center/origin so it is clearly visible
        if mode == "good":
            # Draw fundamental domain at origin (0,0) -> b1(3,1) -> b1+b2(2,4) -> b2(-1,3) clipped inside view
            # Also draw shifted fundamental cell containing target t=(11,8): at (11,7) or (8,6)
            # Cell anchored at (8, 6): (8,6), (11,7), (10,10), (7,9) -> contains t=(11,8)? Wait:
            # B*(3.5, 1.5)? Let's anchor at v_good=(11,7) shifted by (-0.5,-0.5) for Voronoi cell!
            # Better: draw fundamental parallelogram at origin (clipped) AND at (7,3) -> (10,4), (9,7), (6,6)
            # And show Babai cell around v*=(11,7): v* +/- 0.5*b1 +/- 0.5*b2
            b1, b2 = m["b1"], m["b2"]
            # Babai rounding cell around (11,7):
            c_pts = [
                (11 - 0.5 * b1[0] - 0.5 * b2[0], 7 - 0.5 * b1[1] - 0.5 * b2[1]),
                (11 + 0.5 * b1[0] - 0.5 * b2[0], 7 + 0.5 * b1[1] - 0.5 * b2[1]),
                (11 + 0.5 * b1[0] + 0.5 * b2[0], 7 + 0.5 * b1[1] + 0.5 * b2[1]),
                (11 - 0.5 * b1[0] + 0.5 * b2[0], 7 - 0.5 * b1[1] + 0.5 * b2[1]),
            ]
            poly_str = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in c_pts)
            lines.append(
                f'<polygon points="{poly_str}" fill="rgba(14,107,168,0.12)" '
                f'stroke="#0E6BA8" stroke-width="1.4" stroke-dasharray="4 3"/>'
            )
            # Fundamental parallelogram from (2,1): (2,1) -> (5,2) -> (4,5) -> (1,4)
            f_pts = [(2, 1), (5, 2), (4, 5), (1, 4)]
            f_str = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in f_pts)
            lines.append(
                f'<polygon points="{f_str}" fill="rgba(21,122,88,0.12)" '
                f'stroke="#157A58" stroke-width="1.3"/>'
            )
            # Basis vectors anchored at (2,1)
            lines.append(
                f'<line x1="{px(2):.1f}" y1="{py(1):.1f}" x2="{px(5):.1f}" y2="{py(2):.1f}" '
                f'stroke="#157A58" stroke-width="2.4" marker-end="url(#arr-green)"/>'
            )
            lines.append(
                f'<line x1="{px(2):.1f}" y1="{py(1):.1f}" x2="{px(1):.1f}" y2="{py(4):.1f}" '
                f'stroke="#0E6BA8" stroke-width="2.4" marker-end="url(#arr-blue)"/>'
            )
            lines.append(f'<text x="{px(5.1):.1f}" y="{py(1.6):.1f}" class="lbl-sm" fill="#157A58">b₁=(3,1)</text>')
            lines.append(f'<text x="{px(1.2):.1f}" y="{py(4.6):.1f}" class="lbl-sm" fill="#0E6BA8">b₂=(-1,3)</text>')
        else:
            # Bad basis vectors are very long: b1'=(9,23), b2'=(7,19), difference b1'-b2'=(2,4)
            # Show sheared fundamental slice intersecting the visible frame + skewed Babai strips!
            # Draw the skewed Babai rounding strip around v_bad=(9,3) with direction b1'=(9,23) and b2'=(7,19)
            # Strip edges pass near (9,3): half-width along skewed basis produces a razor-thin diagonal strip
            # Specifically, c_bad = (15.3, -18.1), so Babai cell around (15, -18) has corners:
            # v_bad + (+/-0.5)*bp1 + (+/-0.5)*bp2 -> slope 23/9 and 19/7
            bp1, bp2 = m["bp1"], m["bp2"]
            # Compute polygon corners around (9,3) and clip visually via SVG clipPath
            c_pts = [
                (9 - 0.5 * bp1[0] - 0.5 * bp2[0], 3 - 0.5 * bp1[1] - 0.5 * bp2[1]),
                (9 + 0.5 * bp1[0] - 0.5 * bp2[0], 3 + 0.5 * bp1[1] - 0.5 * bp2[1]),
                (9 + 0.5 * bp1[0] + 0.5 * bp2[0], 3 + 0.5 * bp1[1] + 0.5 * bp2[1]),
                (9 - 0.5 * bp1[0] + 0.5 * bp2[0], 3 - 0.5 * bp1[1] + 0.5 * bp2[1]),
            ]
            poly_str = " ".join(f"{px(x):.1f},{py(y):.1f}" for x, y in c_pts)
            lines.append(f'<g clip-path="url(#clip-bad)">')
            lines.append(
                f'<polygon points="{poly_str}" fill="rgba(217,78,40,0.13)" '
                f'stroke="#D94E28" stroke-width="1.3" stroke-dasharray="4 3"/>'
            )
            # Draw long sheared basis rays from (1, 0) clipped inside box
            lines.append(
                f'<line x1="{px(1):.1f}" y1="{py(0):.1f}" x2="{px(1 + 9*0.52):.1f}" y2="{py(0 + 23*0.52):.1f}" '
                f'stroke="#D94E28" stroke-width="2.2" marker-end="url(#arr-orange)"/>'
            )
            lines.append(
                f'<line x1="{px(1):.1f}" y1="{py(0):.1f}" x2="{px(1 + 7*0.60):.1f}" y2="{py(0 + 19*0.60):.1f}" '
                f'stroke="#C87A08" stroke-width="2.2" marker-end="url(#arr-amber)"/>'
            )
            lines.append("</g>")
            lines.append(f'<text x="{px(5.7):.1f}" y="{py(11.3):.1f}" class="lbl-sm" fill="#D94E28">b₁\'=(9,23) ↗</text>')
            lines.append(f'<text x="{px(1.2):.1f}" y="{py(8.8):.1f}" class="lbl-sm" fill="#B56A00">b₂\'=(7,19) ↗</text>')

        # Plot all lattice points L(B) = { i*(3,1) + j*(-1,3) } inside view
        for i in range(-5, 10):
            for j in range(-5, 10):
                lx = 3 * i - j
                ly = i + 3 * j
                if 0.3 <= lx <= 14.7 and 0.3 <= ly <= 12.2:
                    is_vstar = (lx, ly) == m["v_good"]
                    is_vbad = (lx, ly) == m["v_bad"]
                    if not is_vstar and not is_vbad:
                        lines.append(
                            f'<circle cx="{px(lx):.1f}" cy="{py(ly):.1f}" r="3.2" fill="#2B303A"/>'
                        )

        # Target t=(11,8) and chosen lattice point + error segment
        tx, ty = m["t"]
        if mode == "good":
            vx, vy = m["v_good"]
            lines.append(
                f'<line x1="{px(tx):.1f}" y1="{py(ty):.1f}" x2="{px(vx):.1f}" y2="{py(vy):.1f}" '
                f'stroke="#157A58" stroke-width="2.2"/>'
            )
            lines.append(f'<circle cx="{px(vx):.1f}" cy="{py(vy):.1f}" r="6" fill="#157A58" stroke="#FFF" stroke-width="1.6"/>')
            lines.append(f'<text x="{px(vx)+9:.1f}" y="{py(vy)+12:.1f}" class="lbl-bold" fill="#157A58">v*=(11,7) 성공 (거리 1.00)</text>')
        else:
            vx, vy = m["v_bad"]
            sx, sy = m["v_good"]
            lines.append(f'<circle cx="{px(sx):.1f}" cy="{py(sy):.1f}" r="4.5" fill="none" stroke="#157A58" stroke-width="1.6" stroke-dasharray="2 2"/>')
            lines.append(
                f'<line x1="{px(tx):.1f}" y1="{py(ty):.1f}" x2="{px(vx):.1f}" y2="{py(vy):.1f}" '
                f'stroke="#D94E28" stroke-width="2.2" stroke-dasharray="5 3"/>'
            )
            lines.append(f'<circle cx="{px(vx):.1f}" cy="{py(vy):.1f}" r="6" fill="#D94E28" stroke="#FFF" stroke-width="1.6"/>')
            lines.append(f'<text x="{px(vx)-62:.1f}" y="{py(vy)+17:.1f}" class="lbl-bold" fill="#D94E28">v_bad=(9,3) 오차 5.39</text>')

        # Target point star/diamond
        lines.append(
            f'<polygon points="{px(tx):.1f},{py(ty)-6:.1f} {px(tx)+6:.1f},{py(ty):.1f} '
            f'{px(tx):.1f},{py(ty)+6:.1f} {px(tx)-6:.1f},{py(ty):.1f}" '
            f'fill="#C92A2A" stroke="#FFF" stroke-width="1.4"/>'
        )
        lines.append(f'<text x="{px(tx)+8:.1f}" y="{py(ty)-5:.1f}" class="lbl-bold" fill="#C92A2A">목표점 t=(11,8)</text>')
        return lines

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="2차원 격자 기저 비교 및 바바이 반올림 도해">',
        "<defs>",
        '  <style>',
        '    .title { font-family: "IBM Plex Sans KR", sans-serif; font-size: 14px; font-weight: 700; fill: #15181C; }',
        '    .sub { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11.5px; fill: #575E68; }',
        '    .lbl-sm { font-family: "JetBrains Mono", "IBM Plex Sans KR", sans-serif; font-size: 11px; font-weight: 600; }',
        '    .lbl-bold { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11.5px; font-weight: 700; }',
        '  </style>',
        '  <clipPath id="clip-bad"><rect x="480" y="64" width="410" height="320" rx="8"/></clipPath>',
        '  <marker id="arr-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#157A58"/></marker>',
        '  <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#0E6BA8"/></marker>',
        '  <marker id="arr-orange" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#D94E28"/></marker>',
        '  <marker id="arr-amber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M 0 1 L 10 5 L 0 9 z" fill="#C87A08"/></marker>',
        "</defs>",
        f'<rect width="{w}" height="{h}" rx="12" fill="#F6F3EB"/>',
        '<text x="30" y="34" class="title">[개인키 · 좋은 기저 B] 직교에 가까움 (하다마드 비율 H = 1.000)</text>',
        '<text x="30" y="52" class="sub">B⁻¹t = (4.1, 1.3) → 반올림 (4, 1) ⇒ 최근접 격자점 v*=(11,7) 정확히 복원</text>',
        '<text x="480" y="34" class="title">[공개키 · 나쁜 기저 B\' = BU] 극단적 예각 (하다마드 비율 H = 0.141)</text>',
        '<text x="480" y="52" class="sub">(B\')⁻¹t = (15.3, -18.1) → 반올림 (15, -18) ⇒ v_bad=(9,3)으로 이탈</text>',
    ]
    parts.extend(make_panel(30, 64, 410, 320, "good"))
    parts.extend(make_panel(480, 64, 410, 320, "bad"))
    parts.append(
        '<text x="30" y="416" class="sub">※ 두 패널의 검은 점(격자 ℒ)은 수학적으로 100% 동일하지만, 반올림 판정 셀의 기하학적 모양(직사각형 vs 가늘고 긴 띠)이 해독 성공과 실패를 가릅니다.</text>'
    )
    parts.append("</svg>")
    return "\n".join(parts)


def build_fig_crossover(c: dict) -> str:
    """Generate log-scale asymptotic crossover vs realistic NIST key-size SVG."""
    w, h = 900, 440
    ox, oy, pw, ph = 82, 58, 770, 300
    n_min, n_max = 256.0, 3200.0
    y_min, y_max = 50.0, 960.0

    def px(n: float) -> float:
        return ox + (n - n_min) / (n_max - n_min) * pw

    def py(bits: float) -> float:
        return oy + ph - (bits - y_min) / (y_max - y_min) * ph

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="점근 복잡도 역전과 현실 암호 키 안전 구간의 역설 그래프">',
        "<defs>",
        "  <style>",
        '    .t { font-family: "IBM Plex Sans KR", sans-serif; font-size: 14.5px; font-weight: 700; fill: #14171B; }',
        '    .s { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11.5px; fill: #555C66; }',
        '    .ax { font-family: "JetBrains Mono", "IBM Plex Sans KR", sans-serif; font-size: 10.5px; fill: #4E5560; }',
        '    .badge { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11px; font-weight: 700; }',
        "  </style>",
        "</defs>",
        f'<rect width="{w}" height="{h}" rx="12" fill="#F6F3EB"/>',
        '<text x="32" y="30" class="t">현실 키 구간 vs 거대 차원 역전: 왜 \'점근적으로 더 빠른 공격\'이 당장 위협이 아닌가</text>',
        '<text x="32" y="48" class="s">교육용 비교 모델: 기존 BKZ(0.292n + 16.4) vs 높은 오버헤드를 가진 점근 개선 알고리즘(340 + 0.14n)</text>',
        f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="6" fill="#FCFBF8" stroke="#D8D2C5" stroke-width="1.2"/>',
    ]

    # NIST standard ML-KEM zone (512..1024)
    x512, x1024 = px(512), px(1024)
    lines.append(
        f'<rect x="{x512:.1f}" y="{oy}" width="{x1024-x512:.1f}" height="{ph}" fill="rgba(21,122,88,0.10)"/>'
    )
    lines.append(
        f'<text x="{(x512+x1024)/2:.1f}" y="{oy+20}" text-anchor="middle" class="badge" fill="#157A58">NIST 표준 실용 암호 키 구간</text>'
    )
    lines.append(
        f'<text x="{(x512+x1024)/2:.1f}" y="{oy+35}" text-anchor="middle" class="ax" fill="#157A58">(ML-KEM 512 / 768 / 1024)</text>'
    )

    # Unrealistic zone (> n*)
    x_star = px(c["n_star_classical"])
    lines.append(
        f'<rect x="{x_star:.1f}" y="{oy}" width="{ox+pw-x_star:.1f}" height="{ph}" fill="rgba(217,78,40,0.07)"/>'
    )
    lines.append(
        f'<text x="{(x_star+ox+pw)/2:.1f}" y="{oy+20}" text-anchor="middle" class="badge" fill="#D94E28">비현실적 거대 키 역전 구간 (n &gt; n*)</text>'
    )

    # Grid lines
    for ytick in (100, 200, 300, 400, 500, 600, 700, 800, 900):
        yy = py(ytick)
        lines.append(f'<line x1="{ox}" y1="{yy:.1f}" x2="{ox+pw}" y2="{yy:.1f}" stroke="#ECE8DF" stroke-width="0.9"/>')
        lines.append(f'<text x="{ox-8}" y="{yy+4:.1f}" text-anchor="end" class="ax">{ytick}</text>')
    for xtick in (512, 768, 1024, 1500, 2129, 2589, 3000):
        xx = px(xtick)
        lines.append(f'<line x1="{xx:.1f}" y1="{oy}" x2="{xx:.1f}" y2="{oy+ph}" stroke="#ECE8DF" stroke-width="0.9"/>')
        lines.append(f'<text x="{xx:.1f}" y="{oy+ph+16}" text-anchor="middle" class="ax">{xtick}</text>')

    # Plot curves
    samples = [256 + i * 20 for i in range(int((3200 - 256) / 20) + 1)]
    pts_bkz_c = " ".join(f"{px(n):.1f},{py(c['bkz_classical'](n)):.1f}" for n in samples)
    pts_bkz_q = " ".join(f"{px(n):.1f},{py(c['bkz_quantum'](n)):.1f}" for n in samples)
    pts_asymp = " ".join(f"{px(n):.1f},{py(c['asymp_model'](n)):.1f}" for n in samples)

    lines.append(f'<polyline fill="none" stroke="#0E6BA8" stroke-width="2.8" points="{pts_bkz_c}"/>')
    lines.append(f'<polyline fill="none" stroke="#0E6BA8" stroke-width="1.8" stroke-dasharray="5 4" points="{pts_bkz_q}"/>')
    lines.append(f'<polyline fill="none" stroke="#D94E28" stroke-width="2.8" points="{pts_asymp}"/>')

    # Gap arrow at n=768
    y768_c = py(c["nist"][768]["bkz_classical"])
    y768_a = py(c["nist"][768]["asymp"])
    x768 = px(768)
    lines.append(f'<line x1="{x768:.1f}" y1="{y768_a+5:.1f}" x2="{x768:.1f}" y2="{y768_c-5:.1f}" stroke="#157A58" stroke-width="2" stroke-dasharray="3 2"/>')
    lines.append(f'<circle cx="{x768:.1f}" cy="{y768_c:.1f}" r="4.5" fill="#0E6BA8"/>')
    lines.append(f'<circle cx="{x768:.1f}" cy="{y768_a:.1f}" r="4.5" fill="#D94E28"/>')
    lines.append(f'<rect x="{x768+8:.1f}" y="{(y768_a+y768_c)/2 - 14:.1f}" width="166" height="28" rx="4" fill="#FFF" stroke="#157A58" stroke-width="1"/>')
    lines.append(f'<text x="{x768+15:.1f}" y="{(y768_a+y768_c)/2 + 4:.1f}" class="badge" fill="#157A58">n=768: 2^206.9배 더 느림!</text>')

    # Crossover marker
    y_star = py(c["y_star_classical"])
    lines.append(f'<circle cx="{x_star:.1f}" cy="{y_star:.1f}" r="6" fill="#D94E28" stroke="#FFF" stroke-width="2"/>')
    lines.append(f'<text x="{x_star-8:.1f}" y="{y_star-14:.1f}" text-anchor="end" class="badge" fill="#D94E28">교차점 n* ≈ 2,129 (약 638비트)</text>')

    # Legend & Axis titles
    lines.append(f'<text x="{ox+pw/2:.1f}" y="{oy+ph+38}" text-anchor="middle" class="s">격자 차원 n (암호 키 크기 지표)</text>')
    lines.append(f'<text x="22" y="{oy+ph/2:.1f}" text-anchor="middle" transform="rotate(-90 22 {oy+ph/2:.1f})" class="s">연산량 로그 log₂ T(n) (보안 비트)</text>')

    # Legend box
    lx, ly = ox + 18, oy + 48
    lines.append(f'<rect x="{lx}" y="{ly}" width="268" height="72" rx="6" fill="rgba(255,255,255,0.92)" stroke="#D8D2C5"/>')
    lines.append(f'<line x1="{lx+12}" y1="{ly+18}" x2="{lx+36}" y2="{ly+18}" stroke="#0E6BA8" stroke-width="2.8"/>')
    lines.append(f'<text x="{lx+44}" y="{ly+22}" class="s">기존 고전 공격 (Core-SVP 0.292n + 16.4)</text>')
    lines.append(f'<line x1="{lx+12}" y1="{ly+38}" x2="{lx+36}" y2="{ly+38}" stroke="#0E6BA8" stroke-width="1.8" stroke-dasharray="5 4"/>')
    lines.append(f'<text x="{lx+44}" y="{ly+42}" class="s">기존 양자 가속 (0.265n + 16.4)</text>')
    lines.append(f'<line x1="{lx+12}" y1="{ly+58}" x2="{lx+36}" y2="{ly+58}" stroke="#D94E28" stroke-width="2.8"/>')
    lines.append(f'<text x="{lx+44}" y="{ly+62}" class="s">점근 개선 모델 (오버헤드 340 + 0.14n)</text>')

    lines.append("</svg>")
    return "\n".join(parts if False else lines)


def build_fig_radar_matrix() -> str:
    """Generate [A-2] matrix multiplication exponent omega 57-year timeline SVG."""
    w, h = 880, 360
    ox, oy, pw, ph = 82, 56, 754, 232
    milestones = [
        (1968, 3.000, "고전 정의\n3.000", "#4E5560"),
        (1969, 2.8074, "Strassen\n2.807", "#0E6BA8"),
        (1981, 2.522, "Schönhage\n2.522", "#0E6BA8"),
        (1990, 2.3755, "CW\n2.3755", "#0E6BA8"),
        (2014, 2.37286, "Le Gall\n2.3729", "#0E6BA8"),
        (2024, 2.37155, "Alman-W.\n2.37155", "#157A58"),
    ]
    y_min, y_max = 1.90, 3.10
    x_min, x_max = 1965, 2028

    def px(yr: float) -> float:
        return ox + (yr - x_min) / (x_max - x_min) * pw

    def py(om: float) -> float:
        return oy + ph - (om - y_min) / (y_max - y_min) * ph

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="행렬 곱셈 연산 복잡도 지수 오메가 57년 타임라인">',
        "<defs><style>",
        '  .t { font-family: "IBM Plex Sans KR", sans-serif; font-size: 14px; font-weight: 700; fill: #15181C; }',
        '  .s { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11px; fill: #555C66; }',
        '  .ax { font-family: "JetBrains Mono", sans-serif; font-size: 10.5px; fill: #4E5560; }',
        "</style></defs>",
        f'<rect width="{w}" height="{h}" rx="12" fill="#F6F3EB"/>',
        '<text x="30" y="30" class="t">57년 행렬 곱셈 복잡도 지수 ω 추이: O(n^ω)의 하한선 2.0을 향한 경주</text>',
        f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="6" fill="#FCFBF8" stroke="#D8D2C5"/>',
    ]

    for yv in (2.0, 2.2, 2.4, 2.6, 2.8, 3.0):
        yy = py(yv)
        is_bound = math.isclose(yv, 2.0)
        col = "#C92A2A" if is_bound else "#ECE8DF"
        dash = ' stroke-dasharray="5 4"' if is_bound else ""
        sw = "1.8" if is_bound else "0.9"
        lines.append(f'<line x1="{ox}" y1="{yy:.1f}" x2="{ox+pw}" y2="{yy:.1f}" stroke="{col}" stroke-width="{sw}"{dash}/>')
        lines.append(f'<text x="{ox-8}" y="{yy+4:.1f}" text-anchor="end" class="ax">{yv:.1f}</text>')

    lines.append(f'<text x="{ox+12}" y="{py(2.0)-6:.1f}" class="s" fill="#C92A2A" font-weight="700">이론적 절대 하한 ω ≥ 2.0 (n²개 원소 기록 시간)</text>')

    pts = " ".join(f"{px(yr):.1f},{py(om):.1f}" for yr, om, _, _ in milestones)
    lines.append(f'<polyline fill="none" stroke="#0E6BA8" stroke-width="2.6" points="{pts}"/>')

    for yr, om, label, col in milestones:
        xx, yy = px(yr), py(om)
        lines.append(f'<circle cx="{xx:.1f}" cy="{yy:.1f}" r="5.5" fill="{col}" stroke="#FFF" stroke-width="1.6"/>')
        l1, l2 = label.split("\n")
        dy = -18 if yr not in (1969, 2014) else 18
        lines.append(f'<text x="{xx:.1f}" y="{yy+dy:.1f}" text-anchor="middle" class="s" font-weight="700">{l1} ({l2})</text>')
        lines.append(f'<text x="{xx:.1f}" y="{oy+ph+16}" text-anchor="middle" class="ax">{yr}</text>')

    # 2026 OpenAI claim callout
    cx, cy = px(2026), py(2.37155)
    lines.append(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="7" fill="#D94E28" stroke="#FFF" stroke-width="1.8"/>')
    lines.append(f'<rect x="{cx-215:.1f}" y="{cy-76:.1f}" width="210" height="54" rx="6" fill="#FFF3EE" stroke="#D94E28" stroke-width="1.2"/>')
    lines.append(f'<text x="{cx-205:.1f}" y="{cy-56:.1f}" class="s" fill="#B63A17" font-weight="700">2026.11 OpenAI 개선 불가 증명 주장</text>')
    lines.append(f'<text x="{cx-205:.1f}" y="{cy-38:.1f}" class="s" fill="#6E2E1C">※ 동료 심사 전 주장 단계 (검증 필요)</text>')

    lines.append(f'<text x="{ox+pw/2:.1f}" y="{h-18}" text-anchor="middle" class="s">연도 (1968–2026)</text>')
    lines.append("</svg>")
    return "\n".join(lines)


def build_fig_radar_pinknoise() -> str:
    """Generate [A-3] log-log power spectrum 1/f^alpha SVG."""
    w, h = 880, 360
    ox, oy, pw, ph = 82, 56, 470, 232

    def px(lx: float) -> float:
        return ox + (lx - 0.0) / 3.0 * pw

    def py(ly: float) -> float:
        return oy + ph - (ly - (-6.0)) / 6.5 * ph

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="1/f 분홍 소음 로그-로그 파워 스펙트럼">',
        "<defs><style>",
        '  .t { font-family: "IBM Plex Sans KR", sans-serif; font-size: 14px; font-weight: 700; fill: #15181C; }',
        '  .s { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11px; fill: #4E5560; }',
        '  .ax { font-family: "JetBrains Mono", sans-serif; font-size: 10.5px; fill: #4E5560; }',
        "</style></defs>",
        f'<rect width="{w}" height="{h}" rx="12" fill="#F6F3EB"/>',
        '<text x="30" y="30" class="t">거듭제곱 법칙과 끌리는 대화의 1/f 분홍 소음 스펙트럼 (양변 로그 직선화)</text>',
        f'<rect x="{ox}" y="{oy}" width="{pw}" height="{ph}" rx="6" fill="#FCFBF8" stroke="#D8D2C5"/>',
    ]

    for lx in (0, 1, 2, 3):
        xx = px(lx)
        lines.append(f'<line x1="{xx:.1f}" y1="{oy}" x2="{xx:.1f}" y2="{oy+ph}" stroke="#ECE8DF"/>')
        lines.append(f'<text x="{xx:.1f}" y="{oy+ph+16}" text-anchor="middle" class="ax">10^{lx} Hz</text>')
    for ly in (-6, -4, -2, 0):
        yy = py(ly)
        lines.append(f'<line x1="{ox}" y1="{yy:.1f}" x2="{ox+pw}" y2="{yy:.1f}" stroke="#ECE8DF"/>')
        lines.append(f'<text x="{ox-8}" y="{yy+4:.1f}" text-anchor="end" class="ax">10^{ly}</text>')

    # White: slope 0 at ly = -1.5
    lines.append(f'<line x1="{px(0):.1f}" y1="{py(-1.5):.1f}" x2="{px(3):.1f}" y2="{py(-1.5):.1f}" stroke="#7B8494" stroke-width="2.2" stroke-dasharray="5 4"/>')
    # Pink: slope -1 starting at (0, 0) -> (3, -3)
    lines.append(f'<line x1="{px(0):.1f}" y1="{py(0):.1f}" x2="{px(3):.1f}" y2="{py(-3):.1f}" stroke="#D94E28" stroke-width="3.2"/>')
    # Brown: slope -2 starting at (0, 0) -> (3, -6)
    lines.append(f'<line x1="{px(0):.1f}" y1="{py(0):.1f}" x2="{px(3):.1f}" y2="{py(-6):.1f}" stroke="#0E6BA8" stroke-width="2.2" stroke-dasharray="3 3"/>')

    # Right summary card
    rx = ox + pw + 24
    lines.append(f'<rect x="{rx}" y="{oy}" width="274" height="{ph}" rx="8" fill="#FFF" stroke="#D8D2C5"/>')
    lines.append(f'<text x="{rx+16}" y="{oy+28}" class="t" font-size="13">기울기 -α 가 결정하는 대화의 리듬</text>')
    lines.append(f'<text x="{rx+16}" y="{oy+56}" class="s" fill="#5D6470" font-weight="700">● α = 0 (백색 소음, 1/f⁰)</text>')
    lines.append(f'<text x="{rx+24}" y="{oy+74}" class="s">맥락 없이 튀는 무질서한 대화</text>')
    lines.append(f'<text x="{rx+16}" y="{oy+106}" class="s" fill="#D94E28" font-weight="700">● α ≈ 1 (분홍 소음, 1/f¹)</text>')
    lines.append(f'<text x="{rx+24}" y="{oy+124}" class="s">익숙함 + 적절한 새로움의 균형점</text>')
    lines.append(f'<text x="{rx+16}" y="{oy+156}" class="s" fill="#0E6BA8" font-weight="700">● α = 2 (갈색 소음, 1/f²)</text>')
    lines.append(f'<text x="{rx+24}" y="{oy+174}" class="s">지나친 관성과 반복 (지루함)</text>')
    lines.append(f'<text x="{rx+16}" y="{oy+208}" class="s" fill="#157A58" font-weight="700">다트머스대 31쌍 실험: 긍정 19쌍 유의 상승</text>')

    lines.append(f'<text x="{ox+pw/2:.1f}" y="{h-18}" text-anchor="middle" class="s">로그 주파수 log₁₀(f)</text>')
    lines.append(f'<text x="24" y="{oy+ph/2:.1f}" text-anchor="middle" transform="rotate(-90 24 {oy+ph/2:.1f})" class="s">로그 세기 log₁₀ P(f)</text>')
    lines.append("</svg>")
    return "\n".join(lines)


def build_fig_radar_venn(v: dict) -> str:
    """Generate [B-1] youth AI multiple-response intersection bounds SVG."""
    w, h = 880, 320
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" aria-label="청소년 AI 활용 복수응답 교집합 범위 도표">',
        "<defs><style>",
        '  .t { font-family: "IBM Plex Sans KR", sans-serif; font-size: 14px; font-weight: 700; fill: #15181C; }',
        '  .s { font-family: "IBM Plex Sans KR", sans-serif; font-size: 11.5px; fill: #4E5560; }',
        '  .num { font-family: "JetBrains Mono", sans-serif; font-size: 13px; font-weight: 700; }',
        "</style></defs>",
        f'<rect width="{w}" height="{h}" rx="12" fill="#F6F3EB"/>',
        '<text x="30" y="30" class="t">시카고대 청소년(13~17세) 1,017명 설문: AI 사용자 70% 내 복수응답 교집합 추론</text>',
        '<rect x="30" y="50" width="820" height="240" rx="8" fill="#FCFBF8" stroke="#D8D2C5"/>',
    ]

    # Case 1: Minimum overlap (40%)
    bx, bw = 60, 500
    lines.append('<text x="60" y="84" class="s" font-weight="700">① 교집합 최솟값: n(A∪B) = 100% 일 때 → n(A∩B) = 63% + 77% - 100% = 40%</text>')
    # Bar A (0..63%), Bar B (37..100%)? Wait: 63% from left, 77% from right -> overlap 23..63 = 40%
    lines.append(f'<rect x="{bx}" y="96" width="{bw*0.63:.1f}" height="32" rx="4" fill="rgba(14,107,168,0.32)" stroke="#0E6BA8"/>')
    lines.append(f'<rect x="{bx+bw*0.23:.1f}" y="102" width="{bw*0.77:.1f}" height="32" rx="4" fill="rgba(217,78,40,0.32)" stroke="#D94E28"/>')
    lines.append(f'<rect x="{bx+bw*0.23:.1f}" y="96" width="{bw*0.40:.1f}" height="38" fill="rgba(21,122,88,0.45)" stroke="#157A58" stroke-width="1.8"/>')
    lines.append(f'<text x="{bx+bw*0.43:.1f}" y="120" text-anchor="middle" class="num" fill="#0B4F38">최소 40%</text>')

    # Case 2: Maximum overlap (63%)
    lines.append('<text x="60" y="178" class="s" font-weight="700">② 교집합 최댓값: A ⊂ B 일 때 → n(A∩B) = min(63%, 77%) = 63%</text>')
    lines.append(f'<rect x="{bx}" y="190" width="{bw*0.77:.1f}" height="38" rx="4" fill="rgba(217,78,40,0.25)" stroke="#D94E28"/>')
    lines.append(f'<rect x="{bx}" y="193" width="{bw*0.63:.1f}" height="32" rx="4" fill="rgba(21,122,88,0.45)" stroke="#157A58" stroke-width="1.8"/>')
    lines.append(f'<text x="{bx+bw*0.315:.1f}" y="214" text-anchor="middle" class="num" fill="#0B4F38">최대 63% (A⊂B)</text>')

    # Right summary badge
    lines.append('<rect x="595" y="78" width="230" height="180" rx="8" fill="#FFF" stroke="#D8D2C5"/>')
    lines.append('<text x="615" y="108" class="s" font-weight="700" fill="#15181C">교과 연결 핵심 공식</text>')
    lines.append('<text x="615" y="136" class="num" fill="#0E6BA8">n(A∩B) ∈ [40%, 63%]</text>')
    lines.append('<text x="615" y="164" class="s">• A (답 얻기): 63%</text>')
    lines.append('<text x="615" y="186" class="s">• B (아이디어·점검): 77%</text>')
    lines.append(f'<text x="615" y="214" class="s" fill="#157A58" font-weight="700">전체 1,017명 기준 환산:</text>')
    lines.append(f'<text x="615" y="234" class="s">약 {v["min_total"]}% ~ {v["max_total"]}% 학생이 병행</text>')

    lines.append('<text x="60" y="268" class="s">※ 복수응답 비율의 합(140%)이 100%를 초과한 40%p는 반드시 두 목적을 모두 사용하는 학생의 최소 비율입니다.</text>')
    lines.append("</svg>")
    return "\n".join(lines)


def main() -> None:
    lat = verify_lattice_math()
    cross = verify_crossover_math()
    venn = verify_venn_math()

    print("=== [Vol.01] Mathematical Verification Report ===")
    print(f"Lattice det(B)={lat['det_b']}, H(B)={lat['hadamard_b']:.4f}, H(B')={lat['hadamard_bp']:.4f}")
    print(f"Good basis rounding: c={lat['c_good']} -> z={lat['z_good']} -> v*={lat['v_good']}, err={lat['err_good']:.4f}")
    print(f"Bad basis rounding : c={lat['c_bad']} -> z={lat['z_bad']} -> v_bad={lat['v_bad']}, err={lat['err_bad']:.4f}")
    print(f"Crossover n* (classical BKZ) = {cross['n_star_classical']:.2f} (log2T={cross['y_star_classical']:.2f})")
    print(f"Crossover n* (quantum BKZ)   = {cross['n_star_quantum']:.2f} (log2T={cross['y_star_quantum']:.2f})")
    for n, info in cross["nist"].items():
        print(f"  NIST n={n}: BKZ={info['bkz_classical']:.2f} vs Asymp={info['asymp']:.2f} (gap=+{info['gap_vs_classical']:.2f} bits)")
    print(f"Youth AI intersection: [{venn['min_inter']}%, {venn['max_inter']}%] of AI users ({venn['min_total']}%~{venn['max_total']}% total)")

    outputs = {
        "fig-lattice-basis.svg": build_fig_lattice_basis(lat),
        "fig-crossover.svg": build_fig_crossover(cross),
        "fig-radar-matrix.svg": build_fig_radar_matrix(),
        "fig-radar-pinknoise.svg": build_fig_radar_pinknoise(),
        "fig-radar-venn.svg": build_fig_radar_venn(venn),
    }
    for fname, content in outputs.items():
        path = ASSETS_DIR / fname
        path.write_text(content, encoding="utf-8")
        print(f"Generated {path} ({len(content)} chars)")


if __name__ == "__main__":
    main()
