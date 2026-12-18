# E1 结果 — Bayesian posterior-predictive PI（预注册重分析）

日期：2026-12-17（EST）。协议：`PREREGISTRATION-E1.md` v3.2（运行前经
Codex xhigh 协议审查、agy xhigh 协议审查、Codex xhigh 代码审查，
意见均已写入 amendment log 并落实；Dai 对照为 20:20 dated amendment，
在看 Dai 结果前写入）。代码 `e1_bayes_pi.py`，合成测试
`test_e1_synthetic.py` 全过。结果 `results/e1_results.json` +
`results/e1_pairs.csv`，运行日志 `results/e1_run.log`。

## 结论先行（对 bar）

- **数值 bar 达到**：主变体 bayes_hn035 在主总体（exact scope，
  bank ≤2019 → test >2019，51 pairs / 32 units）覆盖 **48/51 = 0.941**
  （bar ≥0.85），平均 log 宽度 **2.060**（bar ≤4.0），interval score
  **2.333**。对照：DL PI 34/51 = 0.667 / 1.069 / IS 5.181；冻结
  conformal λ=4.5075 为 48/51 = 0.941 / 4.820 / IS 5.692（同覆盖、
  宽度 2.34 倍）；EB pooling 40/51 = 0.784 / 1.009；variance floor
  42/51 = 0.824 / 1.283 / IS 3.897。
- **但按冻结协议，正式 verdict = INVALID（不得宣称 PASS）**：
  refinement 检查触发（主设置 vs G=960/R=8192/S=8192：最大端点差
  0.0075 > 冻结阈值 0.002，hit 变化 0），按协议以 refined 设置重跑
  全部主总体变体并采纳其数字（上表即 refined 数字，与主设置覆盖/
  宽度三位小数相同）；随后的 stability 检查（R=32768/S=16384）
  最大端点差仍为 0.0055 > 0.002（平均端点差 0.00013，hit 变化 0），
  触发冻结的「数值不稳定 ⇒ 不得 PASS」规则。端点噪声来自
  systematic-resampling 分量约减 + missing-v Monte Carlo；覆盖判定
  本身三套设置完全一致（48/51）。我们不事后放宽阈值；下一轮确认性
  运行应改用精确分量积分或更大 S，并以 hit/宽度稳定性而非最大端点
  差为判据（须在新数据前预注册）。
- **诚实标签**：51 pairs 是 exploratory-contaminated（参与了方法
  选择），这是预注册重分析，不是确认。覆盖的 unit-cluster bootstrap
  95% CI [0.857, 1.000]（32 units；connected-component bootstrap
  [0.837, 1.000]，12 components、有效 7.2）；Wilson CI [0.841, 0.980]。
  n=51 下真覆盖 0.85 的方法过 ≥44/51 的概率只有 49.5%（协议 §4）；
  48/51 是强于 bar 的点估计，但不证明真覆盖 ≥0.85，更不证明名义
  95% 校准（点估计 0.941 接近名义，CI 宽）。
- 复现检查全过：pair 集合与 `pivot/results/exp1_pairs.csv` 一致且无
  重复；数据/代码 hash 与冻结值一致；DL/conformal/EB hits 与宽度
  精确复现先前数字。ESS 硬地板未触发（主总体 child ESS min 636、
  parent min 757，主设置；无升级）。

## 主总体全表（51 pairs / 32 units，refined 设置）

| 方法 | hits | 覆盖 | 平均 log 宽 | IS | MAE(log) |
|---|---:|---:|---:|---:|---:|
| **bayes_hn035（主）** | 48 | 0.941 | 2.060 | 2.333 | 0.347 |
| bayes_no_snew（消融） | 45 | 0.882 | 1.448 | 2.959 | 0.346 |
| bayes_no_borrow | 48 | 0.941 | 2.129 | 2.586 | 0.362 |
| bayes_complete_case | 47 | 0.922 | 2.078 | 2.401 | 0.349 |
| bayes_missing_plugin | 48 | 0.941 | 2.067 | 2.302 | 0.348 |
| bayes_tau_fixed（后验中位） | 46 | 0.902 | 1.712 | 2.437 | 0.347 |
| bayes_tau_dl（τ=DL 估计） | 47 | 0.922 | 1.835 | 2.586 | 0.325 |
| bayes_hn020 | 46 | 0.902 | 1.729 | 2.444 | 0.352 |
| bayes_hn050 | 49 | 0.961 | 2.353 | 2.506 | 0.344 |
| bayes_hc035（截断） | 49 | 0.961 | 2.462 | 2.635 | 0.343 |
| bayes_se067（方差×0.67） | 47 | 0.922 | 1.907 | 2.386 | 0.347 |
| bayes_se150（方差×1.5） | 49 | 0.961 | 2.267 | 2.354 | 0.347 |
| bayes_se067_missing | 48 | 0.941 | 2.062 | 2.327 | 0.347 |
| bayes_se150_missing | 48 | 0.941 | 2.059 | 2.339 | 0.347 |
| bayes_se067_snew | 47 | 0.922 | 1.906 | 2.399 | 0.347 |
| bayes_se150_snew | 49 | 0.961 | 2.268 | 2.350 | 0.347 |
| dl_pi | 34 | 0.667 | 1.069 | 5.181 | 0.362 |
| dl_pi_snew（中位 v） | 39 | 0.765 | 1.195 | 4.344 | 0.362 |
| dl_pi_snew_integrated | 46 | 0.902 | 1.891 | 2.806 | 0.362 |
| conformal λ=4.5075 | 48 | 0.941 | 4.820 | 5.692 | 0.362 |
| eb_shrinkage | 40 | 0.784 | 1.009 | 4.454 | 0.362 |
| eb_floor | 42 | 0.824 | 1.283 | 3.897 | 0.362 |

配对差（unit-cluster bootstrap 95% CI）：vs DL 覆盖差 CI
[+0.128, +0.474]，discordant 14 胜 0 负（McNemar p=0.00012，独立对
参考）；vs eb_floor 覆盖差 CI [+0.036, +0.238]，6 胜 0 负（p=0.031）；
vs dl_pi_snew_integrated 覆盖差 CI [0, +0.111]，2 胜 0 负，IS 差 CI
[−1.377, +0.092]——更简单的方法（DL + s_new 分布积分）已达 46/51、
宽 1.891，Bayes 增量（+2 hits、IS 更低）在此 n 下不能确立。
simpler-method 规则：无对照同时满足 hits≥主、宽≤主、IS<主；
dl_pi_snew_integrated 本身也清 bar（0.902/1.891），报告中应并列呈现。

## 机制分解（描述性，协议 §1/§10）

- **s_new 是最大单项**（H-a 支持）：去掉 s_new 覆盖 48→45、宽
  2.060→1.448、IS 变差；DL 加中位 v_new 34→39 hits，加分布积分
  34→46 hits。原 DL PI 漏未来抽样误差是 0.667 的主要解释；
  §5.5 方差分布代理（log v ~ N(−4.635, 2.534²)，v 中位 0.0097、
  均值 0.241，2,455 个 study 点）在此数据上有效，但 b=2.53 极宽，
  尾部主导——这是宽度的来源，也是最脆弱的建模选择。
- **τ 正则化/积分次之**（H-b 部分支持）：τ 固定在 DL 估计
  47/51、固定在后验中位 46/51、完整积分 48/51。DL τ̂²=0 子组
  （10 pairs/7 units）：DL 仅 3/10，Bayes 10/10，eb_floor 9/10；
  τ̂²>0 子组（41 pairs）：Bayes 38、DL 31。
- **跨 scope borrowing 与 missing-SE 处理是小项**（H-c 量化）：
  no_borrow 同 48 hits 但更宽（2.129）、IS 更差（2.586），中心
  MAE 更差（0.362 vs 0.347）；complete-case 47 hits；
  missing plug-in 48 hits、IS 略优（2.302）。parent 可用 22/32 units
  （study-disjoint 排除使 10 个 unit 失去 parent；record-only 口径
  32/32），借用 prior SD 中位 0.324。missing-SE 子组仅 8 pairs，
  不作解读。
- **先验敏感性**：HN0.20→46、HN0.35→48、HN0.50→49 hits，净差 3
  （< 预注册脆弱阈值 4），但覆盖随先验尺度单调、宽度 1.73→2.35：
  k 小时先验仍是方法的一部分，单点数字须连同此敏感性报告。
  SE 方差 ×0.67/×1.5：47/49 hits；仅 missing 缩放几乎无影响，
  敏感性几乎全来自 s_new。
- 子组：k=2（32 pairs/17 units）Bayes 31/32 vs DL 25/32；
  k=3–4（16 pairs）14 vs 8；k≥5 仅 3 pairs 不解读。

## 次要总体（描述性，同样 exploratory）

| 总体 | n/units | Bayes 覆盖/宽/IS | DL | dl+s_new 积分 | eb_floor |
|---|---|---|---|---|---|
| crash_inter（≤2019→>2019） | 38/25 | 35/38=0.921 / 2.034 / 2.635 | 0.658/1.092 | 0.868/1.921 | 0.763/1.297 |
| treatment（≤2019→>2019） | 29/16 | 27/29=0.931 / 1.860 / 2.107 | 0.655/0.786 | 0.931/1.625 | 0.897/0.984 |
| exact 历史（≤2014→2015–19） | 27/19 | 27/27=1.000 / 2.140 / 2.140 | 0.815/1.021 | 1.000/2.055 | 0.926/1.224 |

历史总体 conformal λ 由该 era 导出，属污染参考（27/27、宽 4.603），
不作前瞻对照。treatment 总体 dl_pi_snew_integrated 与 Bayes 同覆盖
且更窄——再次提示简单修正已拿走大部分增益。

## Dai-style 同口径对照（协议 §14，20:20 amendment）

公平标注：67% 是**我们** reference DL PI 的数字；Dai et al. 无
CI/覆盖宣称（SE 仅作 retrieval 权重 1/(1+10·SE)，reranker 卡剥离
SE/CI）。下表是同一 temporal 任务下「点预测 + 不确定性表达」的
对照，**不是**指控 Dai 区间失败；Dai-style 为按公开描述的复现近似
（head-to-head 预注册 A1–A4），非 Dai 模型本身，其学习型弃权无法
复现、未评估。

点预测（主总体 51 pairs，log-CMF）：

| 方法 | MAE | 中位 AE | 偏差(中心−y) | RMSE |
|---|---:|---:|---:|---:|
| Bayes 后验中位 | 0.347 | 0.194 | −0.013 | 0.490 |
| DL μ | 0.362 | 0.196 | −0.024 | 0.533 |
| dai_exact 代表记录 | 0.456 | 0.256 | **−0.319** | 0.775 |
| dai_exact retrieval 代表 | 0.474 | 0.316 | −0.278 | 0.772 |
| dai_broad 代表记录 | 0.802 | 0.398 | **−0.697** | 1.171 |

配对 MAE 差（Bayes − dai_exact）= −0.109，unit-cluster bootstrap
95% CI [−0.243, +0.011]（含 0，n=51 不能确立点预测优越性）；
Bayes − dai_broad = −0.455，CI [−0.795, −0.153]。dai 代表记录偏差
−0.32（系统性偏向大 benefit，与 (1−CMF) 奖励一致）；broad 池
代表记录仅 66.7% 来自 exact scope，偏差 −0.70。
区间：Dai-style 不发区间，**覆盖不适用**（主声明）。构造区间
敏感性（非 Dai 输出）：用代表记录自身 SE（oracle，卡上已剥离）
±1.96·se/cmf 覆盖 28/51=0.549、宽 0.678、IS 11.360；典型 SE
构造 20/51=0.392。thin 证据：k=2 占 32/51 pairs（62.7%）、
k≤3 占 84.3%。不确定标注率：Bayes PI 含 CMF=1 的比例 98.0%
（thin k=2 中 96.9%）——即几乎总是表达不确定，这本身也说明
PI 宽到很少能排除无效应；Dai-style substitute 标注率 0（构造使然，
非 Dai 模型弃权证据）；构造 CI 含 1 的比例 39.2%（thin 中 50%）。
thin 子组 MAE：Bayes 0.286 vs dai_exact 0.409。

能证明：同任务同证据下，pooling+预测不确定性在点误差（尤其对
broad 池选择）、偏差、区间表达上优于单记录 benefit 奖励选择；
不能证明：Dai 模型在其 query 任务上的质量、其弃权、或任何关于
Dai 的区间校准结论。

## 局限与下一步

Exploratory-contaminated pairs；n=51 功效；adjusted-SE 口径；
median 结果的方差代理与 (a,b) plug-in（b=2.53 尾部主导）；
informative missingness 可能；moment-matched borrowing 代理；
HC 截断；时间漂移未建模；32 units cluster bootstrap 近似且
test study 跨 unit（23 个 test studies，16 个跨 unit，12 个
connected components）。正式 verdict 因冻结数值稳定性阈值 =
INVALID，尽管三套数值设置覆盖判定一致。
下一步（须新预注册）：(1) 数值：精确分量积分/更大 S，稳定性判据
改为 hit+宽度；(2) 确认：下一批 unseen pairs（新 snapshot/未来
研究）上冻结 HN0.35 与 §5.5 拟合规则；(3) 与 dl_pi_snew_integrated
的增量价值需更大 n 才能分辨——若确认集上仍无增量，应推荐更简单
的 DL+s_new 积分。
