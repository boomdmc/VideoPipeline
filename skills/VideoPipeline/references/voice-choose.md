# Voice chooser (stage 0) and provider basics (stage 4)

Read at stage 0, once. Claude cannot make voice itself; it comes from an external TTS chosen in the brief. After the choice, read only the file for that voice: `voice-phrasing.md` for Niwat or another non-Google, non-ElevenLabs voice, `voxcpm2.md` for VoxCPM2. Google and ElevenLabs need no extra file.

## Voice chooser

Ask with a choice dialog, not a free-text question. Every option shows what it needs and whether commercial use is allowed.

**Step 1: provider.**

| Option | Needs | Commercial use |
|--------|-------|----------------|
| Google TTS (Chirp 3 HD or Gemini TTS) | API key or Google Cloud credentials | Yes, as a paid Google Cloud service. Confirm the current Google Cloud terms (not checked in detail). Thai (th-TH) is supported by Chirp 3 HD. |
| ElevenLabs | API key | **Paid plans only.** The free plan has no commercial licence, and published free-plan audio must credit "elevenlabs.io" in the title. |
| Niwat (male voice, th-TH-NiwatNeural) | Route chosen in step 2 | **Only through Azure AI Speech.** The free edge-tts route has no official commercial terms, so treat it as test or personal use only. |
| VoxCPM2 (local) | Nothing: no key, runs on your own PC (slow on CPU) | **Yes.** Apache-2.0, free for commercial use. Label the narration as AI-made. Clone only a voice you have the right to use. |

**Step 2: details, depending on step 1.**
- Google or ElevenLabs: ask how the key is provided. Options: "Already set as an environment variable (recommended)" or "I will paste it (this session only, never saved)"; the free-text field takes the pasted key. For ElevenLabs also ask the plan: paid or free.
- Niwat: ask the route. "Azure AI Speech" (official; needs an Azure key and region; commercial use OK) or "edge-tts" (free; no key; test or personal use only).
- VoxCPM2: ask the **voice character** in a dialog, then the final voice is locked by listening to three candidates right after this dialog:

  | Option | Character |
  |--------|-----------|
  | A | Adult man |
  | B | Adult woman |
  | C | Boy |
  | D | Girl |

  Fit the character to the topic and audience (a child voice rarely suits serious news). Details and the A/B/C listening pick: `voxcpm2.md`.

**Step 3: commercial check.** If the video is for business use (the brief names a KPI or campaign) and the chosen route is non-commercial or unconfirmed, stop and say so. The user may switch voice, or knowingly accept the risk; record which.

**Record in `brief.md`:** provider, route, plan, voice character (VoxCPM2), key source (the variable name only) and commercial status (OK, NOT OK or unconfirmed). Never the key itself.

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
