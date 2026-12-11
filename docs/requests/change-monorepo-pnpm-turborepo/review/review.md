# Review：pnpm + Turborepo 架构迁移

- 评审对象：`spec/spec.md`、`design/architecture-design.md`、`plan/plan.md`、`verification/verification.md` 与实际 diff
- 评审方式：先读变更后代码（含 import 块、配置、测试），再对照工件；不把 verification 结论当作唯一证据

---

## 1. 独立复核记录

| 复核项 | 方式 | 结论 |
|--------|------|------|
| `packages/content/src/skills/load-skill-records.ts` | 直读 | glob 为 `../../../../_data/real-skills/**/SKILL.yaml`，层级正确；`parse` 与排序逻辑逐字未变 |
| `packages/content/src/config/site-config.ts` | 直读 | `?raw` 路径 4 级上溯正确；`loadSiteConfig` 实现未变 |
| `packages/content/src/index.ts` | 直读 | 13 个类型 + 4 个函数显式导出，无 `export *`，与 spec 4.5 一致 |
| `apps/web/src/features/skills/queries/skill-queries.ts` | 直读 | 四行旧 import 合并为 barrel 导入，被导入符号集合与原文件一致（`loadSkillRecords` / `toSkillDetail` / `toSkillSummary` + 5 个类型 + 1 个 DTO 类型） |
| `apps/web/src/views/SkillsView.vue` | 直读 | 仅 import 行变化，`<script setup>` 逻辑未动 |
| `apps/web/src/test/static-delivery-workflow.test.ts` | 直读 | 路径解析改为向上查找，不依赖 cwd；断言覆盖 spec 5.6 七组 |
| `.github/workflows/deploy.yml` | 直读 | 与 spec 5.6 逐条一致，无 `npm ci` 残留 |
| `turbo.json` | 直读 | 5 任务；`build` 带 `env:[BASE_PATH]`；三个任务共享跨包 `inputs` |
| 反向来源审计 | 从 diff 反推 | 无新增字段 / 文案 / 控件 / 交互 / 状态 / 校验 / 路由 / API 语义；全部技术 hunk 为 `product-content delta: none` |

## 2. Verdict 登记

| Verdict | 结果 | 依据 |
|---------|------|------|
| requirement consistency | **pass** | AC-1..AC-10 全部有验证证据；与 `request.md` goal contract 一致 |
| source grounding | **pass** | 反向审计无未授权产品内容；`_data` 留根有 `PRD.md` FR4.1/FR4.2 与 `README.md` 支撑 |
| business logic correctness | **pass** | 业务逻辑零改动（仅 import 行）；内容层 3 个模块实现逐字未变 |
| syntax / type correctness | **pass** | 两包 `tsc` / `vue-tsc` 通过 |
| runtime safety | **pass** | 构建产物 7 页可静态产出，资源前缀在两种 base 下均正确 |
| code organization | **pass** | 包边界清晰：`web → content → _data` 单向，无反向依赖、无 alias 跨包 |
| maintainability | **pass** | 无新增抽象层；`index.ts` 显式导出口；配置集中且可审阅 |
| technical debt control | **pass** | 无 `package-lock.json` / 根 `src` / 旧 tsbuildinfo 残留；无死声明（已删 `*.yaml?raw`） |
| pattern fit | **pass** | Level 2 → Level 0 direct code 决策已记录；未引入 manager / factory / 空 build 任务 |
| frontend architecture quality | **pass** | ownership map / 依赖矩阵 / complexity budget / migration cleanup 均落地 |
| destructive operation safety | **pass** | 删除项均为可重建产物（`node_modules`、`dist`、lockfile、tsbuildinfo）；文件移动用 `git mv`；缓存探针与源文件均按字节还原 |
| evidence coverage | **pass** | 迁移前基线（7 文件 / 19 用例 / 3 失败 / 7 页 / 10 文件）与迁移后对比齐全 |
| doc-implementation parity | **pass** | README 命令与脚本一一对应；无 `npm` 独立命令残留 |
| human review readiness | **pass** | diff 范围可逐 hunk 映射到 IN 条目；无 debug code / 临时名 / 宽泛格式化 |
| api contract | n/a | 本请求无后端接口 |
| styling | n/a | 无样式改动 |
| functional programming | **pass** | 内容层仍为纯函数；无新增副作用边界 |
| self-healing loop assessment | **pass** | 2 轮迭代，4 个缺陷全部闭环，未触上限 |

## 3. Blocking issues

无。

## 4. Non-blocking issues

| ID | 问题 | 建议 |
|----|------|------|
| N-1 | `SkillsView.vue` / `SkillsView.vue` 同文件对 `@skill-hub/content` 分成 value import 与 type import 两条语句 | 可合并为一条带 `type` 修饰符的 import；不影响正确性，且与文件既有分组风格一致，故不阻塞 |
| N-2 | `apps/web/src/env.d.ts` 的 `declare module '*.vue'` 在 `vue-tsc` 下并非必需 | 保留以兼容既有工具链，删除属于无关改动 |
| N-3 | `_data/skills/` 为空目录且无消费方 | 属既有状态，未在本次范围内清理 |

## 5. Accepted risks

| ID | 风险 | 接受理由 | 回滚 / 触发条件 |
|----|------|---------|----------------|
| R-1 | `packages/content` 非自足：读取 `../../../../_data/**` | 换取 `PRD.md` 与 `README.md` 内容路径不变（ADR-3）；已用 `inputs` 保证缓存正确 | 若内容数据增长或需被其他应用消费，迁移到包内 |
| R-2 | turbo `inputs` 需随新增包维护 | 不引入泛化抽象（ADR-2）；当前仅 2 包 | 新增包时同步扩展 `inputs` |
| R-3 | `apps/web/vite.config.ts` 含 Node Web Storage 遮蔽的条件化规避 | 否则 Node 26 下 `window.localStorage` 恒为 undefined，3 个既有用例无法运行；已用运行时能力检测而非版本号，Node 24 不传该参数 | 当 Node 不再定义不可用的 `localStorage` 全局，或 vitest 自行修正 global 覆盖策略时移除 |
| R-4 | CI 未在本地实际执行（无 GitHub Actions 运行时） | 以契约测试 + 逐条断言替代 | 首次 push 到 `main` 时观察一次真实部署 |
| R-5 | 未做产物逐字节 diff | 基线产物按计划在 T6 删除；改以页数、文件数、逐页体积与内容测试比对 | 如需更强保证，可在 CI 中保留基线产物 artifact |

## 6. Follow-up items

| ID | 事项 |
|----|------|
| F-1 | 考虑在 CI 中增加 `pnpm test` / `pnpm typecheck` 步骤（当前 CI 仅 build，与迁移前一致） |
| F-2 | 清理 `_data/skills/` 空目录或补齐其用途说明 |
| F-3 | `PRD.md` 与实现的既有偏差（管理后台、`_data/skills/` vs `_data/real-skills/`）建议单独开需求对齐，本次未处理 |
| F-4 | 若后续新增 workspace 包，同步扩展 `turbo.json` 的跨包 `inputs` |

## 7. 结论

**Review 通过，无 blocking issue。** 迁移达成 goal contract：pnpm + Turborepo monorepo、`apps/web` + `packages/content` 包边界、站点行为与部署产物等价，且测试基线从「3 个失败」改善为「19/19 通过」。

进入 complete。
