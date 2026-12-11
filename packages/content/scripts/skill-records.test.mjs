import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

import { afterEach, describe, expect, it } from 'vitest'
import { parse } from 'yaml'

import {
  generateSkillRecords,
  listSkillNames,
  parseSkillName,
  renderSkillRecord,
  resolvePresentation,
} from './skill-records.mjs'

const expectedSkillNames = [
  'ai-image-prompt-framework',
  'ai-microdrama-prompt-studio',
  'ai-music-video-prompt-studio',
  'backend-agent-framework',
  'frontend-agent-framework',
  'novel-agent-framework',
  'skill-generator',
]

function resolveStartDirectory() {
  return import.meta.url.startsWith('file:') ? path.dirname(fileURLToPath(import.meta.url)) : process.cwd()
}

function findRepoRoot() {
  let directory = resolveStartDirectory()

  for (let depth = 0; depth < 8; depth += 1) {
    if (existsSync(path.join(directory, 'pnpm-workspace.yaml'))) {
      return directory
    }

    directory = path.dirname(directory)
  }

  throw new Error(`Unable to locate the repository root from ${resolveStartDirectory()}`)
}

const repoRoot = findRepoRoot()
const skillsRoot = path.join(repoRoot, 'skills')

function readRecord(skillName) {
  return parse(readFileSync(path.join(skillsRoot, skillName, 'SKILL.yaml'), 'utf8'))
}

function readSkillSource(skillName) {
  return readFileSync(path.join(skillsRoot, skillName, 'SKILL.md'), 'utf8')
}

const tempDirectories = []

function createTempSkillsRoot() {
  const root = mkdtempSync(path.join(tmpdir(), 'skillhub-records-'))
  tempDirectories.push(root)
  mkdirSync(path.join(root, 'skills'), { recursive: true })
  return root
}

function writeTempSkill(root, skillName, { metadata, includeSkillMd = true } = {}) {
  const skillDirectory = path.join(root, 'skills', skillName)
  mkdirSync(skillDirectory, { recursive: true })

  if (includeSkillMd) {
    writeFileSync(
      path.join(skillDirectory, 'SKILL.md'),
      `---\nname: ${skillName}\ndescription: temp skill\n---\n\n# ${skillName}\n`,
      'utf8',
    )
  }

  if (metadata !== undefined) {
    writeFileSync(path.join(skillDirectory, 'SKILL.yaml'), metadata, 'utf8')
  }
}

afterEach(() => {
  while (tempDirectories.length > 0) {
    rmSync(tempDirectories.pop(), { recursive: true, force: true })
  }
})

describe('skill record generator contract', () => {
  it('covers exactly the exposed skills and drops retired ones', () => {
    expect(listSkillNames(skillsRoot)).toEqual(expectedSkillNames)

    const ids = listSkillNames(skillsRoot).map((skillName) => `agent-${skillName}`)
    expect(ids).not.toContain('agent-ai-video-production-framework')
  })

  it('renders every committed record byte for byte', () => {
    for (const skillName of listSkillNames(skillsRoot)) {
      const rendered = renderSkillRecord({
        skillName,
        source: readSkillSource(skillName),
        skillsRoot,
        repoRoot,
      })

      expect(rendered).toBe(readFileSync(path.join(skillsRoot, skillName, 'SKILL.yaml'), 'utf8'))
    }
  })

  it('points install and source paths at the skills directory', () => {
    for (const skillName of listSkillNames(skillsRoot)) {
      const record = readRecord(skillName)

      expect(record.installCommand).toBe(`本地路径：skills/${skillName}`)
      expect(record.fullDesc).toContain(`skills/${skillName}/SKILL.md`)
      expect(record.id).toBe(`agent-${skillName}`)
      expect(record.status).toBe('published')
    }
  })

  it('derives the trigger example from the skill frontmatter name', () => {
    for (const skillName of listSkillNames(skillsRoot)) {
      const triggerName = parseSkillName(readSkillSource(skillName), skillName)

      expect(readRecord(skillName).usageExamples).toEqual([
        { title: '在 Codex 中触发', code: `$${triggerName}` },
      ])
    }
  })

  it('uses categories declared by the site config', () => {
    const config = parse(readFileSync(path.join(skillsRoot, 'config.yaml'), 'utf8'))
    const categoryKeys = new Set(config.categories.map((category) => category.key))

    for (const skillName of listSkillNames(skillsRoot)) {
      expect(categoryKeys.has(readRecord(skillName).category)).toBe(true)
    }
  })

  it('is idempotent across consecutive runs', () => {
    const root = createTempSkillsRoot()
    writeTempSkill(root, 'temp-skill')

    const options = { skillsRoot: path.join(root, 'skills'), repoRoot: root }
    generateSkillRecords(options)
    const firstPass = readFileSync(path.join(root, 'skills', 'temp-skill', 'SKILL.yaml'), 'utf8')
    generateSkillRecords(options)
    const secondPass = readFileSync(path.join(root, 'skills', 'temp-skill', 'SKILL.yaml'), 'utf8')

    expect(secondPass).toBe(firstPass)
  })

  it('removes orphan metadata without touching skill content or config', () => {
    const root = createTempSkillsRoot()
    const configPath = path.join(root, 'skills', 'config.yaml')
    const configSource = 'site:\n  title: Temp\n  description: temp\n  baseUrl: ""\ncategories:\n  - key: devtools\n    label: 开发工具\n'
    writeFileSync(configPath, configSource, 'utf8')

    writeTempSkill(root, 'kept-skill')
    writeTempSkill(root, 'orphan-skill', { metadata: 'id: "agent-orphan-skill"\n', includeSkillMd: false })
    const keptSourceBefore = readFileSync(path.join(root, 'skills', 'kept-skill', 'SKILL.md'), 'utf8')

    const result = generateSkillRecords({ skillsRoot: path.join(root, 'skills'), repoRoot: root })

    expect(result).toEqual({ generated: 1, removed: ['orphan-skill'] })
    expect(existsSync(path.join(root, 'skills', 'orphan-skill', 'SKILL.yaml'))).toBe(false)
    expect(existsSync(path.join(root, 'skills', 'orphan-skill'))).toBe(true)
    expect(readFileSync(configPath, 'utf8')).toBe(configSource)
    expect(readFileSync(path.join(root, 'skills', 'kept-skill', 'SKILL.md'), 'utf8')).toBe(keptSourceBefore)
    expect(readFileSync(path.join(root, 'skills', 'kept-skill', 'SKILL.yaml'), 'utf8')).toBe(
      renderSkillRecord({
        skillName: 'kept-skill',
        source: keptSourceBefore,
        skillsRoot: path.join(root, 'skills'),
        repoRoot: root,
      }),
    )
  })

  it('falls back to the frontmatter name for unmapped skills', () => {
    const presentation = resolvePresentation('brand-new-skill', 'brand-new-skill')

    expect(presentation.displayName).toBe('brand-new-skill')
    expect(presentation.category).toBe('devtools')
    expect(presentation.tag).toBe('工作流')
    expect(presentation.shortDesc).toContain('brand-new-skill 主控 skill')
  })
})
