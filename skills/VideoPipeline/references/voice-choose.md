# Voice chooser (stage 0) and provider basics (stage 4)

Read at stage 0, once. Voice comes from an external TTS chosen in the brief. After the choice read only that voice's file: `voice-phrasing.md` for Microsoft Thai neural or another non-Google, non-ElevenLabs voice, `voxcpm2.md` for VoxCPM2. Google and ElevenLabs need none.

## Chooser

Use a choice dialog, not free text. Every option shows what it needs and whether commercial use is allowed. Show only providers that support the script language (`language.md`, "Voices by language"); Microsoft Thai neural is Thai only.

**Step 1: provider**

| Option | Needs | Commercial use |
|--------|-------|----------------|
| Google TTS (Chirp 3 HD or Gemini TTS) | API key or Google Cloud credentials | Yes, as a paid Google Cloud service. Confirm current terms (not checked in detail). Confirm th-TH in the live voice list. |
| ElevenLabs | API key | **Paid plans only.** The free plan has no commercial licence, and published free-plan audio must credit "elevenlabs.io" in the title. |
| Microsoft Thai neural (Niwat or Premwadee; the label never names a gender) | Voice and route from step 2 | **Only through Azure AI Speech.** The free edge-tts route has no official commercial terms: test or personal use only. |
| VoxCPM2 (local) | Nothing: no key, runs on your PC (slow on CPU) | **Yes.** Apache-2.0. Label the narration as AI-made. Clone only a voice you have the right to use. |

**Step 2: details** (a later dialog, only for the provider picked)
- Google or ElevenLabs: ask how the key is provided: "Already set as an environment variable (recommended)" or "I will paste it (this session only, never saved)" (the free-text field takes the key). ElevenLabs: also ask the plan, paid or free.
- Microsoft Thai neural: ask the **voice**, male (th-TH-NiwatNeural) or female (th-TH-PremwadeeNeural). Never preselect one or mark one recommended; record the chosen voice id. In the same dialog ask the route: "Azure AI Speech" (official; Azure key and region; commercial OK) or "edge-tts" (free; no key; test or personal only).
- VoxCPM2: ask the **voice character**: A adult man, B adult woman, C boy, D girl. Fit it to the topic and audience (a child voice rarely suits serious news). Right after this dialog render three candidates and the user listens and picks (`voxcpm2.md`).

**Step 3: commercial check.** For business use (the brief names a KPI or campaign) on a non-commercial or unconfirmed route, stop and say so. The user may switch voice or knowingly accept the risk; record which.

**Record in `brief.md`:** provider, route, plan, voice character (VoxCPM2), key source (variable name only), commercial status (OK, NOT OK, unconfirmed). Never the key.

## API keys

- **Environment variables:** `GOOGLE_TTS_API_KEY`, `ELEVENLABS_API_KEY`, `AZURE_SPEECH_KEY` with `AZURE_SPEECH_REGION`. Set once in PowerShell, then restart the app: `[Environment]::SetEnvironmentVariable("ELEVENLABS_API_KEY", "<your key>", "User")`
- Check a variable exists without printing its value.
- A key pasted into chat is in the transcript: use it for this session only, never write it into `brief.md`, `manifest.json`, `licence.md`, scripts, logs, commits or a README, never echo it, and suggest rotating it when the project ends.
- Google Cloud TTS normally uses a service account or application default credentials; if an API key fails, follow the user's Google Cloud setup.

## Provider behaviour

| Provider | Tone control | Hand phrase splitting | Notes |
|----------|--------------|-----------------------|-------|
| ElevenLabs | Tone tags per segment, strongest emotion | No | |
| Google TTS | Style prompt | No | Cheaper, good for news. |
| Microsoft Thai neural | SSML (Azure route) | **Yes** | edge-tts takes no custom SSML. |
| VoxCPM2 | Clone from a reference clip | Commas in reading text | Free, CPU. |
| Other local or open-source | varies | **Yes** | Same as Microsoft Thai neural. |

ThonburianTTS is dropped unless the user asks again. Before the full run test one sentence for quality, names, numbers and tone. Check every voice's licence before publishing and add "narration made with AI" to the description.
