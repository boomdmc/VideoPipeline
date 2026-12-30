# House standard

Quality rules for every video, without being asked. Read at stage 0, check at stage 9. They do not answer any stage 0 question: every choice is still asked. To set your own standard, edit this file (keep one `H<n>` id per rule).

| Id | Rule | How it is met and checked |
|----|------|---------------------------|
| H1 | Highest quality picture and sound. | Every gate passes; nothing is simplified to save time or tokens. |
| H2 | The subject of each scene (what its script line is about: person, animal or object) stands out most: largest and centred. A narrator or host stands to the side, smaller. All characters are well drawn. In H7 and H8 "main character" means the recurring character. | `gate.py board`; check every preview. |
| H3 | claude-shorts-skills (fahniazz): every scene has a 3D background and 2D characters. | Offer only the `cartoon-3d-short` looks Rail, Bridge, Palace, Court, Diorama. Check every preview. Other engines: N/A. |
| H4 | Speech is clear above music and effects, no clipping, no cut-off last words, effects land on the action, -14 LUFS. | `gate.py voice mix`; for each SFX cue extract the frame at its time (`ffmpeg -ss`, several on one sheet), confirm the action is on screen, and list the cues for the user to hear. |
| H5 | Music and effects are good quality and licensed for commercial use. | Each file has its source and licence in `licence.md`. |
| H6 | Everything sent to the user to look at, drafts included, is at least 1080p (short side 1080 px or more), meets every H rule that can already apply to it, and has been looked at before sending. A still or a silent scene has no sound or subtitles yet: H4, H5 and the subtitle part of H7 apply from the first draft that has them. | Before each send: check the pixel size (`ffprobe` or image size), view the picture or a contact sheet, check it against the H rules. |
| H7 | On-screen text: a large headline word or number, a secondary label, two-colour subtitles on a backing. Readable on a phone and never over the main character's face. An engine or style that bans on-screen text yields to this rule (style card `text_on_screen: free`). Subtitles are N/A only when the user chose SRT file only. | View every preview still at phone width; check the subtitles on `08_mix/final.mp4`. |
| H8 | claude-shorts-skills (fahniazz): in every scene at least one 3D object interacts with the 2D main character (stepped on, jumped over, bumped into, in front of them, around them). | Check each preview and one frame of the action. Other engines: N/A. |
| H9 | Characters are drawn by us in full detail: a face with emotion, hands with fingers, clothes with folds and accessories, at least 3 levels of light and shade. No stick figures and no ready-made cartoon characters from the tool. | Full-size crop of each character. |
| H10 | With sound off and subtitles ignored, each scene shows what it is about within 1 second. A process shows what turns into what, with arrows and short labels. | At the style proof and at stage 9: view every scene without its subtitles and write one sentence of what it shows. If it cannot be written, or does not match the script line, redraw. |
