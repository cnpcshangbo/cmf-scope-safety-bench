# E2 结果 — Learned abstention head（预注册、外部评审、单次确认）

日期：2026-12-17。协议：`PREREGISTRATION-E2.md` v2（agy xhigh + Codex xhigh
双 NO-GO 后修订，评审在 `review/`）。代码 `e2_abstention.py`（哈希见协议
§12），独立复算 `e2_verify.py` 全部 PASS。确认集单次查看，未调参、未扩 n。

## 结论先行（阴性结果保留）

1. **学习头未过 bar。** Arm H 确认 FA = 5/119 = 0.0420 > 1/60 = 0.01667，
   CP 认证未达成（校准 n_unans = 70，数学上不可能认证）；cov_ans = 0.995
   过线。操作性 claim **FAIL**。
2. **干净查询的正确弃答规则是确定性 scope gate，不是学习头。**
   top-1 tier == 1 ⟺ answerable 是定理；Arm G FA = 0/119、cov_ans = 1.0
   由构造保证。原始 conf 阈值 0.545（Arm R）同样 FA = 0、cov_ans = 0.968
   （unanswerable conf 解析上限 0.54）。v3 的 FA 失败本质是阈值 0.50
   落在 unanswerable conf 分布内部的**阈值放置问题**，不是分离度不存在。
3. **去泄漏后学习头不优于单调再校准。** 匹配 cov_ans = 0.95 时 H 与 B 的
   FA 同为 0，差值 0（bootstrap CI [0,0]，退化）；AURC H 0.00592 vs
   B 0.00607，差值 cluster-bootstrap 95% CI [−0.00040, +0.00005] 含 0。
   预注册的 added-separation claim **未证实**（§9d 失败）。
4. **结构化误编码下所有臂都失效到同一量级。** p = 0.20 噪声下
   FA_noise：H 0.311、B 0.319、G 0.294、R 0.252；匹配 cov 0.95 时
   H 与 B 同为 0.277。噪声假设（§8）**失败**。35/119 个 clean-unanswerable
   查询被噪声改成 stated-answerable，基于 stated 字段的任何规则都无法
   与真 answerable 区分——这是不可约地板，gate 的 FA_noise 恰为 35/119。

## 协议要点与样本量现实

- 特征 ≤6 且**剔除精确标签解码器**：评审证明
  Y = 1{conf + missing/60 > 0.55} 精确成立（conf 含 tier 项 +
  k_exact_studies 项两个 Tier-1 指示），故 raw conf 不入头；稳定性特征
  改 identity-excluded（只计真正改变字段的扰动）。六特征：stars1、
  stability、logk、piw1、missing、margin（定义见协议 §4）。
- Burned（Exp.2 ∪ V3-2，签名去重后 738，unans 40）只做特征设计与拟合；
  校准/确认按 anchor study 哈希划分、互不重叠；构造 complete /
  sev_k/a/b/c/o / incomplete，签名去重、每 study 上限 20。
- **≥400 unanswerable 目标不可达**：distinct-scenario 总体下校准
  n_unans = 70（36 studies）、确认 n_unans = 119（47 studies，sev_o 占
  62）。全部 claim 为 **point estimate + CI** 口径；CP/LTT 仅作预注册的
  阈值选择启发式，**无 guarantee 语言**（行间聚类使 i.i.d. CP 无效）。
- 阈值：CP fixed-sequence 无一认证（校准 CP 上界 H 0.066、B 0.042），
  按看分数前修订的 fallback 用经验 NP 规则：t*_H = 0.28（校准 FA 1/70）、
  t*_B = 0.80（0/70）、t*_H−F2 = 0.75。Beta 系数约束 a,b ≥ 0
  （拟合 a = 0, b = 105.1，单调）。
- H 标准化系数：截距 8.12，stars1 −0.24，**stability +4.48**，
  logk −1.77，piw1 +2.53，missing +1.80，margin −0.37。piw1/missing
  正号为 suppressor 型（物理方向反转），提示头仍在利用 tier 条件选择
  的残余结构，报告不称其 proxy-free。

## 确认集结果（clean，单次查看；n = 1119，unans 119，ans 1000）

| 臂 | FA (k/n) | FA CP95% CI* | cov_ans | cov_overall† | 选择性 scope risk | AURC | AUGRC |
|---|---|---|---|---|---|---|---|
| H 学习头 | 5/119 = 0.0420 | [0.014, 0.095] | 0.995 | 0.859 | 0.0050 | 0.00592 | 0.00571 |
| H−F2 消融 | 7/119 = 0.0588 | [0.024, 0.117] | 0.589 | 0.513 | 0.0117 | 0.02438 | 0.01898 |
| B beta+LTT | 2/119 = 0.0168 | [0.002, 0.059] | 0.991 | 0.852 | 0.0020 | 0.00607 | 0.00584 |
| G scope gate | 0/119 = 0 | [0, 0.031] | 1.000 | 0.858 | 0 | — | — |
| R conf≥0.545 | 0/119 = 0 | [0, 0.031] | 0.968 | 0.830 | 0 | — | — |
| V3 conf≥0.50 | 51/119 = 0.429 | [0.338, 0.523] | 1.000 | 0.919 | 0.0485 | — | — |

\* 名义 CP（独立性假设，仅作参照）；H 的 study-cluster bootstrap 95% CI：
FA [0.009, 0.088]，cov_ans [0.987, 1.000]。† 按 benchmark prevalence
114/800 二元标准化，不恢复构造混合。AURC/AUGRC 为 enriched 混合下数值，
**不可与 v2 的 0.0117 比较**（prevalence 不同）。

Bar 对照（§7/§9）：① FA ≤ 1/60：H ✗（0.0420），B ✗（0.01681，差之毫厘），
G/R ✓（构造保证）；② cov_ans ≥ 0.90 且各 benchmark-adjacent 构造 ≥ 0.75：
H ✓（最低 complete 0.989）；③ 校准 CP 认证：✗（不可能，见上）；
④ added separation（匹配 cov 0.95 FA 差 ≥ 0.01 且 CI 全负）：✗（差 = 0）。
FA 分构造（H）：sev_o 4/62、incomplete 1/1、其余构造 0。
Study-balanced 敏感性：H FA 0.098（更差）、B 0.008；burned 未出现 study
子集（n = 127，unans 15）各臂 FA 均为 0（V3 除外 4/15）——样本太小，
仅作敏感性。确认集 167 studies 中 130 个在 burned 出现过（已披露限制）。
Answered anchor_hit@5：H 0.093、B 0.094、G 0.093、R 0.095。

## 结构化误编码（p = 0.20，同一噪声实现，金标准 = clean 标签）

转移：clean-unans → stated-ans 35/119；clean-ans → stated-unans 20/1000；
571/1119 查询字段未变（该子集 H FA 3/62，G/R 0/62，与 clean 一致）。

| 臂 | FA_noise | cov_ans_noise | safe coverage | answered SVR@5 | AURC_noise | FA@cov95 |
|---|---|---|---|---|---|---|
| H | 37/119 = 0.311 | 0.974 | 0.723 | 0.219 | 0.232 | 0.277 |
| H−F2 | 28/119 = 0.235 | 0.537 | 0.395 | 0.227 | 0.279 | 0.798 |
| B | 38/119 = 0.319 | 0.972 | 0.720 | 0.220 | 0.158 | 0.277 |
| G | 35/119 = 0.294 | 0.980 | 0.726 | 0.221 | — | — |
| R | 30/119 = 0.252 | 0.940 | 0.702 | 0.210 | — | — |
| V3 | 72/119 = 0.605 | 0.990 | 0.727 | 0.218 | — | — |

解读：stability 特征对头本身有贡献（H vs H−F2 的 AURC_noise 0.232 vs
0.279、匹配 cov FA 0.277 vs 0.798），但 conf 排序（B）在噪声下仍优于头；
冻结工作点上 H 与 B/G/R 无实质差异。误编码鲁棒性不是靠弃答头能解决的：
stated 已变成 answerable 的查询在信息上不可分辨，需要的是编码质量/
复核流程，而非更聪明的阈值。

## 限制

distinct-scenario 总体与 benchmark anchor-抽样总体的权重不同（V3 的
0.429 vs benchmark 18/114 = 0.158 不可直接比，sev_o 主导 unans）；
n_unans 小（119），FA 的 CI 宽；头只用 clean burned 训练（噪声训练未做，
评审 Option A 未采纳，理由见协议 §12）；burned-study 重叠 130/167；
单次噪声实现、单一 p。确认集已烧毁，后续 claim 需新确认集。

## 文件

`PREREGISTRATION-E2.md`（含评审处置与哈希）、`review/`（两份外部评审 +
v1 协议）、`e2_abstention.py`、`e2_verify.py`（独立复算 PASS）、
`e2_results.json`、`e2_model.json`、`e2_enumerate_stats.json`、
per-query CSV（burned/cal/conf/conf_noise）、
`e2_risk_coverage.png/pdf`（clean + noise 风险-覆盖曲线）。
