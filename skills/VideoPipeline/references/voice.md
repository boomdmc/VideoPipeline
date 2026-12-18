# Voice rules (stages 3 and 4)

Read at stage 3 and stage 4. Claude cannot make voice itself; it comes from an external TTS chosen in the brief.

## Choosing a provider

| Provider | Tone control | Phrase splitting by hand | Notes |
|----------|--------------|--------------------------|-------|
| ElevenLabs | Tone tags per segment, strongest emotion | No | Paid. Enterprise plan for company use. |
| Google TTS (Chirp / Gemini) | Style prompt | No | Cheaper, good for news. |
| Niwat (Thai male neural, assumed Microsoft th-TH-NiwatNeural) | SSML | **Yes** | User's current default. Check licence and terms before monetization or company use. Official Azure Speech is the safer commercial route. |
| VoxCPM2 (local, Apache-2.0) | Clone from a reference clip | Commas in reading text | Free, CPU. Draft or personal use unless legal clears it. |
| Other local or open-source | varies | **Yes** | Same as Niwat. |

ThonburianTTS is dropped; use it only if the user asks again.

Before the full run: test one sentence for quality, name and number pronunciation, and tone. Check licence for every voice before publishing, and add "narration made with AI" to the description.

## Phrasing rule (Niwat and any provider except Google or ElevenLabs)

Do this by default, at stage 3, and join at stage 4.

**Split** each script line in `reading.md` into phrases (วรรค), one per row: line no., phrase no., text, pause after.
- Split at clause or meaning boundaries: after a subject, before a conjunction (และ, แต่, เพราะ, ซึ่ง, โดย), after a time or place phrase.
- Length 20-50 Thai characters (about 2-6 s). Hard ceiling 80 characters or 8 s. Under 10 characters, merge with a neighbour unless it is a deliberate emphasis.
- Never split inside a word, name, number or date, a title plus name, or between a verb and its object.
- Never start a phrase with a lone particle (ครับ, ค่ะ, นะ, ที่, ว่า).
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

## VoxCPM2

**Setup**
- Own venv in a short path (deep Windows paths fail).
- Install the torch 2.8 CPU build (`--index-url https://download.pytorch.org/whl/cpu`). Newest torch (2.16) has no `torch.jit.script` and `import voxcpm` crashes.
- Then `pip install voxcpm soundfile`.
- Model load about 3 min. About 7 s compute per 1 s of audio on an Intel iGPU PC with 16 GB RAM (8 lines in 8-10 min). Run in the background.

**Fault 1: a different voice on every line.** Voice design makes a new person per call.
- Pick the best clip, then clone it for all lines:
  `model.generate(text=..., prompt_wav_path=ref, prompt_text=<exactly what the ref says>, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)`
- The user chooses the clip by listening.
- Never mix design-mode and clone-mode lines in one video.
- If the reference clip is itself faulty, set `prompt_text` to what it really says.

**Fault 2: the first word is swallowed.** Random, any line can be hit. Silence trimming is not the cause.
- After generation, transcribe every clip with `biodatlab/whisper-th-small-combined` (transformers ASR pipeline, language th). Compare the first 2-3 words and the whole line with `reading.md`. Write the transcript to a UTF-8 file (the Windows console cp874 garbles Thai).
- On a mismatch, regenerate 3-4 times (same text, a leading comma, a comma after the first word). Keep the one whose transcript matches best with no extra words at the end.
- Check the final trimmed clip again, and the first 6 s of the final mp4.
- The ASR is only a hint (it always misreads words such as "จิตเภท" and unit words). The user's ear decides: send the fixed line and wait for a yes before rebuilding.

**Other**
- Commas in `reading.md` give natural pauses; place them at the phrasing-rule boundaries.
- Output is 48 kHz mono. Resample once in the mix, then follow stage 8 loudness.
- Licence Apache-2.0, commercial use allowed.
