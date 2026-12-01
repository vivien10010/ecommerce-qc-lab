# MT 提交说明

> 版本：v0.2.0 · 定位：三层电商内容生产 QC + 根因追踪版
> 数据边界：公开仓库仅包含合成数据，不包含任何客户原始资料。

## 1. 一句话结论

这个版本交付的是一个可运行的电商内容生产 QC 系统：它把知识库、企划和文章分别作为受检产物，把文章中的关键内容抽取成结构化声明，再用规则引擎对照确认知识库，输出带证据、严重等级、根因和修复建议的质量报告。

## 2. 我为什么这么做

现有 QC 的主要问题不是没有流程，而是：

1. 最终产物标准不清晰；
2. 约束落在流程上，而不是结果上；
3. 输出多为自然语言，难以复盘和回归；
4. 文章错误没有反向定位到知识库、企划或资产库。

因此本版本的核心不是写一个更大的 prompt，而是把结果标准、数据契约和判断规则工程化。

## 3. 核心设计

```text
Knowledge base
Plan
Generated article
        ↓
LLM claim / asset extraction
        ↓
Structured review bundle
        ↓
Deterministic QC engine
        ↓
JSON + Markdown QC report
```

关键原则：LLM 不直接裁定事实真假。

LLM 负责把文章中的价格、规格、承诺、链接、图片、章节和方法使用情况抽取成结构化对象；真假、版本、适用范围和资产归属由规则引擎判断。

## 4. 三层 review mode

| Mode | 检查内容 |
|---|---|
| `knowledge` | 重复事实、同范围冲突、来源优先级冲突、来源缺失、市场/币种范围不清、过期或未生效 |
| `plan` | 产品、SKU、市场、语言、必填事实、方法、链接、图片、官网可为空间 |
| `article` | 抽取声明、事实一致性、链接、图片、query、用户意图、章节、方法、owned page 重叠 |
| `cross_stage` | 三层联合审查和根因回溯 |

每个 issue 都包含：

```json
{
  "root_cause": {
    "primary_stage": "knowledge",
    "possible_stages": ["knowledge", "plan", "article"],
    "system_action": "Resolve the conflicting values and version the canonical fact."
  }
}
```

## 5. 新增的关键能力

| 能力 | 解决的问题 |
|---|---|
| 知识库独立 QC | 在生产前发现事实重复、冲突、过期、来源缺失 |
| 企划独立 QC | 在文章生成前发现产品、市场、事实、方法或资产不可用 |
| 来源优先级仲裁 | 客户确认信息优先于官网旧页面或模型推理 |
| 事实版本 / 有效期 | 避免旧价格、旧政策、过期承诺继续进入内容 |
| 根因追踪 | 不只说明文章哪里错，还定位应修复的生产资产 |
| 24 case 回归 | 每条规则都有可重复测试 |

## 6. 当前验证结果

公开合成基准集包含 33 个 case：3 个 clean control 和 30 类错误场景，覆盖全部 30 个 issue code。

```text
Cases: 33
Exact: 33
Partial: 0
Missed: 0

Precision: 1.000
Recall: 1.000
F1: 1.000
```

完整验证记录：

```text
evals/validation-report.md
```

当前全量自检包含 14 项：

1. Python 编译检查；
2. 生成 knowledge report；
3. 生成 knowledge-conflict report；
4. 生成 plan report；
5. 生成 plan-unavailable report；
6. 生成 article clean report；
7. 生成 price-error report；
8. 生成 multi-issue report；
9. 33 case 回归测试；
10. JSON Schema 校验；
11. article bundle / report 契约校验；
12. knowledge bundle / report 契约校验；
13. plan bundle / report 契约校验；
14. 公开数据安全扫描。

## 7. 演示文件

优先看五个输出：

```text
examples/output/qc-report.knowledge.md
examples/output/qc-report.knowledge-conflict.md
examples/output/qc-report.plan.md
examples/output/qc-report.plan-unavailable.md
examples/output/qc-report.md
examples/output/qc-report.price-error.md
examples/output/qc-report.multi-error.md
```

其中 `qc-report.multi-error.md` 会同时展示：

- 价格 blocker；
- 竞品链接 blocker；
- 错商品图片 high；
- query 偏差 high；
- 每个 issue 的根因和系统修复动作。

## 8. 当前边界

这个版本是可公开、可安装、可测试的三层 QC 基线，但还没有接入真实生产环境。

尚未完成：

1. 真实客户历史 QC 数据的私有 Golden Set；
2. 真实项目 shadow run；
3. live URL 检查；
4. 生产工作流自动拦截；
5. 人工 reviewer 一致性统计；
6. 图片视觉相似度检查。

## 9. 下一步计划

| 阶段 | 动作 | 验收标准 |
|---|---|---|
| 1. 私有 Golden Set | 抽取真实项目事实、企划、文章和历史 QC 意见 | 每条问题有人工标准答案 |
| 2. Shadow run | 旁路运行，不影响生产 | 与人工 / 客户历史 QC 对比 |
| 3. 辅助人工 | 报告进入审核台 | 人工确认 blocker/high 是否有效 |
| 4. 选择性拦截 | 只自动化高置信规则 | blocker recall 稳定接近 100% |

## 10. 汇报口径

> 我把电商类 QC 拆成知识库、企划、文章三层结果标准，并实现了独立 review mode、来源优先级、事实有效期和根因追踪。系统不直接让模型判断真假，而是让模型抽取结构化声明，再由规则引擎核对确认知识库、链接、图片、企划和方法约束。当前公开合成基准有 33 个 case，覆盖全部 30 个 issue code，precision、recall 和 F1 都是 1.0。下一步我会用真实项目材料做私有 Golden Set 和 shadow run，验证它在历史 QC 场景中的表现。
