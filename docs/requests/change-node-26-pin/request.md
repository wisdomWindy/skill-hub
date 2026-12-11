# 请求：Node 版本统一为 26

## 一、来源

| 项目 | 内容 |
|------|------|
| 类型 | direct-change |
| 用户原话 | 「把node版本统一为26」 |
| speed_profile | S1 local（版本 pin 对齐，横跨 6 个文件但均为配置/文档） |

## 二、目标

仓库内所有 Node 版本声明统一指向 26：本地版本文件、`engines`、CI、类型包、文档，并让 CI 的 Node 版本被契约测试锁定。

## 三、done signal

| # | 信号 | 观察 |
|---|------|------|
| D1 | `.node-version` 与 `.nvmrc` 内容为 `26` | 文件内容 |
| D2 | 根 `package.json` `engines.node` 为 `26.x` | 配置 |
| D3 | CI `node-version: 26` | workflow |
| D4 | `@types/node` 对齐 26 主线并锁定 | `apps/web/package.json` + lockfile |
| D5 | 契约测试断言 `node-version: 26`，删改即失败 | 测试 + 负向对照 |
| D6 | `pnpm install` / `test` / `typecheck` / `build`（9 页）在 Node 26 下全通过 | 命令 |
| D7 | README 与配置一致，全仓无残留的 Node 24 pin | 文本检查 |

## 四、范围

只改版本声明与文档：`.node-version`、`.nvmrc`、根 `package.json`（`engines`）、`apps/web/package.json`（`@types/node`）、`.github/workflows/deploy.yml`、`README.md`、部署契约测试（+1 断言）、`pnpm-lock.yaml`（依赖解析结果）。

不做：不改源码逻辑、不改 pnpm/turbo/vite 版本、不加 Node 版本矩阵、不改测试用例内容、不回滚 Web Storage 规避逻辑。
