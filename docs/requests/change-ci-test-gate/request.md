# 请求：CI 增加 `pnpm test` 门禁

## 一、来源

| 项目 | 内容 |
|------|------|
| 类型 | direct-change |
| 用户原话 | 「加 pnpm test」 |
| 上下文 | 上一请求的 review F-1：漂移门禁目前只在本地生效，CI 只跑 `pnpm build` |
| speed_profile | S1 local（单文件 CI 步骤 + 契约测试断言 + 一行文档） |

## 二、目标

GitHub Pages 部署流水线的 build job 在构建**之前**执行 `pnpm test`，使「技能记录与生成器漂移」在 CI 被拦截而不是只在本地被拦截。

## 三、done signal

| # | 信号 | 观察 |
|---|------|------|
| D1 | `deploy.yml` build job 含 `run: pnpm test` 步骤，且位于 `pnpm build` 之前 | 文件内容 |
| D2 | 部署契约测试锁定该步骤与顺序，删除即失败 | 契约测试 |
| D3 | `deploy.yml` 仍是合法 YAML，其余步骤不变 | 解析校验 |
| D4 | 本地按 CI 顺序实跑 `install --frozen-lockfile` → `test` → `build` 全通过 | 命令退出码 + 9 页产物 |
| D5 | README 部署章节与 workflow 一致 | 文本对照 |

## 四、范围

只改 `.github/workflows/deploy.yml`（+1 step）、`apps/web/src/test/static-delivery-workflow.test.ts`（+2 断言）、`README.md`（部署说明一句）。

不做：不加 typecheck 步骤、不加 lint、不改 turbo 任务、不改测试内容、不改依赖缓存策略。
