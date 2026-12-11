import { existsSync, readdirSync, readFileSync, unlinkSync, writeFileSync } from 'node:fs'
import path from 'node:path'

export const baseTags = ['本地技能', 'agent']

// Single source of truth for the copy shown on the site. Keep the entries for the
// pre-existing skills byte-identical to their previous output so the migration does
// not change published copy; only the install path and source path follow the move.
export const skillPresentations = {
  'ai-image-prompt-framework': {
    displayName: 'AI 图像提示词框架',
    shortDesc: '把一句模糊的出图想法整理成可直接粘贴的图像提示词，并按主体类型给出参数、变体与失败兜底。',
    category: 'other',
    tag: '创作',
  },
  'ai-microdrama-prompt-studio': {
    displayName: 'AI 漫剧提示词工作室',
    shortDesc: '从开场到自然的收尾，产出可直接执行的 AI 漫剧图像、音乐与分集视频提示词包。',
    category: 'other',
    tag: '创作',
  },
  'ai-music-video-prompt-studio': {
    displayName: 'AI 音乐视频提示词工作室',
    shortDesc: '根据一首歌的歌词与情绪，产出与歌曲时长对齐的分镜、参考图与参考视频提示词。',
    category: 'other',
    tag: '创作',
  },
  'backend-agent-framework': {
    displayName: '后端智能体框架',
    shortDesc: '后端智能体框架主控 skill，用于编排本地工作流、维护阶段门禁并路由到子技能。',
    category: 'devtools',
    tag: '工作流',
  },
  'frontend-agent-framework': {
    displayName: '前端智能体框架',
    shortDesc: '前端智能体框架主控 skill，用于编排本地工作流、维护阶段门禁并路由到子技能。',
    category: 'devtools',
    tag: '工作流',
  },
  'novel-agent-framework': {
    displayName: '小说智能体框架',
    shortDesc: '小说智能体框架主控 skill，用于编排本地工作流、维护阶段门禁并路由到子技能。',
    category: 'other',
    tag: '写作',
  },
  'skill-generator': {
    displayName: 'Skill 生成器',
    shortDesc: '把可重复流程、检查清单或需求草案沉淀为可复用的本地 Codex skill。',
    category: 'devtools',
    tag: '工作流',
  },
}

function toPosixPath(repoRoot, filePath) {
  return path.relative(repoRoot, filePath).split(path.sep).join('/')
}

export function parseSkillName(source, fallback) {
  const match = source.match(/^---\r?\n([\s\S]*?)\r?\n---/)
  if (!match) {
    return fallback
  }

  const nameMatch = match[1].match(/^name:\s*(.+)$/m)
  return nameMatch?.[1]?.trim().replace(/^['"]|['"]$/g, '') || fallback
}

export function resolvePresentation(skillName, triggerName) {
  const known = skillPresentations[skillName]
  if (known) {
    return known
  }

  return {
    displayName: triggerName,
    shortDesc: `${triggerName} 主控 skill，用于编排本地工作流、维护阶段门禁并路由到子技能。`,
    category: 'devtools',
    tag: '工作流',
  }
}

function quote(value) {
  return JSON.stringify(value)
}

export function renderSkillRecord({ skillName, source, skillsRoot, repoRoot }) {
  const skillFilePath = path.join(skillsRoot, skillName, 'SKILL.md')
  const triggerName = parseSkillName(source, skillName)
  const { displayName, shortDesc, category, tag } = resolvePresentation(skillName, triggerName)
  const installPath = `skills/${skillName}`
  const sourcePath = toPosixPath(repoRoot, skillFilePath)
  const fullDesc = [
    `## ${displayName}`,
    '',
    shortDesc,
    '',
    '## 来源',
    '',
    `该条目来自仓库本地 skill 文件：\`${sourcePath}\`。`,
    '',
    '## 使用提示',
    '',
    `在 Codex 中可通过 \`$${triggerName}\` 或对应工作流触发该 skill。`,
  ].join('\n')

  return [
    `id: ${quote(`agent-${skillName}`)}`,
    `name: ${quote(displayName)}`,
    `category: ${quote(category)}`,
    'version: "v1.0.0"',
    `shortDesc: ${quote(shortDesc)}`,
    `fullDesc: ${quote(fullDesc)}`,
    `installCommand: ${quote(`本地路径：${installPath}`)}`,
    'usageExamples:',
    '  - title: "在 Codex 中触发"',
    `    code: ${quote(`$${triggerName}`)}`,
    'tags:',
    ...[...baseTags, tag].map((value) => `  - ${quote(value)}`),
    'status: "published"',
    'installCount: 0',
    'createdAt: "2026-07-08T00:00:00.000Z"',
    'updatedAt: "2026-07-08T00:00:00.000Z"',
    '',
  ].join('\n')
}

export function listSkillNames(skillsRoot) {
  return readdirSync(skillsRoot, { withFileTypes: true })
    .filter((entry) => entry.isDirectory())
    .map((entry) => entry.name)
    .filter((skillName) => existsSync(path.join(skillsRoot, skillName, 'SKILL.md')))
    .sort((left, right) => left.localeCompare(right))
}

export function removeOrphanRecords(skillsRoot) {
  const removed = []

  for (const entry of readdirSync(skillsRoot, { withFileTypes: true })) {
    if (!entry.isDirectory()) {
      continue
    }

    const metadataPath = path.join(skillsRoot, entry.name, 'SKILL.yaml')
    if (!existsSync(metadataPath) || existsSync(path.join(skillsRoot, entry.name, 'SKILL.md'))) {
      continue
    }

    unlinkSync(metadataPath)
    removed.push(entry.name)
  }

  return removed
}

/**
 * Writes one SKILL.yaml per skill directory and clears orphan metadata.
 *
 * Records are written in place next to the hand-maintained SKILL.md, so this must
 * never recreate or clear skillsRoot and must never touch non-metadata files.
 */
export function generateSkillRecords({ skillsRoot, repoRoot }) {
  const skillNames = listSkillNames(skillsRoot)

  for (const skillName of skillNames) {
    const source = readFileSync(path.join(skillsRoot, skillName, 'SKILL.md'), 'utf8')
    const record = renderSkillRecord({ skillName, source, skillsRoot, repoRoot })
    writeFileSync(path.join(skillsRoot, skillName, 'SKILL.yaml'), record, 'utf8')
  }

  return {
    generated: skillNames.length,
    removed: removeOrphanRecords(skillsRoot),
  }
}
