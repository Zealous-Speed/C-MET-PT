# C-MET-PT · 语音驱动的动态情感人脸生成

[**自动拉式看板**](https://github.com/Zealous-Speed/C-MET-PT/issues/19)　·　[GitHub Projects](https://github.com/users/Zealous-Speed/projects/1/views/1)　·　[任务依赖图](docs/roadmap.md)　·　[里程碑](https://github.com/Zealous-Speed/C-MET-PT/milestones)　·　[三人协作规则](CONTRIBUTING.md)　·　[实验依据](docs/baseline.md)

给定**一张人像和一段语音**，让生成视频中的人物保持身份和口型同步，同时让表情随这段语音的情绪变化。我们要检验的是，直接学习音频到面部运动的跨模态映射，能否比预测情感权重或普通时序回归更好地还原情感变化。

**当前阶段**　已复现上游推理并定位候选情感形变。下一步验证差分回放、动态曲线和运动解耦。仓库目前包含研究设计、实验依据与协作工具，Temporal C-MET 的训练和端到端推理待实现。

## 技术路线

[![单图提供模板，语音并行驱动 LAC 和 Temporal C-MET，融合后由 LivePortrait 渲染。视觉目标仅用于训练。](docs/figures/pipeline.png)](docs/figures/pipeline.svg)

[查看高清 PNG](docs/figures/pipeline.png)　·　[下载或编辑 SVG](docs/figures/pipeline.svg)　·　[设计细节](temporal_cmet_pctalk_research/technical_pipeline.md)

1. **保持口型同步。** [PC-Talk](https://github.com/BQ-Wang0511/PC-Talk) 从图片建立运动模板，LAC 根据语音替换六个唇部关键点的表情分量。
2. **预测情感运动。** 冻结 emotion2vec，将语音特征对齐至视频时间轴。拟改造 [C-MET](https://github.com/ChanHyeok-Choi/C-MET)，让它从局部语音上下文预测逐帧形变。候选输出为 `[T, 21, 3]`，维度与尺度待实测。
3. **融合并渲染。** 在 LAC 处理后的模板上按帧尺度叠加情感形变，再交给 LivePortrait。训练可使用 EMC 的情感与中性预测差分作为伪标签。推理时无需参考视频或额外情感音频。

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
