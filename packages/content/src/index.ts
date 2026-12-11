/**
 * Public entry for the SkillHub content package.
 *
 * Consumed as TypeScript source by the web app: the `?raw` yaml imports and the
 * `import.meta.glob` skill scan below must be resolved by the final bundler, so
 * this package has no prebuilt output.
 */
export { toSkillDetail, toSkillSummary } from './adapters/skill-adapter'
export { loadSiteConfig } from './config/site-config'
export { loadSkillRecords } from './skills/load-skill-records'

export type {
  CategoryRecord,
  SiteConfigRecord,
  SkillRecord,
  SkillStatus,
  UsageExampleRecord,
} from './types/content'
export type {
  PaginatedSkillResult,
  SiteConfig,
  SkillAdapterContext,
  SkillDetail,
  SkillSearchInput,
  SkillSortOption,
  SkillSummary,
  UsageExample,
} from './types/skill'
