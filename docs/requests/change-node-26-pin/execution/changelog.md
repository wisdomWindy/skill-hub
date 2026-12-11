# Execution Changelog：Node 版本统一为 26

## 1. 变更清单

| 文件 | 变更 |
|------|------|
| `.node-version` | `24` → `26`（保留 CRLF，字节 50,54,13,10） |
| `.nvmrc` | `24` → `26`（同上） |
| `package.json`（根） | `engines.node`: `>=24.0.0` → `26.x` |
| `apps/web/package.json` | `@types/node`: `^24.0.15` → `^26.6.12` |
| `.github/workflows/deploy.yml` | `node-version: 24` → `26` |
| `apps/web/src/test/static-delivery-workflow.test.ts` | +1 断言 `node-version: 26`（位置在 `version: 11.28.5` 之后） |
| `README.md` | 「Node 24 or newer … pin 24」→「Node 26 is required … pin 26」 |
| `pnpm-lock.yaml` | `@types/node@26.6.12`（`pnpm install` 重解析，+10 −9 包） |

## 2. 决策说明

| 决策 | 内容 | 理由 |
|------|------|------|
| `engines` 写法 | `26.x` 而非 `>=26` | 「统一为26」是单一版本；与仓库原始 `24.x` 严格 pin 风格一致 |
| `@types/node` 是否跟随 | 跟随到 `^26.6.12` | 类型包主线落后于运行时会让 Node 26 的 API 缺类型；registry 上 `latest` 即 26.6.12 |
| README 措辞 | 「is required」而非「or newer」 | `engines` 收严为 `26.x` 后「or newer」不成立 |
| CI 版本锁定 | 契约测试断言 `node-version: 26` | 与既有 `version: 11.28.5` 断言同粒度，避免下次升级时有模板不再同步 |
| Web Storage 规避 | 保持不动 | 按运行时能力检测，Node 26 下恒生效；与版本 pin 无关 |
| Node 版本矩阵 | 不引入 | 用户要求统一为单一版本 |

## 3. 执行期注记

| ID | 现象 | 处置 |
|----|------|------|
| N-1 | 首轮定位 24 的 grep 误用 `-SimpleMatch`，`'24|node'` 被当作字面量导致 0 命中 | 改用正则重扫，才拿到真实 5 处引用 |

`@types/node` 升级未引发任何类型错误，无需回退。

## 4. 未处理

| 项 | 说明 |
|----|------|
| `docs/requests/**` 中历史工件的 Node 24 记述 | 属历史记录，不追改 |
| 真实 GitHub Actions 执行 | 本地无 Actions 运行时；以本地 Node 26 + 同命令序列模拟 |
| pnpm / turbo / vite / typescript 版本 | 不在本次范围 |

## 5. 回滚

把 7 处版本字面量改回 `24` / `>=24.0.0` / `^24.0.15`，删除新断言，`pnpm install` 复原 lockfile 即可。
