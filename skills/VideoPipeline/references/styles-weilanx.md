# Style catalog: weilanx-claude-videos

Read only the family the user picks. Two kinds of looks: **art styles** (35, art-history looks) and **house styles** (10, each a full kit; 6 have an installed `weilanx-creator-<name>-video` skill). Plus 3 narration grammars (how to explain, not how it looks).
- Preview of all art styles on one sheet: `https://raw.githubusercontent.com/Azure12355/weilanx-claude-videos/main/docs/assets/styles/art-styles.jpg`
- Link to one style: `https://github.com/Azure12355/weilanx-claude-videos/tree/main/styles/` + the folder path, URL-encoded (checked 2026-12-21: resolves). Preview files: `https://raw.githubusercontent.com/Azure12355/weilanx-claude-videos/main/docs/assets/styles/<file>`
- Each art-style folder holds `配方卡.md` (recipe card: palette, rules), `场景代码.js` (scene code) and `预览.jpg` (preview). Each house-style folder holds `README.md` and `预览.jpg`. Per-style preview: `https://raw.githubusercontent.com/Azure12355/weilanx-claude-videos/main/styles/<folder path, URL-encoded>/预览.jpg`. Read the recipe card or README of the picked style only.

## First question for this engine, and the recommendation
Ask the **kind** first: **Art style** (35 looks in 7 families; first option, recommended), House style (10 full kits), Narration grammar (3). The recommended look inside Art style is **2016 Shinkai light** (`艺术风格/06_卡通与动画/35_shinkai_新海诚光影`, family 06): the user has used it and rates it well. Always show it first, marked Recommended, under the name "2016 Shinkai light".
- Folder: https://github.com/Azure12355/weilanx-claude-videos/tree/main/styles/%E8%89%BA%E6%9C%AF%E9%A3%8E%E6%A0%BC/06_%E5%8D%A1%E9%80%9A%E4%B8%8E%E5%8A%A8%E7%94%BB/35_shinkai_%E6%96%B0%E6%B5%B7%E8%AF%9A%E5%85%89%E5%BD%B1
- Preview: https://raw.githubusercontent.com/Azure12355/weilanx-claude-videos/main/styles/%E8%89%BA%E6%9C%AF%E9%A3%8E%E6%A0%BC/06_%E5%8D%A1%E9%80%9A%E4%B8%8E%E5%8A%A8%E7%94%BB/35_shinkai_%E6%96%B0%E6%B5%B7%E8%AF%9A%E5%85%89%E5%BD%B1/%E9%A2%84%E8%A7%88.jpg
- Recipe card: https://raw.githubusercontent.com/Azure12355/weilanx-claude-videos/main/styles/%E8%89%BA%E6%9C%AF%E9%A3%8E%E6%A0%BC/06_%E5%8D%A1%E9%80%9A%E4%B8%8E%E5%8A%A8%E7%94%BB/35_shinkai_%E6%96%B0%E6%B5%B7%E8%AF%9A%E5%85%89%E5%BD%B1/%E9%85%8D%E6%96%B9%E5%8D%A1.md
(all three checked 2026-12-21: 200)

## A. House styles (10)
Use a house style for its **look and kit only**. Do not let its skill run its own workflow: the pipeline owns script, voice, length, format and sound. Several of these skills make videos without narration (blackgold, gilded, lamplight) or in 3:4 (pixel), and lamplight draws pictogram people, which H9 forbids: draw our own characters.
| Look | Folder (under `styles/`) | Preview file in `docs/assets/styles/` | Skill |
|---|---|---|---|
| Pixel hand-drawn (像素手绘风) | `我的风格/像素手绘风` | `pixel-handdrawn.jpg` | `weilanx-creator-pixel-video` |
| Pixel stickers (像素贴纸风) | `我的风格/像素贴纸风` | `pixel-sticker.jpg` | none (use the repo kit) |
| Collaborative editing desk (协作剪辑台风) | `我的风格/协作剪辑台风` | `editor-room.jpg` | none (use the repo kit) |
| Tactical HUD science (战术屏科普风) | `我的风格/战术屏科普风` | `tactical.jpg` | `weilanx-creator-fps-video` |
| Warm paper desk (暖纸工作台风) | `我的风格/暖纸工作台风` | `warm-desk.jpg` | `weilanx-creator-desk-video` |
| Dark-gold documents (暗金文献风) | `我的风格/暗金文献风` | `gilded.jpg` | `weilanx-creator-gilded-video` |
| Lamplight history (灯火史话风) | `我的风格/灯火史话风` | `lamplight.jpg` | `weilanx-creator-lamplight-video` |
| Vector hand-drawn (矢量手绘风) | `我的风格/矢量手绘风` | `vector.jpg` | none (use the repo kit) |
| Halftone archive (网点档案风) | `我的风格/网点档案风` | `halftone.jpg` | none (use the repo kit) |
| Black-gold light and shadow (黑金光影风) | `我的风格/黑金光影风` | `blackgold.jpg` | `weilanx-creator-blackgold-video` |
- Also installed: `weilanx-creator-vox-video` (Vox collage, real footage), `weilanx-creator-distill-video` (turn a reference video into a new style pack). Previews `vox-cut.jpg`, `vox-timeline.jpg`.

## B. Art styles (35)

### 01 Ancient and traditional (8)
01_cave_洞穴岩画; 02_egypt_埃及壁画; 03_greek_古希腊黑绘; 04_roman_罗马马赛克; 05_gothic_哥特手抄本; 17_ink_水墨写意; 20_dunhuang_敦煌壁画; 34_shadowpuppet_皮影
Folder: `艺术风格/01_古代与传统/<item>`

### 02 Classical oil painting (2)
06_renaissance_文艺复兴; 32_rembrandt_伦勃朗明暗
Folder: `艺术风格/02_古典油画/<item>`

### 03 Impressionism and post-impressionism (4)
08_impressionism_印象派; 09_postimp_梵高; 28_monet_莫奈; 29_seurat_修拉点彩
Folder: `艺术风格/03_印象派与后印象/<item>`

### 04 Modernism (10)
10_nouveau_慕夏新艺术; 11_cubism_立体主义; 12_bauhaus_包豪斯; 18_klimt_克里姆特; 19_munch_蒙克; 22_constructivism_构成主义; 23_dali_达利超现实; 24_hopper_霍珀; 30_matisse_马蒂斯剪纸; 36_picasso_blue_毕加索蓝色时期
Folder: `艺术风格/04_现代主义/<item>`

### 05 Pop and street (4)
13_pop_波普艺术; 21_kusama_草间弥生波点; 27_kirby_漫威Kirby; 31_haring_哈林涂鸦
Folder: `艺术风格/05_波普与街头/<item>`

### 06 Cartoon and animation (4)
16_2026_当代扁平插画; 25_ghibli_吉卜力水彩; 33_rubberhose_橡皮管卡通; 35_shinkai_新海诚光影 (shown to the user as **2016 Shinkai light**, recommended)
Folder: `艺术风格/06_卡通与动画/<item>`

### 07 Digital and pixel (3)
14_8bit_8-bit像素; 15_raytrace_早期光追CGI; 26_vaporwave_蒸汽波
Folder: `艺术风格/07_数字与像素/<item>`



## C. Narration grammars (3), combine with any look
`01_科普图解` science diagrams; `02_新闻与数据` news and data; `03_节奏与人物` pace and characters. Preview `docs/assets/styles/grammars.jpg`.
