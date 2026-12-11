import { describe, expect, it } from 'vitest'

import { loadSiteConfig } from '../config/site-config'
import { loadSkillRecords } from './load-skill-records'

const skillSources = import.meta.glob('../../../../skills/*/SKILL.yaml', {
  query: '?raw',
  import: 'default',
  eager: true,
})

const expectedSkillIds = [
  'agent-ai-image-prompt-framework',
  'agent-ai-microdrama-prompt-studio',
  'agent-ai-music-video-prompt-studio',
  'agent-backend-agent-framework',
  'agent-frontend-agent-framework',
  'agent-novel-agent-framework',
  'agent-skill-generator',
]

describe('exposed skill static delivery contract', () => {
  const topLevelSkillCount = 7

  it('keeps skill categories aligned with site config', () => {
    const categoryKeys = new Set(loadSiteConfig().categories.map((category) => category.key))
    const records = loadSkillRecords()

    expect(records.every((record) => categoryKeys.has(record.category))).toBe(true)
  })

  it('uses the project skills directory as the only skill record source', () => {
    const records = loadSkillRecords()

    expect(records).toHaveLength(Object.keys(skillSources).length)
    expect(records).toHaveLength(topLevelSkillCount)
    expect(records.map((record) => record.id).sort()).toEqual(expectedSkillIds)
    expect(records.every((record) => record.status === 'published')).toBe(true)
    expect(records.some((record) => record.id === 'agent-frontend-agent-framework-verify')).toBe(false)
  })

  it('generates records only for top-level skills', () => {
    expect(skillSources).toHaveProperty('../../../../skills/frontend-agent-framework/SKILL.yaml')
    expect(skillSources).not.toHaveProperty('../../../../skills/frontend-agent-framework/subskills/verify/SKILL.yaml')
    expect(Object.keys(skillSources).every((sourcePath) => !sourcePath.includes('/subskills/'))).toBe(true)
  })

  it('uses directory install commands so subskills are installed with the main skill tree', () => {
    const records = loadSkillRecords()

    expect(records.find((record) => record.id === 'agent-frontend-agent-framework')?.installCommand).toBe(
      '本地路径：skills/frontend-agent-framework',
    )
    expect(records.every((record) => record.installCommand.startsWith('本地路径：skills/'))).toBe(true)
    expect(records.some((record) => record.installCommand.includes('/subskills/'))).toBe(false)
  })
})
