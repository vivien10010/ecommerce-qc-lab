# START HERE

如果你第一次打开这个项目，按下面顺序看。

## 1. 给 MT 的说明

```text
MT_DELIVERY.md
```

这是面向汇报和提交的中文说明，包含目标、设计思路、验证结果、边界和下一步计划。

## 2. 项目总览

```text
README.md
```

这是 GitHub 项目主页文档，包含架构、运行方法和 issue taxonomy。

## 3. 核心演示报告

```text
examples/output/qc-report.knowledge.md
examples/output/qc-report.knowledge-conflict.md
examples/output/qc-report.plan.md
examples/output/qc-report.plan-unavailable.md
examples/output/qc-report.md
examples/output/qc-report.price-error.md
examples/output/qc-report.multi-error.md
```

三个文件分别展示：

- 知识库通过；
- 知识库来源优先级冲突；
- 企划通过；
- 企划依赖缺失；
- 文章正常通过；
- 单一价格 blocker；
- 多个问题同时出现。

## 4. 一键自检

```powershell
cd D:\fengchen\ecommerce-qc-lab
python scripts\run_all_checks.py
```

执行后会输出全部检查结果，并生成：

```text
evals/validation-report.md
```

## 5. 安装 Skill

```text
skill/SKILL.md
```

当前机器已经通过 junction 安装到：

```text
C:\Users\admin\.codex\skills\ecommerce-qc
```

实际内容仍保存在 D 盘。
