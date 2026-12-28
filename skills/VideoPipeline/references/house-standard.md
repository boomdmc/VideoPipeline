# House standard

Quality rules for every video, without being asked. Read at stage 0, check at stage 9. They do not answer any stage 0 question: every choice is still asked. To set your own standard, edit this file (keep one `H<n>` id per rule).

| Id | Rule | How it is met and checked |
|----|------|---------------------------|
| H1 | Highest quality picture and sound. | Every gate passes; nothing is simplified to save time or tokens. |
| H2 | The main character stands out most; supporting characters are well drawn too. | Hero and craft rules (`scene-rules.md`); compare on the preview sheet. |
| H3 | claude-shorts-skills (fahniazz): every scene has a 3D background and 2D characters. | Offer only the `cartoon-3d-short` looks Rail, Bridge, Palace, Court, Diorama. Check every preview. Other engines: N/A. |
| H4 | Style and thumbnail differ from earlier videos. | Read `work/history.md` before the style question; none: ask what the last videos looked like. Stage 9 checks the style. Stage 10 checks the thumbnail against history, then adds the row `date, slug, engine, style, thumbnail idea`. Cloud session: give the user the updated file (or commit it) so the next run has it. |
| H5 | Speech is clear above music and effects, no clipping, no cut-off last words, effects land on the action, -14 LUFS. | `gate.py voice mix`; for each SFX cue extract the frame at its time (`ffmpeg -ss`, several on one sheet), confirm the action is on screen, and list the cues for the user to hear. |
| H6 | Music and effects are good quality and licensed for commercial use. | Each file has its source and licence in `licence.md`. |
