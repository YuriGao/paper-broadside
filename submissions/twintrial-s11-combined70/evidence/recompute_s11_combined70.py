"""Recompute Table S11 "Combination 70%" for Franka419 closed loop, Ctrl-World.

Independent re-implementation of the task-held-out logistic trust score described in
Sec. 3.3 / Table S11 of arXiv:2612.26425v2, used to check the single cell
closed loop / Ctrl-World / Combination 70%.

Inputs (public, CC BY 4.0):
  https://huggingface.co/datasets/Robbyant-Research/TwinTrial-Franka419
    results/franka419-closed/ctrl-world/verdicts.jsonl
    results/paper_tables.csv

Usage:
  python3 recompute_s11_combined70.py PATH_TO_results

No judge API call is made; only the released verdicts are read.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np


def load(root):
    path = Path(root) / "franka419-closed" / "ctrl-world" / "verdicts.jsonl"
    return [json.loads(line) for line in path.read_text().splitlines()]


def features(records):
    """s_valid = validity/5, s_judge = |2q-1|; model features are 1 - s_*. """
    validity = np.array([r["validity"] for r in records], float) / 5
    judge = np.abs(2 * np.array([r["success_score"] for r in records], float) - 1)
    return np.column_stack([1 - validity, 1 - judge])


def fit_logistic(design, labels, penalty, iters=100000, tol=1e-13):
    """L2-penalised logistic regression, intercept unpenalised, full-batch Newton."""
    beta = np.zeros(design.shape[1])
    for _ in range(iters):
        logits = design @ beta
        prob = np.exp(-np.logaddexp(0, -logits))
        grad = design.T @ (prob - labels) + penalty @ beta
        if np.max(np.abs(grad)) < tol:
            return beta
        hess = design.T @ ((prob * (1 - prob))[:, None] * design) + penalty
        beta = beta - np.linalg.solve(hess, grad)
    raise RuntimeError("did not converge")


def crossfit_scores(records, feats, correct):
    """Leave-one-task-out: fit on six tasks, score the held-out task."""
    task = np.array([r["task"] for r in records])
    design = np.column_stack([np.ones(len(feats)), feats])
    penalty = np.diag([0.0, 1.0, 1.0])
    scores = np.full(len(feats), np.nan)
    for held_out in sorted(set(task)):
        train = task != held_out
        test = task == held_out
        beta = fit_logistic(design[train], correct[train].astype(float), penalty)
        scores[test] = np.exp(-np.logaddexp(0, -(beta[0] + feats[test] @ beta[1:])))
    return scores


def main():
    root = sys.argv[1] if len(sys.argv) > 1 else "results"
    records = load(root)
    label = np.array([r["label"] for r in records])
    predicted = np.array([r["success"] for r in records])
    correct = predicted == label
    feats = features(records)
    scores = crossfit_scores(records, feats, correct)

    n = len(records)
    keep = math.ceil(n * 0.7)
    order = np.argsort(-scores, kind="stable")
    kept = order[:keep]
    agreement = 100 * correct[kept].mean()

    print(f"trials n            = {n}")
    print(f"kept at 70%         = {keep}")
    print(f"correct among kept  = {int(correct[kept].sum())}")
    print(f"agreement           = {agreement:.4f}  ->  {agreement:.1f}")
    print("paper Table S11     = 53.7")

    boundary = scores[order[keep - 1]]
    tied = np.where(scores == boundary)[0]
    just_below = order[keep]
    group = list(tied) + [just_below]
    spread = float(max(scores[i] for i in group) - min(scores[i] for i in group))
    print()
    print(f"boundary score      = {boundary!r}")
    print(f"exact ties          = {len(tied)}")
    print(f"just below boundary = index {just_below}, score {scores[just_below]!r}")
    print(f"score spread        = {spread:.3e}")
    print(f"tasks in the group  = {sorted({records[i]['task'] for i in group})}")
    print()
    print("boundary group (index, task, validity, success_score, label, judge, correct):")
    for i in group:
        r = records[i]
        print(f"  {i:4d} {r['task']} validity={r['validity']} q={r['success_score']}"
              f" label={r['label']} judge={r['success']} correct={bool(correct[i])}")

    alternative = np.concatenate([np.where(scores > boundary)[0], tied[:-1], [just_below]])
    alt_agreement = 100 * correct[alternative].mean()
    print()
    print(f"same count, one tied row swapped for the row just below:")
    print(f"  correct = {int(correct[alternative].sum())} -> {alt_agreement:.4f}  ->  {alt_agreement:.1f}")


if __name__ == "__main__":
    main()