"""Warm editorial SVG HTML report generator for Cramer-Lundberg Ruin Theory Engine."""

from __future__ import annotations

from typing import Dict, Any

SHELL = '<!DOCTYPE html>\n<html lang="en">\n<head>\n<meta charset="UTF-8" />\n<meta name="viewport" content="width=device-width, initial-scale=1.0" />\n<title>{title}</title>\n<style>\n  :root {{\n    --bg: #fbf7f0;\n    --card: #fffdf8;\n    --ink: #241f1a;\n    --muted: #6c6258;\n    --accent: #b85d2b;\n    --accent2: #2d6a4f;\n    --border: #e6dccf;\n  }}\n  * {{ box-sizing: border-box; }}\n  body {{\n    margin: 0; padding: 32px 18px;\n    background: var(--bg); color: var(--ink);\n    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Georgia, serif;\n    line-height: 1.6;\n  }}\n  .wrap {{ max-width: 980px; margin: 0 auto; }}\n  header {{\n    border-bottom: 2px solid var(--border);\n    padding-bottom: 18px; margin-bottom: 24px;\n  }}\n  .eyebrow {{\n    text-transform: uppercase; letter-spacing: 0.12em; font-size: 12px;\n    color: var(--accent); font-weight: 700;\n  }}\n  h1 {{ margin: 6px 0 8px; font-size: 30px; }}\n  .sub {{ color: var(--muted); margin: 0; font-size: 15px; }}\n  .kpis {{\n    display: grid; grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));\n    gap: 14px; margin: 22px 0;\n  }}\n  .kpi {{\n    background: var(--card); border: 1px solid var(--border);\n    border-radius: 12px; padding: 16px 18px;\n  }}\n  .kpi .lbl {{ font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.06em; }}\n  .kpi .val {{ font-size: 24px; font-weight: 700; margin-top: 4px; color: var(--ink); }}\n  .kpi .note {{ font-size: 12px; color: var(--accent2); margin-top: 2px; }}\n  .card {{\n    background: var(--card); border: 1px solid var(--border);\n    border-radius: 14px; padding: 22px; margin-bottom: 20px;\n  }}\n  h2 {{ margin: 0 0 12px; font-size: 19px; color: var(--accent); }}\n  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}\n  th, td {{ text-align: left; padding: 9px 10px; border-bottom: 1px solid var(--border); }}\n  th {{ color: var(--muted); font-size: 12px; text-transform: uppercase; }}\n  .memo {{\n    white-space: pre-wrap; background: #f6efe4; padding: 16px;\n    border-left: 4px solid var(--accent); border-radius: 8px; font-size: 14px;\n  }}\n  footer {{ text-align: center; color: var(--muted); font-size: 12px; margin-top: 28px; }}\n</style>\n</head>\n<body>\n<div class="wrap">\n  <header>\n    <div class="eyebrow">{eyebrow}</div>\n    <h1>{title}</h1>\n    <p class="sub">{subtitle}</p>\n  </header>\n  <section class="kpis">{kpi_html}</section>\n  {body_html}\n  <footer>Generated with zero-dependency Python · Kai Teng (TurkeyKai) Quantitative &amp; Actuarial Portfolio</footer>\n</div>\n</body>\n</html>\n'


def build_ruin_svg(curve: list[dict]) -> str:
    w, h = 860, 260
    pad_l, pad_r, pad_t, pad_b = 58, 26, 22, 36
    max_u = max(r["u"] for r in curve) or 1.0

    def pt(u: float, p: float) -> str:
        x = pad_l + (u / max_u) * (w - pad_l - pad_r)
        y = h - pad_b - min(1.0, p) * (h - pad_t - pad_b)
        return f"{x:.1f},{y:.1f}"

    bnd = " ".join(pt(r["u"], r["lundberg_bound"]) for r in curve)
    ex  = " ".join(pt(r["u"], r["exact_inf_ruin"]) for r in curve)
    xol = " ".join(pt(r["u"], r["mc_xol_5y"]) for r in curve)
    return (
        f'<svg viewBox="0 0 {w} {h}" width="100%" style="background:#f9f4eb;border-radius:10px">'
        f'<polyline fill="none" stroke="#9e9082" stroke-width="2" stroke-dasharray="5,4" points="{bnd}"/>'
        f'<polyline fill="none" stroke="#b85d2b" stroke-width="3" points="{ex}"/>'
        f'<polyline fill="none" stroke="#2d6a4f" stroke-width="3" points="{xol}"/>'
        f'<line x1="{pad_l}" y1="{h-pad_b}" x2="{w-pad_r}" y2="{h-pad_b}" stroke="#cbbba7" stroke-width="1.5"/>'
        f'<text x="{w-pad_r-8}" y="34" text-anchor="end" font-size="12" fill="#6c6258">Dashed: Lundberg Bound e^(-Ru)</text>'
        f'<text x="{w-pad_r-8}" y="52" text-anchor="end" font-size="12" font-weight="700" fill="#b85d2b">Terracotta: Exact Infinite Ruin &psi;(u)</text>'
        f'<text x="{w-pad_r-8}" y="70" text-anchor="end" font-size="12" font-weight="700" fill="#2d6a4f">Forest: 5-Year XoL Reinsured Ruin</text>'
        "</svg>"
    )


def render_html_report(res: Dict[str, Any]) -> str:
    row500 = [r for r in res["curve"] if r["u"] == 500][0]
    kpis = [
        ("Adjustment Coeff R (Exp)", f"{res['R_exponential']:.5f}", f"&theta;={res['theta']*100:.0f}%, E[X]={res['mean_claim']:.0f}"),
        ("Adjustment Coeff R (Gamma)", f"{res['R_gamma_alpha2']:.5f}", "Lower variance -> larger R"),
        ("Exact Ruin @ u=500", f"{row500['exact_inf_ruin']*100:.2f}%", f"Bound {row500['lundberg_bound']*100:.2f}%"),
        ("5Y XoL Ruin @ u=500", f"{row500['mc_xol_5y']*100:.2f}%", f"Gross 5Y: {row500['mc_gross_5y']*100:.2f}%"),
    ]
    kpi_html = "".join(
        f'<div class="kpi"><div class="lbl">{a}</div><div class="val">{b}</div><div class="note">{c}</div></div>'
        for a, b, c in kpis
    )
    rows = "".join(
        f"<tr><td>{r['u']}</td><td>{r['lundberg_bound']*100:.2f}%</td><td>{r['exact_inf_ruin']*100:.2f}%</td><td>{r['mc_gross_5y']*100:.2f}%</td><td><b>{r['mc_xol_5y']*100:.2f}%</b></td></tr>"
        for r in res["curve"]
    )
    body = f"""
  <div class="card">
    <h2>Ruin Probability Decay vs Initial Surplus u</h2>
    {build_ruin_svg(res["curve"])}
  </div>
  <div class="card">
    <h2>Surplus Sensitivity Table (Gross vs Excess-of-Loss Retention M=120)</h2>
    <table>
      <tr><th>Initial Surplus u</th><th>Lundberg Bound</th><th>Exact &psi;(u)</th><th>Gross 5Y MC</th><th>XoL Reinsured 5Y MC</th></tr>
      {rows}
    </table>
  </div>
"""
    return SHELL.format(
        eyebrow="Actuarial Risk Theory · Cramer-Lundberg + Panjer Recursion",
        title="Actuarial Ruin Theory & Reinsurance Surplus Lab",
        subtitle="Lundberg adjustment coefficient, exact & bounded ruin probabilities, Panjer aggregate claims, and XoL reinsurance impact.",
        kpi_html=kpi_html,
        body_html=body,
    )
