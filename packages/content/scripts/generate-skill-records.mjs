import path from 'node:path'
import { fileURLToPath } from 'node:url'

import { generateSkillRecords } from './skill-records.mjs'

const packageRoot = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..')
const repoRoot = path.resolve(packageRoot, '../..')
const skillsRoot = path.join(repoRoot, 'skills')

const { generated, removed } = generateSkillRecords({ skillsRoot, repoRoot })

console.log(`Generated ${generated} skill records in skills`)
if (removed.length > 0) {
  console.log(`Removed orphan records: ${removed.join(', ')}`)
}
