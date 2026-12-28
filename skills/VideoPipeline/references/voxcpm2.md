# VoxCPM2 voice rules (stages 3 and 4)

Read only when the voice is VoxCPM2.

**Setup**
- Own venv in a short path (deep Windows paths fail).
- Install the torch 2.8 CPU build (`--index-url https://download.pytorch.org/whl/cpu`). Newest torch (2.16) has no `torch.jit.script` and `import voxcpm` crashes.
- Then `pip install voxcpm soundfile`.
- Model load about 3 min. About 7 s compute per 1 s of audio on an Intel iGPU PC with 16 GB RAM (8 lines in 8-10 min). Run in the background.

**Picking the voice.** Stage 0 gives a character (A adult man, B adult woman, C boy, D girl). Turn it into a voice-design description in parentheses in front of the text, as VoxCPM2's voice design expects. Starting points, adjust by ear:

| Character | Description to use |
|-----------|--------------------|
| Adult man | `(A middle-aged man, calm and clear news-anchor voice)` |
| Adult woman | `(A woman in her thirties, warm and clear news-anchor voice)` |
| Boy | `(A young boy, bright and curious voice)` |
| Girl | `(A young girl, bright and cheerful voice)` |

Right after the stage 0 choices (so the voice is locked before the long run), render 3 candidate clips of one generic sentence in the script language from that description, label them **1, 2 and 3**, and send them to the user to listen. The user picks one. That clip becomes the reference for every line (Fault 1 below). Never clone a real person's voice, child or adult, without their consent.

**Fault 1: a different voice on every line.** Voice design makes a new person per call.
- Pick the best clip, then clone it for all lines. Use the per-line emotion call ("Emotion per line" below); this transcript clone is the fallback:
  `model.generate(text=..., prompt_wav_path=ref, prompt_text=<exactly what the ref says>, reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10)`
- The user chooses the clip by listening.
- Never mix design-mode and clone-mode lines in one video.
- If the reference clip is itself faulty, set `prompt_text` to what it really says.

**Fault 2: the first word is swallowed.** Random, any line can be hit. Silence trimming is not the cause.
- After generation, transcribe every clip with a Whisper ASR pipeline (transformers): Thai `biodatlab/whisper-th-small-combined`, English or Chinese `openai/whisper-small` with that language. Compare the first 2-3 words and the whole line with `reading.md`. Write the transcript to a UTF-8 file (the Windows console cp874 garbles Thai).
- On a mismatch, regenerate 3-4 times (same text, a leading comma, a comma after the first word). Keep the one whose transcript matches best with no extra words at the end.
- The model can also add stray sound or invented words **after** the line (a mumble, a syllable). Compare the transcript's end with the reading text too, and save every transcript to `04_voice/asr.json` (`formats.md`). `gate.py voice` flags extra letters after the last words. Trim at the end of the last real word, or regenerate.
- **Tails:** cut 150 ms after the last real word, then fade the last 60 ms of the real signal (cut earlier if a stray sound sits inside those 150 ms; regenerate the line if the gate still fails). Do not synthesise a tail (generated noise sounds like a hiss). If the raw tail past the word holds the stray sound, fade it out, never keep it.
- Check the final trimmed clip again, and the first 6 s of the final mp4.
- The ASR is only a hint (it always misreads words such as "chit-phet" (schizophrenia) and unit words). In run-to-the-end mode do not wait: keep clips whose transcript matches, regenerate mismatches up to 4 times, and list any line still doubtful under "Please spot-check". At a checkpoint, the user's ear decides: send the fixed line and wait for a yes before rebuilding.

**Other**
- Commas in `reading.md` give natural pauses. Put them at clause boundaries so each phrase is 20 to 50 characters; never inside a word, name or number, and never between a verb and its object.
- **Emotion per line:** clone with style control instead: `model.generate(text="(<emotion, pace>)<line>", reference_wav_path=ref, cfg_value=2.0, inference_timesteps=10, seed=42)`, without `prompt_wav_path` and `prompt_text`, using this one mode for every line. Documented by VoxCPM2; its effect on Thai is not tested here. Render two lines with different emotions first: if the voice changes, the note is read aloud (the ASR check shows it) or no difference is audible, use the transcript clone above and report that the narration has one tone.
- Output is 48 kHz mono. Resample once in the mix, then follow stage 8 loudness.
- Licence Apache-2.0, commercial use allowed.
