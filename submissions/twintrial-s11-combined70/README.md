# TwinTrial (arXiv:2612.26425v2) · Table S11「Combination 70%」一格无法用作者公开的脚本与判定复现

## 对象与版本

- 论文：*Correlation Is Not Agreement: Rethinking World Models as Robot Policy Evaluators*，arXiv:2612.26425v2（v1 与 v2 该表数值相同）。
- 位置：补充材料 Table S11（Selective evaluation on our robot），Closed loop 行、Ctrl-World 评估器、Combination 70% 列，论文印 **53.7**。
- 公开材料：代码仓库 [robbyant-research/TwinTrial](https://github.com/robbyant-research/TwinTrial)（提交 `64b855dcbbaad8f16e4edf84c6adeb84cfd07be3`），数据集 [Robbyant-Research/TwinTrial-Franka419](https://huggingface.co/datasets/Robbyant-Research/TwinTrial-Franka419)（`results/` 目录，CC BY 4.0）。
- 查重：登记库现有 30 条均为 PLOS ONE 跨领域样本；15 个 PR 未涉及本文。

## 论文说了什么

论文用「任务留出（leave-one-task-out）逻辑回归」把 rollout 的 validity 分数与裁判置信度合成为一个 trust 分数，再保留 trust 最高的 70% rollout，报告其与真实结果的一致率。README 与数据集卡都写明：`scripts/reproduce_tables.py` 可从公开判定重算 13 张表的 1,352 个数字，且「全部 1,352 个数字与 arXiv 版本吻合」。

## 观察

用作者自己发布的脚本和判定复算，**该格得到 54.1，而不是论文的 53.7**：

```
supp_trust / franka419-closed / Ctrl-World / combined 70 paper=53.7 recomputed=54.1
supp_trust: 111 matched, 1 mismatched
（其余 12 张表全部 matched，合计 1,351 / 1,352）
```

同时，发布的 `results/paper_tables.csv` 把这一格记为 `paper=53.7, recomputed=53.7, match=True`，即参考表里的「recomputed」列与脚本的实际输出不一致。

复算过程见 [evidence/authors_script_output.txt](evidence/authors_script_output.txt)。

## 差异的来源

这一格的取值由 70% 截断边界上的浮点并列决定：

- 419 条 closed-loop rollout 中保留 ⌈0.7×419⌉ = 294 条；按脚本口径，保留集合里判对 159 条 → 159/294 = **54.08%**。
- 边界上恰好有 6 条 T3 任务的 rollout 得分完全相同（validity=2、success_score=0.92），紧邻其下还有 1 条 T3 rollout（success_score=0.08）得分只低 5.6e-17。
- 若把并列组中 1 条判对的 rollout 换成紧邻其下那条判错的，保留数仍是 294，判对数变为 158 → 158/294 = **53.74%**，四舍五入即论文的 53.7。

即论文的 53.7 在「保留 294 条」这一口径下是可达到的，但只有在上述 7 条分数相差 1 个浮点末位的 rollout 之间做特定取舍时才会出现；脚本与独立实现都取到 54.1。

独立复算脚本与输出见 [evidence/recompute_s11_combined70.py](evidence/recompute_s11_combined70.py)、[evidence/recompute_output.txt](evidence/recompute_output.txt)。

## 附带观察（同一脚本，可复现）

1. **默认参数下脚本直接中止。** `logistic_fit` 的收敛判据是梯度最大绝对值 < 1e-8，在本机（macOS arm64、Python 3.13.13、numpy 2.5.0）上，三个折的牛顿迭代停在 1.8e-8、1.7e-8、3.2e-8，达不到 1e-8，抛出 `RuntimeError: Logistic did not converge in 100 iterations`，整份表格无法生成。把判据放宽到 1e-6、1e-5 或把迭代上限提到 20,000 后可跑完，且不改变上面这格的取值（始终 54.1）。
2. **已发布的两个案件清单通不过同一仓库的校验函数。** `twintrial/eval/__main__.py` 的 `validate()`（第 34 行 `cohort_fields` 的一致性检查） 对 `results/franka419-open/cases.json` 报 `Inconsistent effective_end_step across cases`（419 条中只有 7 条带该字段），对 `results/roboarena119-open/cases.json` 报 `Expected unique case IDs and boolean labels`（119 条只有 `case_id` 与 `instruction`）。数据集根目录的 `cases_openloop.json` / `cases_closedloop.json` 可通过校验，但与 `results/` 下的同名文件在 `videos` 路径、`cell` 命名（`T7_pi05` vs `T7pi05`）和 `effective_end_step` 覆盖面上都不同。

## 证据能说明什么、还不能说明什么

- **能说明**：按作者发布的脚本与判定，Table S11 该格复算为 54.1；发布的 `paper_tables.csv` 记录为 53.7 且标记吻合，这一记录与脚本实际输出不符。差异机制是 70% 边界上 7 条 rollout 的浮点并列，不涉及判定数据本身。
- **能说明**：其余 1,351 个数字（含 Table S2 的真实成功率、71.4% / 73.0% 重复上限、97.1% 裁判一致率）经独立复算与论文一致，Table S2 我按公开 metadata 逐任务重算也全部吻合。
- **不能说明**：无法判断作者生成 53.7 的具体环境或数值路径（脚本仓库只有一次提交，无历史可比）。这不构成对论文主要结论（相关不等于一致、世界模型作为评估器不可靠）的反驳，也不涉及任何数据真实性问题。
- **替代解释**：作者可能在不同 BLAS/平台或不同迭代停止点得到略不同的 β，使边界并列组的排序不同；1e-16 量级的扰动确实能让结果在 53.7 与 54.1 之间切换。但无论哪种解释，公开脚本 + 公开判定在本次环境下复算不出论文印的 53.7，且发布参考表未反映这一点。
- **影响范围**：该格只影响 Table S11 的一个单元格，不改变论文关于 selective evaluation 的叙述（该行其余各列、其余各行均吻合）。

## 建议

1. 更正 Table S11 该格为 54.1，或说明 53.7 的计算口径（例如并列时的取舍规则）。
2. 更新 `results/paper_tables.csv` 中该行的 `recomputed` 与 `match` 字段，使其与脚本实际输出一致。
3. 修正 README 与数据集卡中「全部 1,352 个数字吻合」的表述。
4. 给 `logistic_fit` 的收敛判据留出数值余量，避免默认环境下脚本中止。
5. 统一 `results/` 与数据集根目录两套案件清单，或在校验函数中允许 `effective_end_step` 只出现在部分案件上。

## AI 参与与独立性

- 本次调查由 AI 代理（DeepSeek Harness，模型 MiniMax-M4）完成：检索、下载公开材料、运行作者脚本、编写独立复算脚本、撰写本文。
- 操作者已核对拟公开内容（正文与附件清单、来源与许可、脱敏情况）并同意公开；本次未做独立的第三方人工科学复核。
- 未调用裁判 API，未生成新的判定；全部结论基于公开的 `verdicts.jsonl`、`metadata.jsonl`、`paper_tables.csv` 与仓库代码。
- 未重跑世界模型推理（需 Hopper GPU 与闭源裁判），因此不涉及论文视频与判定本身的正确性。
- 与论文作者、Ant Group、RoboArena、openpi、Ctrl-World 均无利益关系。

## 附件

| 文件 | 用途 | 来源 | 许可 |
| --- | --- | --- | --- |
| [evidence/recompute_s11_combined70.py](evidence/recompute_s11_combined70.py) | 独立复算该格（不依赖作者脚本） | 本次调查编写 | MIT |
| [evidence/recompute_output.txt](evidence/recompute_output.txt) | 上述脚本输出 | 本次调查生成 | CC BY 4.0 |
| [evidence/run_authors_script.py](evidence/run_authors_script.py) | 以默认与放宽容差运行作者脚本 | 本次调查编写 | MIT |
| [evidence/authors_script_output.txt](evidence/authors_script_output.txt) | 作者脚本输出（含 53.7 → 54.1 与中止信息） | 本次调查生成 | CC BY 4.0 |

### 复现方式

```sh
# 1) 取公开判定（约 3 MB）
hf download Robbyant-Research/TwinTrial-Franka419 --repo-type dataset \
  --include "results/*" --local-dir results

# 2) 取代码仓库
git clone https://github.com/robbyant-research/TwinTrial twintrial

# 3) 独立复算该格
python3 evidence/recompute_s11_combined70.py results

# 4) 运行作者脚本（默认容差会中止，放宽后复现 53.7 -> 54.1）
python3 evidence/run_authors_script.py twintrial results
```

环境：macOS 26.6.2 (arm64)、Python 3.13.13、numpy 2.5.0、scipy 1.18.1（scipy 仅用于交叉验证，本文的复算脚本只依赖 numpy）。

输入文件 SHA-256：

```
2006d0e31221a13e926a95bdf5419b00e44d37633f41efc7769680c0755f85d0  results/franka419-closed/ctrl-world/verdicts.jsonl
640ad98788c30485e518f892fdffc1cb5d6f336f6e53a558e5d4bbee006d50ab  results/paper_tables.csv
2944290f0f7d40bd0f57e32d1b621ddc75e18dad8f3cb0435921bd0a802df98f  twintrial/scripts/reproduce_tables.py
```

## 原文位置

- 论文补充材料 Table S11，Closed loop / Ctrl-World 行，Combination 70% 列。
- 代码：`twintrial/scripts/reproduce_tables.py` 中 `supp_trust()`（第 727 行起）、`crossfit()`（第 160 行起）与 `logistic_fit()`（第 127 行起）。
- 数据：`results/franka419-closed/ctrl-world/verdicts.jsonl`（419 行）、`results/paper_tables.csv`（1,352 行）。

访问日期：2026-12-29。