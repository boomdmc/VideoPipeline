# Thai TTS phrasing rule (stages 3 and 4)

Read only when the voice is Microsoft Thai neural or another provider except Google, ElevenLabs or VoxCPM2 (VoxCPM2 uses the comma rule in `voxcpm2.md`). Those two handle long text and pacing themselves.

Do this by default, at stage 3, and join at stage 4.

**Split** each script line in `reading.md` into phrases, one per row: line no., phrase no., text, pause after.
- Split at clause or meaning boundaries: after a subject, before a conjunction (Thai: lae 'and', tae 'but', phro 'because', sueng 'which', doi 'by'), after a time or place phrase.
- Length 20-50 Thai characters (about 2-6 s). Hard ceiling 80 characters or 8 s. Under 10 characters, merge with a neighbour unless it is a deliberate emphasis.
- Never split inside a word, name, number or date, a title plus name, or between a verb and its object.
- Never start a phrase with a lone particle (Thai: khrap, kha, na, thi, wa).
- Vary lengths but keep them even: no run of 3+ very short phrases, no phrase needing a breath in the middle.

**Join** at stage 4 with pauses:

| Boundary | Pause |
|----------|-------|
| Between phrases of one sentence | 0.25-0.4 s |
| Sentence end | 0.6-0.8 s |
| Paragraph or topic change | 1.0 s |

Trim and fade every clip end as in the stage 4 gate. Pauses can be SSML break tags or joined clips. Listen to every join.

**Test first:** render the longest line and one short line, listen to the joins, adjust the split before the batch.

Subtitles use the script text, not the split text.
