# Voice rules (stages 0, 3 and 4)

Read at stage 0 (voice chooser), then at stages 3 and 4. Claude cannot make voice itself; it comes from an external TTS chosen in the brief.

## Voice chooser (stage 0)

Ask with a choice dialog, not a free-text question. Every option shows what it needs and whether commercial use is allowed.

**Step 1: provider.**

| Option | Needs | Commercial use |
|--------|-------|----------------|
| Google TTS (Chirp 3 HD or Gemini TTS) | API key or Google Cloud credentials | Yes, as a paid Google Cloud service. Confirm the current Google Cloud terms (not checked in detail). Thai (th-TH) is supported by Chirp 3 HD. |
| ElevenLabs | API key | **Paid plans only.** The free plan has no commercial licence, and published free-plan audio must credit "elevenlabs.io" in the title. |
| Niwat (th-TH-NiwatNeural) | Route chosen in step 2 | **Only through Azure AI Speech.** The free edge-tts route has no official commercial terms, so treat it as test or personal use only. |
| VoxCPM2 (local) | Nothing: no key, runs on your own PC (slow on CPU) | **Yes.** Apache-2.0, free for commercial use. Label the narration as AI-made. Clone only a voice you have the right to use. |

**Step 2: details, depending on step 1.**
- Google or ElevenLabs: ask how the key is provided. Options: "Already set as an environment variable (recommended)" or "I will paste it (this session only, never saved)"; the free-text field takes the pasted key. For ElevenLabs also ask the plan: paid or free.
- Niwat: ask the route. "Azure AI Speech" (official; needs an Azure key and region; commercial use OK) or "edge-tts" (free; no key; test or personal use only).
- VoxCPM2: no extra step. The reference voice is picked at stage 4 by listening.

**Step 3: commercial check.** If the video is for business use (the brief names a KPI or campaign) and the chosen route is non-commercial or unconfirmed, stop and say so. The user may switch voice, or knowingly accept the risk; record which.

**Record in `brief.md`:** provider, route, plan, key source (the variable name only) and commercial status (OK, NOT OK or unconfirmed). Never the key itself.

## API keys

- **Preferred: environment variables.** Names this skill reads: `GOOGLE_TTS_API_KEY`, `ELEVENLABS_API_KEY`, and `AZURE_SPEECH_KEY` with `AZURE_SPEECH_REGION`. Set once in PowerShell, then restart the app:
  `[Environment]::SetEnvironmentVariable("ELEVENLABS_API_KEY", "<your key>", "User")`
- Check that the variable exists without printing its value.
- A key pasted into the chat becomes part of the transcript. Use it for this session only. Never write it into `brief.md`, `manifest.json`, `licence.md`, scripts, logs, commits or a README, and never echo it. Suggest rotating the key when the project ends.
- Google Cloud TTS normally authenticates with a service account or application default credentials. If an API key does not work for the user's project, follow their Google Cloud setup.

## Provider behaviour

| Provider | Tone control | Phrase splitting by hand | Notes |
|----------|--------------|--------------------------|-------|
| ElevenLabs | Tone tags per segment, strongest emotion | No | |
| Google TTS | Style prompt | No | Cheaper, good for news. |
| Niwat | SSML (Azure route) | **Yes** | The edge-tts route does not accept custom SSML. |
| VoxCPM2 | Clone from a reference clip | Commas in reading text | Free, CPU. |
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
