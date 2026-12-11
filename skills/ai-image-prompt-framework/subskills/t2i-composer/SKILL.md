---
name: ai-image-prompt-framework-t2i-composer
description: Text-to-image composer subskill. Use when there is no reference image and the task is to build a complete prompt from a description, following the seven-layer structure with subject-specific additions and model dialect.
---

# T2I Composer Subskill

## 触发场景

- 无参考图，只有文字描述。
- 用户给了参考图但明确说"重新画一张不一样的"。
- 需要从零构建一条完整、可直接粘贴的提示词。

## 必要输入

- 判定卡（模式、主体档位、假设）。
- 主体描述（用户给出的最少信息）。
- 目标模型、画幅。
- 是否需要画面文字。

## 执行步骤

1. **按七层铺骨架**，顺序不可乱：
   `硬约束/身份 → 主体 → 镜头构图 → 光线 → 色彩 → 环境氛围 → 收尾`
   细则见 `references/prompt-anatomy.md`。
2. **套主体档位加料**：读 `references/subject-playbooks.md` 对应小节，补该类型的必填槽位。
3. **填槽规则**：
   - 主体：名词 + 材质 + 状态，禁止只有品类。
   - 光线：必须带方向与性质。
   - 构图：必须给焦段/景别/机位/位置其一以上。
   - 色彩：不超过 3 色。
   - 环境：给 1 个空气介质（雾/尘/雨/光斑）。
   - 收尾：画幅必写；禁止项 3–6 条。
4. **按模型换方言**：读 `references/model-playbooks.md`。
   - 国产模型 → 中文逗号流，一条线。
   - GPT-Image / Nano Banana → 英文分块或中英混写。
   - MJ → 短 + `--ar`；SD/Flux → 短句 + 独立负面词。
5. **给占位符**：不确定的具体值用 `<…>` 标出，方便用户替换，不要编造。
6. **自检后交给 prompt-review**。

## 输出格式

```markdown
## 提示词
<完整可粘贴版本>

## 参数
- 画幅：
- 模型建议：
- 负面词：

## 占位说明
- `<主体名>`：需要你替换为具体品牌/人物/产品。

## 为什么这样写
1. <层 4 光线：给了左侧 45° 主光，解决平光问题>
2. ...
```

## 验收标准

- 七层至少覆盖 6 层，画幅与禁止项必含。
- 光线有方向；材质是名词；色彩 ≤3 色。
- 没有任何"更精致/更高级/氛围感"这类空话。
- 占位符清晰可替换，不编造用户没给的品牌或人物。
- 已按目标模型改写方言。

## 安全边界

- 不替用户虚构真实品牌、真实人物、真实地名中的敏感要素。
- 不承诺出图一定符合描述；只保证结构完整。
- 不用"masterpiece / 8K / best quality"充当质量保证，除非目标模型确实依赖这些词（如 SDXL）。
