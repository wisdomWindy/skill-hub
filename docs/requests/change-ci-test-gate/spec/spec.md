# Spec：CI 增加 `pnpm test` 门禁（S1 compact）

- 请求：`change-ci-test-gate`｜产品可见 delta：**none**

## 1. 范围

| ID | 内容 |
|----|------|
| IN-1 | `.github/workflows/deploy.yml`：在 `Install dependencies` 与 `Build static site` 之间插入 `Run tests` 步骤，`run: pnpm test` |
| IN-2 | `apps/web/src/test/static-delivery-workflow.test.ts`：新增 2 条断言（含测试步骤；测试步骤早于构建步骤） |
| IN-3 | `README.md` 部署章节：说明 CI 先跑测试再构建 |

范围外：typecheck / lint 步骤、turbo 配置、测试用例内容、缓存与权限配置。

## 2. Source grounding

| 项 | 标签 | 引用 |
|----|------|------|
| 增加 `pnpm test` 步骤 | source-backed | SRC-1、SRC-2、SRC-3 |
| 位于 build 之前 | source-backed | SRC-3 |
| 契约断言 | source-derived | SD-1 |
| README 补充 | source-derived | SD-2 |

## 3. 行为合同

1. build job 步骤顺序必须为：Checkout → Setup pnpm → Setup Node → Install dependencies → **Run tests** → Build static site → Upload Pages artifact。
2. `Run tests` 步骤命令为 `pnpm test`，不设 `env`（`BASE_PATH` 只作用于构建）。
3. 其余步骤的名称、版本、`env`、`with` 参数逐字不变。
4. 测试失败（非 0 退出）时流水线在该步骤终止，**不会**产生部署（Pages artifact 未上传）。
5. `deploy.yml` 必须保持合法 YAML，`build` / `deploy` 两个 job 与 `permissions` / `concurrency` 不变。

## 4. 契约测试合同

`static-delivery-workflow.test.ts` 新增：

```ts
expect(workflow).toContain('run: pnpm test')
expect(workflow.indexOf('run: pnpm test')).toBeLessThan(workflow.indexOf('run: pnpm build'))
```

既有断言全部保留（`contents: read`、`pages: write`、`id-token: write`、`pnpm/action-setup@v4`、`version: 11.28.5`、`cache: pnpm`、`pnpm install --frozen-lockfile`、`BASE_PATH`、`upload-pages-artifact@v3`、`path: ./apps/web/dist`、`deploy-pages@v4`、`environment: github-pages`、不含 `npm ci` / `peaceiris` / `publish_branch`）。

## 5. 验收标准

| AC | 标准 |
|----|------|
| AC-1 | `deploy.yml` 含 `Run tests` 步骤且 `run: pnpm test`，位置早于 `run: pnpm build` |
| AC-2 | `pnpm test` 通过（8 文件 / 27 用例），含新增断言 |
| AC-3 | `deploy.yml` 可被 YAML 解析；job / 权限 / 并发 / 其余步骤未变 |
| AC-4 | 本地按 CI 顺序实跑：`pnpm install --frozen-lockfile` → `pnpm test` → `BASE_PATH=... pnpm build` 全通过，产物 9 页 |
| AC-5 | `pnpm typecheck` 仍通过 |
| AC-6 | README 部署章节提到 CI 先跑测试 |

## 6. 质量约束

- 不改测试既有断言语义，只在末尾追加 2 条。
- 步骤命名沿用 `Name Case` 风格；`pnpm test` 不带 `env`。
- 不引入 `if:` 条件、不加矩阵、不加缓存键。

## 7. Risks

| 风险 | 缓解 |
|------|------|
| CI（Node 24）与本地（Node 26）存储行为差异导致测试失败 | 规避逻辑按能力检测；AC-4 本地模拟 CI 顺序；若 CI 失败，回滚该步骤即可 |
| 测试步骤拖慢部署 | 增量约数秒；失败时早退，避免把漂移记录发上线 |
| 契约断言与 workflow 措辞耦合 | 断言锚定 `run:` 命令行而非步骤名 |
