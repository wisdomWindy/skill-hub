# Plan：CI 增加 `pnpm test` 门禁

| ID | 任务 | 依赖 | 验收 |
|----|------|------|------|
| T1 | `deploy.yml` 插入 `Run tests` 步骤 | — | AC-1、AC-3 |
| T2 | 契约测试追加 2 条断言 | T1 | AC-2 |
| T3 | README 部署章节补充 | T1 | AC-6 |
| T4 | 验证（YAML 解析 + CI 顺序实跑 + typecheck） | T1-T3 | AC-1..AC-6 |

---

## T1

在 `Install dependencies` 之后、`Build static site` 之前插入：

```yaml
      - name: Run tests
        run: pnpm test
```

只此一处改动，其余行保持原样。

```mermaid
flowchart LR
  A[开始] --> B[定位 install 步骤之后]
  B --> C[插入 Run tests]
  C --> D{YAML 可解析且顺序正确?}
  D -->|否| C
  D -->|是| E[成功出口]
```

## T2

在既有断言末尾追加顺序断言；不改旧断言。

```mermaid
flowchart LR
  A[开始] --> B[断言含 run: pnpm test]
  B --> C[断言 test 早于 build]
  C --> D{旧断言全保留?}
  D -->|否| B
  D -->|是| E[成功出口]
```

## T3

README 部署章节补一句：CI 在构建前执行 `pnpm test`，失败则不部署。

```mermaid
flowchart LR
  A[开始] --> B[编辑部署章节]
  B --> C{与 workflow 一致?}
  C -->|否| B
  C -->|是| D[成功出口]
```

## T4

顺序：`node` 解析 `deploy.yml` 校验 → `pnpm test` → 模拟 CI（`pnpm install --frozen-lockfile` → `pnpm test` → `BASE_PATH=/skill-hub/ pnpm build`）→ `pnpm typecheck` → 页数 9。

```mermaid
flowchart LR
  A[开始] --> B[YAML 解析校验]
  B --> C[pnpm test]
  C --> D[模拟 CI 顺序]
  D --> E[typecheck + 页数]
  E --> F{AC 全过?}
  F -->|否| G[回流 T1-T3] --> B
  F -->|是| H[写 verification / review]
```

## 回滚

删除该步骤与 2 条断言即恢复；无数据面变更。
