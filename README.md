# C-MET-PT · 语音驱动的动态情感人脸生成

[**Pipeline 技术路线**](#pipeline)　·　[**自动拉式看板**](https://github.com/Zealous-Speed/C-MET-PT/issues/19)　·　[GitHub Projects](https://github.com/users/Zealous-Speed/projects/1/views/1)　·　[任务依赖图](docs/roadmap.md)　·　[里程碑](https://github.com/Zealous-Speed/C-MET-PT/milestones)　·　[三人协作规则](CONTRIBUTING.md)　·　[实验依据](docs/baseline.md)

给定**一张人像和一段语音**，让生成视频中的人物保持身份和口型同步，同时让表情随这段语音的情绪变化。我们要检验的是，直接学习音频到面部运动的跨模态映射，能否比预测情感权重或普通时序回归更好地还原情感变化。

**当前阶段**　已复现上游推理并定位候选情感形变。下一步验证差分回放、动态曲线和运动解耦。仓库目前包含研究设计、实验依据与协作工具，Temporal C-MET 的训练和端到端推理待实现。

<a name="技术路线"></a>

## Pipeline

**优先验证时序跨模态情感迁移。** 先固定口型、渲染器和分区权重，检验训练时对齐语音与面部运动能否让表情更准确地跟随语音变化。若情感运动干扰发音，再单独验证自适应分区融合。

[![同一段语音驱动情感和口型，单张人像提供几何与外观。主方法学习时序跨模态迁移，右下角为候选的自适应分区融合。](docs/figures/pipeline.png?v=temporal-v3)](docs/figures/pipeline.png)

**图 1　C-MET-PT 的拟议架构。** (a) 三条推理分支与固定权重融合。(b) Temporal C-MET 的训练与预测。(c) 候选分区策略，蓝色越深表示权重越大。红色虚线仅用于训练，雪花和火焰分别标记拟冻结和拟训练的模块。图中人像及视频帧为 AI 合成示意，波形、点位和权重未取自实验。

[中文 PNG](docs/figures/pipeline.png) · [中文 SVG](docs/figures/pipeline.svg) · [English PNG](docs/figures/pipeline-en.png) · [English SVG](docs/figures/pipeline-en.svg) · [论文用 PDF](docs/figures/pipeline-en.pdf) · [公式与源码接口](temporal_cmet_pctalk_research/technical_pipeline.md)

<details>
<summary>展开英文版架构图 · View the pipeline in English</summary>

[![Speech drives emotion and lip motion. A portrait supplies geometry and appearance. The main experiment uses fixed fusion. Adaptive weighting is optional.](docs/figures/pipeline-en.png?v=temporal-v3)](docs/figures/pipeline-en.pdf)

**Figure 1. Proposed C-MET-PT architecture.** (a) Inference uses a single utterance, a portrait and fixed regional weights. (b) Training aligns speech with paired facial motion. (c) Adaptive weights are an optional ablation. The portraits and output frames are synthetic illustrations.

</details>

| 分支 | 输入与处理 | 输出与去向 |
| --- | --- | --- |
| **Audio · 情感** | 冻结 emotion2vec，把语音特征对齐到 LAC 的 T 个时间戳。借鉴 [C-MET](https://github.com/ChanHyeok-Choi/C-MET) 的视听对齐方法，用时序 Transformer 根据语音上下文预测表情变化。 | 每帧 21 个三维点的情感残差，经固定权重 M 加权和尺度归一化后叠加到口型模板上。 |
| **Lip · 发音** | [PC-Talk](https://github.com/BQ-Wang0511/PC-Talk) 从同一语音的 80 × 16 梅尔谱窗口提取每帧 512 维特征。LAC 结合风格码自回归预测。 | 每帧 6 个三维唇点的形变，写入运动模板一次，保留其余点。 |
| **Video · 身份与运动** | 从单张人像提取几何、姿态、基础表情和外观，把运动模板扩展到 T 帧。 | 融合后的驱动点与原始源点、外观特征一起送入 LivePortrait，逐帧渲染并配回原音轨。 |

**(b) 主方法怎么验证？** 训练时对齐同一时间窗内的语音和情感运动表征，并监督形变量及其帧间变化。推理时情感分支只读语音。先与动态 EMC、普通时序回归比较，再移除视听对比损失，检验跨模态对齐的贡献。若监督仅来自 EMC 差分，结论限于拟合教师的能力。

**(c) 何时验证候选方案？** 如果固定权重下出现可复现的唇音同步退化，保持情感预测和口型不变，只把固定权重 M 换成随时间变化的 W(t)。同时检查情感跟随和唇音同步，防止单靠减弱表情换取口型改善。

## 三个人如何开始

打开[实时看板](https://github.com/Zealous-Speed/C-MET-PT/issues/19)，在“可领取”列选一张卡，指派自己并把流程标签改为 `flow:doing`。**只有全部前置卡通过验收，后续工作才可领取。** 不按编号排队，没有固定的个人分工或卡数上限。

公开看板从 Issue 和前置关系自动计算状态，领取时以它为准。拥有项目权限的成员还可使用 [Projects 拖拽视图](https://github.com/users/Zealous-Speed/projects/1/views/1)。拖动卡片不会自动改写 Issue 标签。

| 首轮可并行任务 | 可以交付什么 | 解锁方向 |
| --- | --- | --- |
| [#1 复跑单图基线](https://github.com/Zealous-Speed/C-MET-PT/issues/1) | 环境配置、模板重复误差与回放容差 | 中间张量采集、同步与身份对照 |
| [#6 时序音频特征](https://github.com/Zealous-Speed/C-MET-PT/issues/6) | 带时间戳的特征与边界测试 | 训练样本配对 |
| [#13 复核 AU 评估](https://github.com/Zealous-Speed/C-MET-PT/issues/13) | 逐帧统计、已知对照与合成测试 | 形变解耦审计 |
| [#14 盘点数据](https://github.com/Zealous-Speed/C-MET-PT/issues/14) | 视听可用性、许可与说话人划分方案 | 真实视觉监督核验 |

## 研究里程碑

| 里程碑 | 需要回答的问题 |
| --- | --- |
| [M1 · 运动接口](https://github.com/Zealous-Speed/C-MET-PT/milestone/1) | 重新注入差分能否在预定容差内复现原生 EMC？ |
| [M2 · 动态控制与解耦](https://github.com/Zealous-Speed/C-MET-PT/milestone/2) | 改变表情时，发音、姿态和身份受多少影响？ |
| [M3 · 数据与对照](https://github.com/Zealous-Speed/C-MET-PT/milestone/3) | 在未见说话人上，动态 EMC 和直接回归各能做到什么？ |
| [M4 · 跨模态迁移](https://github.com/Zealous-Speed/C-MET-PT/milestone/4) | 同等输入与预算下，跨模态对齐有无增益，代价多大？ |

最终判断同时考虑情感一致性、唇音同步、身份保持、时序稳定性和运行成本。只有 EMC 伪标签时，实验能评估教师拟合程度，真实情绪跟随能力仍需独立证据。

## 复现与资料

- [研究起点和首个实验](docs/baseline.md)列出上游提交、关键接口、已有统计和回放步骤。请按各上游仓库说明在本地准备环境、权重与获准素材。
- [初始研究说明](temporal_cmet_pctalk_research/README.md)保留设计时的假设、[数据方案](temporal_cmet_pctalk_research/data_and_supervision.md)与[实验计划](temporal_cmet_pctalk_research/experiments.md)。开发顺序以当前任务依赖为准。
- [实验记录模板](docs/experiment-template.md)供各任务保存可复核的配置、证据和结论。只提交脱敏记录，不提交原始音视频、训练数据或权重。
- 看板脚本仅依赖 Python 标准库。离线检查可运行 `python -B -m unittest discover -s tests -v`。
