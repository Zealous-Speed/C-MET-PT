# 研究任务依赖图

编号对应 GitHub Issue。箭头从前置任务指向后续任务。**所有进入同一节点的箭头都要满足**。任务序号和里程碑只用来定位，不规定串行顺序。

```mermaid
flowchart TD
    A["#1 固定基线"] --> B["#2 采集形变"]
    B --> C["#3 回放验证"]
    C --> D["#4 手工动态曲线"]
    D --> E["#5 解耦审计"]
    M["#13 AU 复算"] --> E
    A --> O["#15 同步与身份对照"] --> E
    N["#14 数据盘点"] --> P["#16 真实监督核验"]
    B --> P
    F["#6 时序音频特征"] --> G["#7 配对与划分"]
    P --> G
    E --> G
    G --> H["#8 动态 EMC"]
    G --> I["#9 直接回归"]
    H --> J["#10 Temporal C-MET"]
    I --> J
    H --> Q["#17 评价协议复核"]
    I --> Q
    J --> K["#11 端到端推理"]
    K --> R["#18 独立复现"]
    Q --> L["#12 消融与结论"]
    K --> L
    R --> L
    classDef start fill:#d3f6eb,stroke:#12876a,color:#11342f
    classDef gate fill:#fff1d6,stroke:#c58527,color:#5e3900
    class A,M,N,F start
    class E,G,L gate
```

## 任务索引

| 任务 | 直接前置 | 主要交付物 |
| --- | --- | --- |
| [#1 复跑单图基线并测量重复误差](https://github.com/Zealous-Speed/C-MET-PT/issues/1) | 无 | 基线配置与重复误差表 |
| [#6 提取带时间戳的 emotion2vec 特征](https://github.com/Zealous-Speed/C-MET-PT/issues/6) | 无 | 特征提取脚本、数据字典和对齐测试 |
| [#13 复核 AU 评估脚本与逐帧统计](https://github.com/Zealous-Speed/C-MET-PT/issues/13) | 无 | 评估脚本、合成测试和 AU 复算表 |
| [#14 盘点视听数据与使用权限，制定划分规则](https://github.com/Zealous-Speed/C-MET-PT/issues/14) | 无 | 数据可用性清单及划分方案 |
| [#2 采集 LAC 模板与 EMC 的逐帧差分](https://github.com/Zealous-Speed/C-MET-PT/issues/2) | #1 | 采集脚本、张量清单和汇总统计 |
| [#15 建立唇音同步与身份保持对照](https://github.com/Zealous-Speed/C-MET-PT/issues/15) | #1 | 同步与身份评估脚本、控制组结果和界限 |
| [#3 回放情感形变并核对原生 EMC 输出](https://github.com/Zealous-Speed/C-MET-PT/issues/3) | #2 | 回放测试、误差表和接口判定 |
| [#16 验证真实运动提取或记录独立监督缺口](https://github.com/Zealous-Speed/C-MET-PT/issues/16) | #14、#2 | 监督可用性决策，附样本核验或缺口报告 |
| [#4 在同一视频内验证手工动态情感曲线](https://github.com/Zealous-Speed/C-MET-PT/issues/4) | #3 | 曲线配置、时序图和连续性检查 |
| [#5 审计发音与姿态干扰，决定监督目标](https://github.com/Zealous-Speed/C-MET-PT/issues/5) | #4、#13、#15 | 形变审计报告及可用区域决策 |
| [#7 构建配对样本并隔离评估说话人](https://github.com/Zealous-Speed/C-MET-PT/issues/7) | #5、#6、#16 | 数据构建脚本、划分规则和质量报告 |
| [#8 建立音频预测权重的动态 EMC 基线](https://github.com/Zealous-Speed/C-MET-PT/issues/8) | #7 | 权重预测基线配置、命令和结果 |
| [#9 建立直接回归基线并锁定比较协议](https://github.com/Zealous-Speed/C-MET-PT/issues/9) | #7 | 回归模型配置、基线表和评价协议 |
| [#10 训练仅依赖驱动音频预测形变的 Temporal C-MET](https://github.com/Zealous-Speed/C-MET-PT/issues/10) | #8、#9 | 模型实现、训练配置、收敛曲线和音频独立推理测试 |
| [#17 复核跨模态消融的公平性与统计口径](https://github.com/Zealous-Speed/C-MET-PT/issues/17) | #8、#9 | 对照协议复核记录和空白结果表 |
| [#11 接入 PC-Talk 并验证单图单音频推理](https://github.com/Zealous-Speed/C-MET-PT/issues/11) | #10 | 推理入口、可复现配置和回归测试 |
| [#18 独立复现端到端推理并整理交付清单](https://github.com/Zealous-Speed/C-MET-PT/issues/18) | #11 | 复现记录和脱敏交付清单 |
| [#12 完成消融并判定研究假设](https://github.com/Zealous-Speed/C-MET-PT/issues/12) | #11、#17、#18 | 消融表、证据索引和研究结论 |

## 结果如何影响下一步

- **#3 回放失败**　定位尺度、索引、坐标或重复叠加问题。修复并复测后再开始 #4。
- **#5 形变不合格**　先改变区域或监督目标，建立修正卡并为 #7 添加前置。单有一份失败报告不能解除训练阻塞。
- **#16 缺少真实视听数据**　允许记录缺口后继续教师拟合实验。在 #7 和 #12 中保留限制，不能把拟合 EMC 的结果解释成真实情绪跟随。
- **#12 没有观察到增益**　如实报告不支持或证据不足。负结果满足实验协议和复核要求时可以结项。

本页记录初始实验设计。新增或调整依赖时同步维护 GitHub 任务关系和卡片正文，实时状态见[拉式看板](https://github.com/Zealous-Speed/C-MET-PT/issues/19)。
