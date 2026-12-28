# House standard

Applies to every video without being asked. Read at stage 0, check at stage 9. Every stage 0 question is still asked: the rules only set which option is listed first and marked Recommended (captions: H10). The user's answer overrides a rule; record that in `brief.md`, and the rule's QA line is then `N/A: user chose <answer>`. To set your own standard, edit this file (keep one `H<n>` id per rule).

| Id | Rule | How it is met and checked |
|----|------|---------------------------|
| H1 | Best picture and sound quality, without being asked. | Every gate passes; nothing is simplified to save time or tokens. |
| H2 | The main character stands out most; supporting characters are well drawn too. | Hero and craft rules (`scene-rules.md`); compare on the preview sheet. |
| H3 | claude-shorts-skills (fahniazz): every scene has a 3D background and 2D characters. | Offer only the `cartoon-3d-short` looks Rail, Bridge, Palace, Court, Diorama. Check every preview. Other engines: N/A. |
| H4 | Style and thumbnail differ from earlier videos. | Read `work/history.md` before the style question; none: ask what the last videos looked like. Stage 9 checks the style. Stage 10 checks the thumbnail against history, then adds the row `date, slug, engine, style, thumbnail idea`. Cloud session: give the user the updated file (or commit it) so the next run has it. |
| H5 | Fun and bright. | A topic about death, injury or disaster: ask the tone at stage 0. If it only shows up in the facts, use a respectful tone without asking and report it. |
| H6 | Voice is the newest Gemini Flash TTS model, never a Lite model. | Ask the voice provider as usual, with Google Gemini Flash TTS first and Recommended. When chosen, take the newest `flash-tts` model the API lists, without `lite` (save the list to a file, print only matching ids), and record its id in `licence.md`. At stage 0, once the key works, render 2 test clips; the user picks the voice name, recorded in the `voice` value. Reuse finished clips. On a quota or key error stop and ask; never switch model or provider. |
| H7 | Speech is clear above music and effects, no clipping, no cut-off last words, effects land on the action, -14 LUFS. | `gate.py voice mix`; for each SFX cue extract the frame at its time (`ffmpeg -ss`, several on one sheet), confirm the action is on screen, and list the cues for the user to hear. |
| H8 | Music and effects are good quality and licensed for commercial use. | Each file has its source and licence in `licence.md`. |
| H9 | Never change a chosen format, style, voice, model or length without asking. | Compare the final video with `choices.json`. |
| H10 | Captions follow the engine. | Where the engine or style forbids burned captions, captions = SRT file only (`from: house`); do not ask. |
