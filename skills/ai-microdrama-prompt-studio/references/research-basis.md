# Research Basis

Accessed 2026-11-11. Prefer official sources and recheck mutable product/platform rules at execution time.

## MiniMax H3

- [MiniMax H3 official release](https://www.minimax.io/blog/minimax-h3): describes H3 as a general-purpose omni-modal model that understands text, images, video, and audio; generates native stereo audiovisual output up to 2K and 15 seconds; supports native multi-shot modeling and generalized reference/editing expressed through natural language.
- [Hailuo AI official product site](https://hailuoai.video/): the current product UI lists H3 video durations from 4-15 seconds and 768p/2K options, with adjacent audio, music, lip-sync, and upscale tools. Product entitlements change, so the skill stores these as brief-level constraints rather than permanent constants.
- The local `h3-prompt-writing` guide supplied with the environment defines the exact base-mode and Ref2VA output contracts used by this skill: base modes use three fields; full-reference mode uses six ordered fields and stable reference labels.

Implication: the workflow must be audiovisual, reference-aware, multi-shot capable, and explicit about current duration/resolution limits. H3 itself can reach 15 seconds, but this skill locks the generation segment at **10 seconds or less** as a production choice: shorter segments keep identity and motion stable, cost less to re-roll, and leave room for the editor. That ceiling is versioned and recheckable, not a model limit.

## Chinese Microdrama Governance

- [国家广播电视总局令第16号：《微短剧发展管理办法》](https://www.nrta.gov.cn/art/2026/7/31/art_113_73785.html), effective 2026-09-01: defines microdrama as a serialized work with each episode under 20 minutes and an explicit main theme, continuous/complete plot, and prominent characters; requires lawful, rights-respecting production; establishes classification plus filing/publication and distribution-license mechanisms.

Implication: a 1-2 minute episode is a creative format within the broader regulated category. The skill includes rights, classification, filing/licensing, content, and release checks but never substitutes for legal or platform review.

## Character Reference Sheet Layout

- [huobao-drama 角色提示词规范](https://github.com/chatfire-ai/huobao-drama/blob/master/backend/workspace/skills/prompt-generator/character-prompt/SKILL.md): fixes the anchor sheet as 左侧正脸特写 + 右侧正面/90°侧面/背面三张等高全身, with the explicit rule that the face close-up is the anchor for facial recognizability.
- [uisdc：58 组 AI 角色设定图提示词](https://www.uisdc.com/character-sheet-prompts): its 白底四视图 template puts a head-and-shoulders close-up in the left ~30% of the frame and the front/side/back full bodies on the right, stating that this split lets one sheet serve both close-up and full-body shots.
- [varg sheet prompt templates](https://github.com/varghq/skills/blob/main/varg-character-design/references/sheet-prompts.md): recommends a split sheet (face left, body right) for "maximum face size for video swaps" and names MiniMax H3 among the models that consume it.
- [AI 短剧人物一致性实战](https://cloud.tencent.com.cn/developer/article/2747984): treats 正面/侧面/背面 full-body views as the base anchor and notes that the front view is what every later facial close-up depends on.

Implication: a usable anchor sheet combines a large face cell with full-body views; a sheet of equal full-body panels resolves the costume but leaves the head too small to anchor identity. The skill therefore fixes the sheet as 面部近景 + 正面全身 + 背面全身 (side views move to their own asset), states the face cell's scale numerically, and treats equal-panel or face-less sheets as errors rather than as stylistic choices. Backdrop guidance also follows the studio-sweep failure mode these references warn about: a grey sweep or floor shadow leaks into every later shot that reuses the sheet.

## Source Workflow

- `漫剧制作.md` supplies the user's intended production path, shot-language vocabulary, reference asset categories, and the requirement that each generation segment declare local `<Picture N>` mappings.

Implication: retain its useful camera, lighting, composition, environmental interaction, and asset ideas while correcting fixed platform assumptions, separating shots from generation segments, adding continuity ledgers, integrating audio, and adding measurable stage gates.
