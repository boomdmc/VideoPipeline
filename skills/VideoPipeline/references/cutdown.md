# Vertical clips from a long video

A vertical clip is its own small project that reuses the long video's checked facts, script lines and voice. The pictures are composed again for 9:16; never crop the 16:9 render.

1. With the user, pick a self-contained moment of 30-90 s (180 s at most) that starts and ends on scene boundaries: a question and its answer, or one turn.
2. `python "<skill folder>/scripts/cutdown.py" "<long work>" "<new work>" <first line> <last line> --words "<the user's words asking for the clip>"`
3. The new folder has brief, choices, facts, script, reading, voice and storyboard items. Then:
   - Choose an engine that makes 9:16 (ask the user) if the long video's engine cannot.
   - The clip needs its own hook: if the first line assumes the earlier story, rewrite it, then redo reading, that voice clip, `durations.json` and `voice_all.wav`. If the total length moves more than 15%, set the new runtime in both `brief.md` and `choices.json`.
   - 2b: compose each scene for 9:16 (`subject.box`, `frame`, `screen_text`; `composition.md`); the clip's own first scene takes the headline and label (H7); `gate.py board` fails until every scene has its box and frame.
   - Run stage 5 when these lines name places (maps are not copied), then stages 6-10 as usual, with the style proof and script proof recorded again (3D: the H19 preview stop too), and a link back to the long video in the description.
