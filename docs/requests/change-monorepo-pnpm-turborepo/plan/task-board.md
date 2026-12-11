# Task Board：pnpm + Turborepo 架构迁移

| ID | 任务 | 状态 | 依赖 | 验收映射 | product-content delta | 证据 |
|----|------|------|------|---------|----------------------|------|
| T1 | 建立 workspace 根配置骨架 | todo | — | AC-1、AC-9 | none | 待生成 |
| T2 | 站点应用迁入 `apps/web` | todo | T1 | AC-9、AC-10 | none | 待生成 |
| T3 | 抽出 `packages/content` 并重写包内 import | todo | T2 | AC-10 | none | 待生成 |
| T4 | 改写 web 侧全部跨包引用 | todo | T3 | AC-10 | none | 待生成 |
| T5 | 补齐各包 `package.json` / `tsconfig` / vitest 配置 | todo | T1-T4 | AC-2、AC-3 | none | 待生成 |
| T6 | lockfile 切换与依赖安装 | todo | T5 | AC-1、AC-4 | none | 待生成 |
| T7 | CI workflow 改写与部署契约测试适配 | todo | T6 | AC-7 | none | 待生成 |
| T8 | README 实现文档同步 | todo | T6 | AC-8 | none | 待生成 |
| T9 | 全量验证与清理复核 | todo | T6-T8 | AC-1..AC-10 | none | 待生成 |

## 阻塞与回流记录

| 日期 | 任务 | 类型 | 处理 | 结果 |
|------|------|------|------|------|
| — | — | — | — | — |
