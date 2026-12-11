# Execution Changelog：CI 增加 `pnpm test` 门禁

## 1. 任务结果

| 任务 | 状态 | 结果 |
|------|------|------|
| T1 `deploy.yml` 插入 `Run tests` | done | install 与 build 之间，`run: pnpm test`，无 `env` |
| T2 契约测试追加 2 条断言 | done | 含 `run: pnpm test`；`indexOf` 顺序断言 |
| T3 README 部署章节 | done | 说明构建前跑测试，漂移记录不会被发布 |
| T4 验证 | done | 见 `verification/verification.md` |

## 2. Diff

### `.github/workflows/deploy.yml`

```diff
       - name: Install dependencies
         run: pnpm install --frozen-lockfile
 
+      - name: Run tests
+        run: pnpm test
+
       - name: Build static site
```

步骤顺序变为：Checkout → Setup pnpm → Setup Node → Install → **Run tests** → Build → Upload。

### `apps/web/src/test/static-delivery-workflow.test.ts`

```diff
     expect(workflow).toContain('pnpm install --frozen-lockfile')
+    expect(workflow).toContain('run: pnpm test')
+    expect(workflow.indexOf('run: pnpm test')).toBeLessThan(workflow.indexOf('run: pnpm build'))
     expect(workflow).toContain('pnpm build')
```

既有断言全部保留。

### `README.md`

部署章节新增一句：构建前执行 `pnpm test`，漂移的记录会让流水线失败而不是被发布。

## 3. 执行期注记

| ID | 现象 | 处置 |
|----|------|------|
| N-1 | 从仓库根 `require('yaml')` 失败（pnpm 隔离依赖，`yaml` 属 content 包） | 在 `packages/content` 目录下运行校验脚本 |
| N-2 | 负向对照脚本首版写法触发 PowerShell 解析错误 | 拆分为独立命令，避免嵌套管道与内联表达式 |

## 4. 未处理

| 项 | 说明 |
|----|------|
| CI 未增加 `pnpm typecheck` 步骤 | 用户只要求 `pnpm test`；已记录为后续可选项 |
| 真实 GitHub Actions 未执行 | 本地无法运行 Actions 运行时；以「模拟 CI 顺序实跑」替代 |

## 5. 回滚

删除 `Run tests` 步骤与 2 条断言即可；无数据面变更。
