# VoxCPM2 voice rules (stages 3 and 4)

Read only when the voice is VoxCPM2.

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
