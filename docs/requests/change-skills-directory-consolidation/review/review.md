# Review：暴露技能统一到根 `skills/`

- 评审对象：`spec/spec.md`、`design/architecture-design.md`、`plan/plan.md`、`verification/verification.md` 与实际 diff
- 方式：先读变更后代码与生成产物，再对照工件；不复用 verification 结论作为唯一证据

---

## 1. 独立复核

| 复核项 | 方式 | 结论 |
|--------|------|------|
| `scripts/generate-real-skill-data.mjs` | 直读全文 | 仅写 `skills/<name>/SKILL.yaml`；孤儿清理只删「无 `SKILL.md` 的同级 `SKILL.yaml`」；未使用 `rm -rf`；无未用 import |
| 4 条既有记录 | 直读 + 与备份 diff | 逐字段一致，仅 `installCommand` 与 `fullDesc` 来源路径随目录改名 |
| 3 条新记录 | 直读 | 字段结构与 spec 第 4 节一致；`category=other`、`tag=创作`；文案与各自 `description` 相符 |
| `load-skill-records.test.ts` | 直读 | 断言的 7 元 id 集合与 spec 4.3 完全一致；单层 glob；installCommand 前缀断言 |
| `load-skill-records.ts` / `site-config.ts` | 直读 | 仅路径常量变化，函数体逐字未变 |
| `turbo.json` | 直读 | 3 个任务 `inputs` 均含 `$TURBO_ROOT$/skills/**`，其余不变 |
| `README.md` | 直读 | 目录表、缓存说明、内容维护节与新结构一致；无 `_data` / `.agents/skills` |
| 反向来源审计 | 从 diff 反推 | 产品可见变化仅：条目 5→7、3 条新文案、installCommand 文案、1 条孤儿记录删除；全部有 SRC-3 / SD-1 授权 |

### 评审期发现并当轮修正

| ID | 分类 | 现象 | 处置 |
|----|------|------|------|
| R-1 | code-vs-spec | 生成器「未知目录回退文案」为 `${name}主控 skill`（沿旧模板无空格），spec 4.2 写的是 `<展示名> 主控 skill`（有空格） | 以 spec 为准修正文案；该分支对当前 7 个技能不可达，修正后 7 份产物哈希不变，已复跑 test / build 确认 |

## 2. Verdict 登记

| Verdict | 结果 | 依据 |
|---------|------|------|
| requirement consistency | **pass** | AC-1..AC-10 全部有证据；目录合同与记录合同逐项落地 |
| source grounding | **pass** | 产品可见变化全部可追溯到 SRC-3 / SD-1；无未授权文案 |
| business logic correctness | **pass** | 内容层函数与归一逻辑零改动；仅路径常量与测试断言变化 |
| syntax / type correctness | **pass** | `pnpm typecheck` 两包通过 |
| runtime safety | **pass** | 9 页静态产出；详情页渲染出 `本地路径：skills/<name>` 与来源路径 |
| code organization | **pass** | 生成器为唯一写点；映射表单点扩展；数据读取仍集中在 `@skill-hub/content` |
| maintainability | **pass** | 6 个分散 resolve 函数收敛为 1 张表 + 1 个回退；无新增抽象层 |
| technical debt control | **pass** | `_data`、`.agents/skills`、5 条旧记录均已清理；无孤儿元数据 |
| pattern fit | **pass** | Level 0 direct code + 单表数据驱动；未引入 registry / 配置外置 / 空 build |
| destructive operation safety | **pass** | 7 个技能全程 `git mv` / 移动而非删除；删除前完成分目录备份；生成器写入范围经 173 文件哈希验证 |
| evidence coverage | **pass** | 目录、记录、逐字段 diff、幂等、缓存失效、渲染产物、测试与类型检查多维覆盖 |
| doc-implementation parity | **pass** | README 与脚本一致；`PRD.md` 偏差已登记为已知例外 |
| human review readiness | **pass** | diff 可逐项映射到 IN 条目；无 debug code / 临时名 / 宽泛格式化 |
| functional programming | **pass** | 生成器为确定性纯转换 + 单一写副作用；内容层仍为纯函数 |
| self-healing loop assessment | **pass** | 2 次迭代（执行 1 + 评审 1），0 未闭环 blocker，未触上限 |

`api contract` / `styling` / `page-design`：**n/a**（无后端、无样式与页面结构改动）。

## 3. Blocking issues

无。

## 4. Non-blocking issues

| ID | 问题 | 建议 |
|----|------|------|
| N-1 | 生成器对 `skills/` 调用两次 `readdirSync`（列技能 + 清孤儿） | 可合并为一次遍历；当前规模无影响 |
| N-2 | 根 `package.json` 未提供 `generate:skills` 脚本别名，README 要求手敲 `node scripts/...` | 后续可加别名（见 F-1） |
| N-3 | 生成器无自动化测试覆盖，文案漂移目前依赖人工 diff | 见 F-4 |

## 5. Accepted risks

| ID | 风险 | 接受理由 | 触发条件 |
|----|------|---------|---------|
| R-1 | `.agents/skills/` 消失后，仓库内 agent 无法自动发现 `frontend-agent-framework` 等技能 | 用户明确要求「不需要放在 `.agents` 目录中」 | 若需恢复：`.agents/skills` 指向 `../skills` 的目录链接 |
| R-2 | 同一目录混放人写（`SKILL.md`）与生成（`SKILL.yaml`） | 用户选择的 A 结构；以生成器写入边界 + README 标注 + 哈希验证隔离 | 若误手改 `SKILL.yaml`，下次生成会覆盖 |
| R-3 | 生成的 `SKILL.yaml` 入库 | 站点构建需要它作为静态输入；与迁移前一致 | — |
| R-4 | `PRD.md` 仍写 `_data/` | 冻结需求快照，既有偏差另行处理 | 见 F-3 |
| R-5 | `skills/skill-generator/SKILL.md` 正文仍建议 `.agents/skills/` | 那是该 skill 对使用者仓库的建议路径，非本仓库实现引用 | 若该 skill 需要适配新约定，单独改技能 |

## 6. Follow-up items

| ID | 事项 |
|----|------|
| F-1 | 根 `package.json` 增加 `"generate:skills": "node scripts/generate-real-skill-data.mjs"`，README 改用该命令 |
| F-2 | 若 agent 本地技能发现仍需要，评估 `.agents/skills` → `../skills` 目录链接 |
| F-3 | `PRD.md` 与实现的既有偏差（管理后台、`_data` 路径）统一对齐 |
| F-4 | 为生成器补一个契约测试（幂等 + 7 条记录 id 集合 + 文案来源），把人工 diff 变成自动门禁 |

## 7. 结论

**Review 通过，无 blocking issue。** 目标达成：`skills/` 成为唯一暴露技能目录（内容 + 生成元数据同处），`_data/` 与 `.agents/skills/` 消失，站点按 7 个技能重新生成，既有 4 条文案零漂移，构建产出 9 页且安装路径已更新。

进入 complete。
