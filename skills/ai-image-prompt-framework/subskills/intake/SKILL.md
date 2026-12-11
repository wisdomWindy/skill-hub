---
name: ai-image-prompt-framework-intake
description: Intake subskill of the AI image prompt framework. Use when the request is vague, mode is ambiguous, or key fields are missing. Normalizes the brief, decides text-to-image vs image-to-image with evidence, and produces a decision card.
---

# Intake Subskill

## 触发场景

- 主 skill 判定信息不足，或文生图/图生图存在歧义。
- 用户只说"给我画张好看的图""帮我写个提示词"。
- 用户给了图但没说要不要保留原图。
- 一次请求里混了多个主体或多张图。

## 必要输入

- 用户原话（保留原句，用于提取关键词）。
- 是否附带图片、图片数量。
- 目标模型（若已指定）。

## 执行步骤

1. **提取已知字段**：`goal / subject / mode / model / ratio / text_in_image / constraints`。
2. **判定模式**，按主 skill 的判定表，输出"依据"。
3. **只问会改变结果的问题**，最多 3 个，按优先级：
   1. 画什么（主体）——永远必问。
   2. 要不要保留原图（当有图且意图不明）。
   3. 画幅 / 用途（影响构图与比例）。
4. **给默认值并标注为假设**：画幅按用途推断；模型给通用写法。
5. **拆分多主体请求**：一张图一个主体；超过 2 个主体时明确拆单，并说明原因。

## 输出格式

```markdown
## 判定卡
- 模式：<t2i | i2i-edit | i2i-reference | i2i-series>
- 依据：<用户原话摘录 + 是否有图>
- 主体档位：<portrait | product | poster | ...>
- 假设：<画幅 / 模型 / 用途的默认值>

## 待确认（≤3 条）
1. <问题> —— 默认按 <假设> 处理，如需修改请说明。

## 下一步
路由到：<t2i-composer | i2i-composer>（+ text-layout）
```

## 验收标准

- 模式判定附了依据，不是凭空断言。
- 问题不超过 3 个，且每个都会实质改变提示词。
- 所有默认值都显式标注为假设。
- 多主体请求已拆分或已说明为何不拆。

## 安全边界

- 不猜测用户没提供的主体细节并当成事实；只能给"可替换的占位"。
- 不因为"想快点出结果"而跳过主体确认——主体错了整条提示词作废。
- 不把用户的参考图擅自升级为"必须完全一致"，也不擅自降级为"随便参考"。
