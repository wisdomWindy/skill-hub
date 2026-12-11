# SkillHub

SkillHub is a pure static Vue 3 + Vite SSG site for publishing a personal skill catalog from repository content. It has no backend, no login flow, and no runtime write access to GitHub.

## Repository Layout

The repository is a pnpm workspace orchestrated by Turborepo:

| Path | Purpose |
|------|---------|
| `apps/web` | The static site (Vue 3 + Vite SSG), published as `@skill-hub/web` |
| `packages/content` | Content domain layer (`@skill-hub/content`), including the record generator under `scripts/` |
| `skills` | The exposed skills: one folder per skill (`SKILL.md` plus its generated `SKILL.yaml`) and `skills/config.yaml` |
| `.agents` | Agent workflow constitution (`AGENTS.md`) |
| `docs/requests` | Request workflow artifacts |

`apps/web` consumes `@skill-hub/content` as TypeScript source, so content changes reach the site build without a separate package build step. Root `turbo.json` covers the cross-package inputs (`packages/content/src/**` and `skills/**`) in its task cache keys.

## Local Development

```bash
pnpm install
pnpm dev
```

Node 26 is required; `.nvmrc` and `.node-version` pin 26.

## Verification

Run the same checks used by the request workflow, from the repository root:

```bash
pnpm test
pnpm typecheck
pnpm build
BASE_PATH=/skill-hub/ pnpm build
```

Each command runs through Turborepo, so tests and type checks execute for every workspace package. The site output is written to `apps/web/dist`.

The `BASE_PATH` build mirrors GitHub Pages project hosting, where this repository is served from `/skill-hub/`.

## Content Maintenance

Site configuration lives in `skills/config.yaml`.

Every exposed skill lives in its own folder under `skills/`, together with the site metadata that describes it:

```
skills/<skill-name>/
├── SKILL.md      # the skill itself, maintained by hand
├── SKILL.yaml    # site metadata, generated — do not edit by hand
└── …             # subskills/, references/, agents/ … also hand-maintained
```

Regenerate the metadata after adding or changing a skill:

```bash
pnpm generate:skills
```

The generator lives in `packages/content/scripts/generate-skill-records.mjs`. It reads `skills/*/SKILL.md`, writes the matching `skills/<name>/SKILL.yaml`, and removes a `SKILL.yaml` whose folder no longer has a `SKILL.md`. It never rewrites `SKILL.md`, other skill files, or `skills/config.yaml`. Display name, summary, category, and tag come from the mapping table inside `scripts/skill-records.mjs`; a skill without an entry falls back to its frontmatter `name`.

`pnpm test` guards that generator: every committed `SKILL.yaml` must match a fresh render, consecutive runs must be idempotent, and orphan metadata must be cleared without touching skill content.

Each generated record follows the `SkillRecord` shape:

- `id`, `name`, `category`, `version`
- `shortDesc`, `fullDesc`, `installCommand`
- optional `usageExamples`, `tags`, `changelog`, `icon`, `installCount`
- `status: published` for public skills
- `status: archived` for skills kept in the repository but hidden from public lists and static detail routes
- `createdAt` and `updatedAt` as ISO timestamps

Do not commit GitHub tokens, PATs, private keys, or real secrets into YAML examples, README snippets, or static assets.

## GitHub Pages Deployment

`.github/workflows/deploy.yml` runs on pushes to `main` and on manual dispatch. The workflow sets up pnpm `11.28.5`, caches the pnpm store, installs with:

```bash
pnpm install --frozen-lockfile
```

and builds through the root pipeline with:

```bash
BASE_PATH=/${{ github.event.repository.name }}/ pnpm build
```

When the build succeeds, `apps/web/dist` is uploaded as a GitHub Pages artifact and deployed by `actions/deploy-pages`. If the build fails, no new Pages deployment is published.

Before building, the workflow runs `pnpm test`, so a skill record that drifted from its `SKILL.md` fails the pipeline instead of being published.

In the GitHub repository settings:

- Enable GitHub Pages.
- Set the source to **GitHub Actions**.
- Allow GitHub Actions to create Pages deployments with `pages: write` and `id-token: write` permissions.
