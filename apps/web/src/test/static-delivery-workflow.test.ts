import { existsSync, readFileSync } from 'node:fs'
import path from 'node:path'

import { describe, expect, it } from 'vitest'

// Resolved by walking up from the working directory so the test works both when
// turborepo runs it with `apps/web` as cwd and when vitest is run from the repo root.
function resolveWorkflowPath(): string {
  let directory = process.cwd()

  for (let depth = 0; depth < 5; depth += 1) {
    const candidate = path.join(directory, '.github/workflows/deploy.yml')
    if (existsSync(candidate)) {
      return candidate
    }

    directory = path.dirname(directory)
  }

  throw new Error(`Unable to locate .github/workflows/deploy.yml from ${process.cwd()}`)
}

describe('GitHub Pages deployment workflow contract', () => {
  it('installs with pnpm and deploys the web package output through GitHub Pages Actions', () => {
    const workflow = readFileSync(resolveWorkflowPath(), 'utf8')

    expect(workflow).toContain('contents: read')
    expect(workflow).toContain('pages: write')
    expect(workflow).toContain('id-token: write')
    expect(workflow).toContain('pnpm/action-setup@v4')
    expect(workflow).toContain('version: 11.28.5')
    expect(workflow).toContain('node-version: 26')
    expect(workflow).toContain('cache: pnpm')
    expect(workflow).toContain('pnpm install --frozen-lockfile')
    expect(workflow).toContain('run: pnpm test')
    expect(workflow.indexOf('run: pnpm test')).toBeLessThan(workflow.indexOf('run: pnpm build'))
    expect(workflow).toContain('pnpm build')
    expect(workflow).toContain('BASE_PATH: /${{ github.event.repository.name }}/')
    expect(workflow).toContain('actions/upload-pages-artifact@v3')
    expect(workflow).toContain('path: ./apps/web/dist')
    expect(workflow).toContain('actions/deploy-pages@v4')
    expect(workflow).toContain('environment:')
    expect(workflow).toContain('name: github-pages')
    expect(workflow).not.toContain('npm ci')
    expect(workflow).not.toContain('peaceiris/actions-gh-pages')
    expect(workflow).not.toContain('publish_branch: gh-pages')
  })
})
