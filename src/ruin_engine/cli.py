"""CLI entrypoint for Actuarial Ruin Theory Lab."""

from __future__ import annotations

import argparse
import os
from ruin_engine.engine import run_ruin_study
from ruin_engine.report import render_html_report


def main() -> None:
    parser = argparse.ArgumentParser(description="Cramer-Lundberg Actuarial Ruin Theory Lab")
    parser.add_argument("--lam", type=float, default=20.0)
    parser.add_argument("--mean-claim", type=float, default=50.0)
    parser.add_argument("--theta", type=float, default=0.25)
    parser.add_argument("--out-html", default="docs/sample_report.html")
    args = parser.parse_args()

    res = run_ruin_study(lam=args.lam, mean_claim=args.mean_claim, theta=args.theta)
    os.makedirs(os.path.dirname(args.out_html) or ".", exist_ok=True)
    with open(args.out_html, "w", encoding="utf-8") as f:
        f.write(render_html_report(res))
    print(f"Ruin study done: R_exp={res['R_exponential']:.5f}, R_gamma={res['R_gamma_alpha2']:.5f}, HTML -> {args.out_html}")


if __name__ == "__main__":
    main()
