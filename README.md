# VideoPipeline

A Claude plugin with one skill, `VideoPipeline`: a 9-stage Thai news video pipeline
(brief, news, script, storyboard, reading, voice, map, scene, sub, mix, QA) with a gate at each stage.

- Skill file: `skills/VideoPipeline/SKILL.md`
- Voice notes cover Google TTS, ElevenLabs, Niwat and VoxCPM2 (local, Apache-2.0), including the fix for a swallowed first word.
- No API keys are stored here. Provide your own TTS keys at run time.
