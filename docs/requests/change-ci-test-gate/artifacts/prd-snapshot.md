# Source Snapshot：CI 增加 `pnpm test` 门禁

## 一、Verbatim

| ID | 来源 | 原文 |
|----|------|------|
| SRC-1 | 用户指令 | 「加 pnpm test」 |
| SRC-2 | 上一请求 review F-1 | 「在 `.github/workflows/deploy.yml` 增加 `pnpm test` 步骤，让漂移门禁在 CI 生效（当前只在本地）」 |
| SRC-3 | 上一请求交付说明 | 「要真正变成「自动门禁」，得在 workflow 里 build 之前加一步 `pnpm test`」 |

## 二、allowlist

| 变更 | 授权 |
|------|------|
| build job 增加 `pnpm test` 步骤 | SRC-1、SRC-2、SRC-3 |
| 步骤位于 `pnpm build` 之前 | SRC-3（「build 之前」） |
| 契约测试新增强制断言 | SRC-2 目的（CI 生效 + 不被静默删除）的必要闭包 |
| README 部署说明补充 | doc-implementation parity |

**产品可见 delta：none。**

## 三、已确认事实（code-fact）

| ID | 事实 |
|----|------|
| CF-1 | `deploy.yml` build job 现为：checkout → setup pnpm(11.28.5) → setup node(24, cache pnpm) → `pnpm install --frozen-lockfile` → `pnpm build`（带 `BASE_PATH`）→ upload `./apps/web/dist` |
| CF-2 | 契约测试已断言 pnpm 安装/构建/产物路径，未断言测试步骤 |
| CF-3 | `pnpm test` = `turbo run test`，本地 8 文件 / 27 用例全绿 |
| CF-4 | CI 使用 Node 24；本地 Node 26。测试内的 Web Storage 规避按运行时能力检测，Node 24 下不传该参数 |
| CF-5 | 契约测试用「向上查找 `pnpm-workspace.yaml`」定位仓库根，在 CI checkout 根目录下可正常工作 |

## 四、source-derived 后果

| ID | 后果 |
|----|------|
| SD-1 | 契约测试新增断言：workflow 含 `run: pnpm test`，且其位置早于 `run: pnpm build` |
| SD-2 | README 部署章节说明 CI 先跑测试再构建 |

## 五、技术选择

| ID | 选择 | 理由 |
|----|------|------|
| TA-1 | 步骤名 `Run tests`，命令 `pnpm test` | 与既有步骤命名风格一致 |
| TA-2 | 仅加 test，不加 typecheck | 用户只说 `pnpm test`；typecheck 记为后续可选 |
| TA-3 | 顺序断言用 `indexOf` 比较 `run: pnpm test` 与 `run: pnpm build` | 精确到命令行，避免误匹配步骤名 |

## 六、missing-source

无。

## 七、out of scope

不加 typecheck / lint 步骤；不改 turbo 配置；不改测试用例；不改缓存与权限配置。
