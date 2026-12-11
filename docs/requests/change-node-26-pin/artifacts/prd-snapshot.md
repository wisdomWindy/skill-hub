# Source Snapshot：Node 版本统一为 26

## 一、Verbatim

| ID | 来源 | 原文 |
|----|------|------|
| SRC-1 | 用户指令 | 「把node版本统一为26」 |

## 二、allowlist

| 变更 | 授权 | 依据 |
|------|------|------|
| `.node-version` / `.nvmrc` → `26` | SRC-1 | 「统一为26」的直接对象 |
| 根 `engines.node` → `26.x` | SRC-1 | 同上；沿用仓库原有 `24.x` 的严格 pin 风格 |
| CI `node-version` → `26` | SRC-1 | 统一 CI 运行时 |
| `@types/node` → `^26.x` | SRC-1（source-derived） | 类型包主线跟随运行时主线，否则 Node 26 API 缺类型 |
| README Node 说明 | SRC-1（doc parity） | 文档与配置一致 |
| 契约测试 +1 断言 | source-derived | 与既有 `version: 11.28.5` 断言同手法，避免 CI 版本静默漂移 |

**产品可见 delta：none。**

## 三、已确认事实（code-fact）

| ID | 事实 |
|----|------|
| CF-1 | `.node-version` 与 `.nvmrc` 当前内容均为 `24`（CRLF 结尾） |
| CF-2 | 根 `package.json` `engines.node` 当前为 `>=24.0.0`（此前为避开本机 Node 26 告警而放宽） |
| CF-3 | CI `deploy.yml` 中 `node-version: 24` |
| CF-4 | `apps/web/package.json` 中 `@types/node: ^24.0.15` |
| CF-5 | 本机运行时为 `v26.13.1`；CI 的目标运行时将由本次变更为 26 |
| CF-6 | npm registry 上 `@types/node` 的 `latest` 为 `26.6.12`，存在 26 主线 |
| CF-7 | 部署契约测试已锁定 pnpm 版本（`version: 11.28.5`），但未锁定 Node 版本 |
| CF-8 | `apps/web/vite.config.ts` 的 Web Storage 规避按运行时能力检测，Node 26 下恒生效，无需随版本改动 |

## 四、source-derived 后果

| ID | 后果 |
|----|------|
| SD-1 | README「Node 24 or newer … pin 24」改为 26，且因 `engines` 收严为 `26.x`，措辞从「or newer」改为「is required」 |
| SD-2 | 契约测试新增 `expect(workflow).toContain('node-version: 26')` |
| SD-3 | `@types/node` 升级后需重跑 `pnpm install` 更新 lockfile，并验证 typecheck 未因新增/收紧类型而失败 |

## 五、技术选择

| ID | 选择 | 理由 |
|----|------|------|
| TA-1 | `engines.node` 用 `26.x` 而非 `>=26` | 与仓库原始 `24.x` 风格一致；「统一为26」表达的是单一版本而非下限 |
| TA-2 | `@types/node` 用 `^26.6.12` | 取当前 26 主线最新补丁，锁 major 便于后续小版本更新 |
| TA-3 | 不保留 `>=24` 兼容 | 统一版本即收严；Node 24 不再是受支持运行时 |
| TA-4 | 不新增 CI 版本矩阵 | 用户要求统一为单一版本，矩阵会重新引入多版本 |

## 六、missing-source

无。

## 七、out of scope

不加 Node 版本矩阵；不升级 pnpm/turbo/vite/typescript；不改业务代码；不删除 Web Storage 规避逻辑。
