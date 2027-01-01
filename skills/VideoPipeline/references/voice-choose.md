# Voice chooser (stage 0) and provider basics (stage 4)

Read at stage 0, once. Voice comes from an external TTS chosen in the brief. After the choice read only that voice's file: `voice-phrasing.md` for Microsoft Thai neural or another non-Google, non-ElevenLabs voice, `voxcpm2.md` for VoxCPM2. Google and ElevenLabs need none.

## Chooser

Use a choice dialog, not free text. Every option shows what it needs and whether commercial use is allowed. Show only providers that support the script language (`language.md`, "Voices by language"); Microsoft Thai neural is Thai only.

**Step 1: provider**

| Option | Needs | Commercial use |
|--------|-------|----------------|
| Google Gemini TTS (newest model, never Lite) | API key or Google Cloud credentials | Yes, as a paid Google Cloud service. Confirm current terms (not checked in detail). Confirm th-TH in the live voice list. |
| ElevenLabs | API key | **Paid plans only.** The free plan has no commercial licence, and published free-plan audio must credit "elevenlabs.io" in the title. |
| Microsoft Thai neural (Niwat or Premwadee; the label never names a gender) | Voice and route from step 2 | **Only through Azure AI Speech.** The free edge-tts route has no official commercial terms: test or personal use only. |
| VoxCPM2 (local) | Nothing: no key, runs on your PC (slow on CPU) | **Yes.** Apache-2.0. Label the narration as AI-made. Clone only a voice you have the right to use. |

**Step 2: details** (a later dialog, only for the provider picked)
- Google or ElevenLabs: **always ask for the API key** (next section); never skip it, and use a follow-up dialog if this one is full. ElevenLabs: also ask the plan, paid or free. Then, before stage 1, choose the 2 provider voices and delivery styles that best fit this clip's topic, tone and audience, render one short sentence in the script language with each, and send them as **1 and 2**, saying which you would use and why. The user listens and decides (Other: any voice the provider lists). Never start the long run on a voice the user has not heard; add its name to the `voice` value and reuse that clip.
- Microsoft Thai neural: ask the **voice**, male (th-TH-NiwatNeural) or female (th-TH-PremwadeeNeural). Never preselect one or mark one recommended; record the chosen voice id. In the same dialog ask the route: "Azure AI Speech" (official; Azure key and region; commercial OK) or "edge-tts" (free; no key; test or personal only).
- VoxCPM2: ask the **voice character**: A adult man, B adult woman, C boy, D girl. Fit it to the topic and audience (a child voice rarely suits serious news). Right after this dialog render three candidates and the user listens and picks (`voxcpm2.md`).

**Step 3: commercial check.** For business use (the brief names a KPI or campaign) on a non-commercial or unconfirmed route, stop and say so. The user may switch voice or knowingly accept the risk; record which.

**Record in `brief.md`:** provider, route, plan, voice name (Google, ElevenLabs), voice character (VoxCPM2), key source (variable name only), commercial status (OK, NOT OK, unconfirmed). Never the key.

## Gemini TTS (Google TTS with emotion)

- **Model (H21):** the newest Gemini TTS that is not Lite: `gemini-3.8-flash-tts` when this was written (January 2027). Check the API's model list first and take a newer non-Lite one if there is one. Never a `lite` model. Record it in `brief.md` as `voice model: <id>`.
- Send the line as the text and the emotion in `speech_metadata.style` on the same part. An instruction written into the text gets read aloud (a 3 s line came out 14 s).
- An AI Studio key works with the Gemini TTS models, not with Cloud Text-to-Speech (HTTP 401).
- Compare each clip's length with the line's expected length; far longer means an instruction was spoken.

## API keys

Needed for Google TTS, ElevenLabs and the Azure route (`GOOGLE_TTS_API_KEY`, `ELEVENLABS_API_KEY`, `AZURE_SPEECH_KEY` with `AZURE_SPEECH_REGION`). Ask as soon as the provider is picked, before any other work.

**Cloud session** (claude.ai, no Terminal on the user's PC): skip steps 2 and 3. Do not ask for the key in chat. The user adds it in the cloud environment settings (Network secrets, or an environment variable, which needs a new session) and says when it is saved. Before Dialog 1, say which providers already have a key in this environment: adding one needs a new session. A missing or rejected key: ask the user to fix it in those settings, never post the command. A key pasted into the chat anyway: tell the user to revoke it after this video.

1. Check whether the variable exists, without printing it: `[bool][Environment]::GetEnvironmentVariable('<NAME>','User')`, or the process environment.
2. Post the entry command for that provider in a message, in a `powershell` block, so the user can run it in the Terminal. The input is hidden and the key never enters the chat:
   ```powershell
   [Environment]::SetEnvironmentVariable('<NAME>', [Net.NetworkCredential]::new('', (Read-Host 'Paste API key' -AsSecureString)).Password, 'User')
   ```
   On macOS or Linux the user exports the variable in their shell profile.
3. Ask: "Enter your <provider> API key." Options: "I saved it with the Terminal command (recommended)" and "It was already set". In the question text say the key can instead be pasted into **Something else** (the text field), and that a pasted key stays in the chat history. Never offer "I will paste it" as a button: a button has no text field.
4. Read the key in the voice step from the process environment or `[Environment]::GetEnvironmentVariable('<NAME>','User')` (a newly saved variable is not in the running app's environment). Run the 1-line test. No key or a rejected key: stop and repeat from step 2.

The command stores the key in plain text in the Windows user environment; set the variable to `$null` to remove it. A pasted key is for this session only: never write it into `brief.md`, `manifest.json`, `licence.md`, scripts, logs, commits or a README, never echo it, and suggest rotating it when the project ends. Google Cloud TTS normally uses a service account or application default credentials; if an API key fails, follow the user's Google Cloud setup.

## Provider behaviour

| Provider | Tone control | Hand phrase splitting | Notes |
|----------|--------------|-----------------------|-------|
| ElevenLabs | Emotion tag per line from the script; strongest emotion | No | |
| Google Gemini TTS | Style note per line (`speech_metadata.style`) | No | Newest non-Lite model only. |
| Microsoft Thai neural | Rate, pitch and volume per line (SSML prosody, or edge-tts flags) | **Yes** | edge-tts takes no custom SSML. Narrower emotional range: say so in the report. |
| VoxCPM2 | Style note per line (`voxcpm2.md`) | Commas in reading text | Free, CPU. |
| Other local or open-source | varies | **Yes** | Same as Microsoft Thai neural. |

**Natural delivery (H21).** Direct every line as talk to a friend: the script's emotion, relaxed pace, clear pronunciation. Use the style note, tag or pitch and rate controls, and keep the change moderate for shock, urgency, shouting or whispering. One take per line; no speech recognition.

ThonburianTTS is dropped unless the user asks again. Before the full run render one test sentence for the user to hear. Check every voice's licence before publishing and add "narration made with AI" to the description.
