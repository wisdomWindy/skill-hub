# Plan：Node 版本统一为 26

| ID | 任务 | 依赖 | 验收 |
|----|------|------|------|
| T1 | 版本文件与 `engines` | — | AC-1、AC-2 |
| T2 | CI `node-version` | — | AC-3 |
| T3 | `@types/node` 对齐 + lockfile | T1 | AC-4 |
| T4 | 契约断言 | T2 | AC-5 |
| T5 | README | T1、T2 | AC-7 |
| T6 | 验证（含负向对照） | T1-T5 | AC-1..AC-7 |

---

## T1 版本文件与 engines

`.node-version`、`.nvmrc` 写 `26`（保留 CRLF）；根 `package.json` `engines.node` 改 `26.x`。

```mermaid
flowchart LR
  A[开始] --> B[改 .node-version]
  B --> C[改 .nvmrc]
  C --> D[改 engines.node=26.x]
  D --> E{JSON/文件内容正确?}
  E -->|否| D
  E -->|是| F[成功出口]
```

## T2 CI

`deploy.yml` 中 `node-version: 24` → `26`；其余步骤与参数不动。

```mermaid
flowchart LR
  A[开始] --> B[改 node-version]
  B --> C{YAML 可解析且其余步骤不变?}
  C -->|否| B
  C -->|是| D[成功出口]
```

## T3 类型包与 lockfile

`apps/web/package.json` `@types/node` → `^26.6.12`，运行 `pnpm install` 更新 lockfile。

```mermaid
flowchart TD
  A[开始] --> B[改 @types/node]
  B --> C[pnpm install]
  C --> D{install 成功且 lockfile 更新?}
  D -->|否| E[回退类型包并记录] --> F[失败出口]
  D -->|是| G[pnpm typecheck]
  G --> H{类型通过?}
  H -->|否| E
  H -->|是| I[成功出口]
```

## T4 契约断言

追加 `expect(workflow).toContain('node-version: 26')`；既有断言全部保留。

```mermaid
flowchart LR
  A[开始] --> B[追加断言]
  B --> C{旧断言未改?}
  C -->|否| B
  C -->|是| D[成功出口]
```

## T5 README

「Node 24 or newer is required; `.nvmrc` and `.node-version` pin 24.」→ Node 26 表述。

```mermaid
flowchart LR
  A[开始] --> B[改说明句]
  B --> C{与配置一致?}
  C -->|否| B
  C -->|是| D[成功出口]
```

## T6 验证

顺序：`node -v` → `pnpm install --frozen-lockfile` → `pnpm test` → 负向对照（把 CI 改回 24 看失败）→ `pnpm typecheck` → `pnpm build`（9 页）→ 残留搜索（配置中文档外的 `24`）→ `git status` 范围复核。

```mermaid
flowchart LR
  A[开始] --> B[install --frozen-lockfile]
  B --> C[test]
  C --> D[负向对照]
  D --> E[typecheck + build]
  E --> F[残留与范围复核]
  F --> G{AC 全过?}
  G -->|否| H[回流 T1-T5] --> B
  G -->|是| I[写 verification / review]
```

## 回滚

把 7 处版本字面量改回 24 / `>=24.0.0` / `^24.0.15` 并 `pnpm install`，删除新断言即可。
