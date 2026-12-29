# Actuarial Ruin Theory & Reinsurance Lab (`actuarial-ruin-theory-cramer-lundberg`)

> **Zero-dependency Python collective risk & ruin theory laboratory** implementing the **Cramér-Lundberg surplus process**, **Lundberg adjustment coefficient $R$**, **exact Exponential ruin probability $\psi(u)$**, **Panjer compound Poisson recursion**, and **Monte Carlo finite-horizon ruin $\psi(u, T)$ with Excess-of-Loss (XoL) reinsurance**.
>
> **零依赖精算破产论与再保险盈余实验室**：完整实现 Cramér-Lundberg 聚合风险模型、Lundberg 调节系数 $R$ 求解、指数索赔精确破产概率、Panjer 复合泊松精确递推，以及超赔再保险（XoL）对有限期破产概率的影响模拟。

---

## Quick Start / 快速运行
```bash
PYTHONPATH=src python3 -m ruin_engine.cli --lam 20 --mean-claim 50 --theta 0.25 --out-html docs/sample_report.html
PYTHONPATH=src python3 -m unittest discover -s tests -v
```
