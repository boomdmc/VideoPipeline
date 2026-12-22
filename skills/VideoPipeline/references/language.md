# Script language (chosen at stage 0, used at stages 2, 3, 4, 7)

One language per video: **Thai (th)**, **English (en)** or **Chinese (zh, Mandarin, Simplified)**. Ask it first at stage 0, in the same dialog round, because the voice options depend on it. Write a line `language: th` (or `en`, `zh`) in `00_brief/brief.md`; `gate.py` reads it (default th). A second language is a new run from stage 2 (facts are reusable).

Facts stay in their source language in `facts.md`. The script is written in the chosen language from them. A number, name or date is never changed in translation.

| | Thai | English | Chinese |
|---|---|---|---|
| Reading (stage 3) | No digits, no Latin letters. Numbers, years (Buddhist Era), %, acronyms, names in Thai spoken form. | No digits: numbers, years and % written as words ("twenty twenty-six"). Latin letters allowed. No Thai or Chinese characters. | No Latin letters: names and acronyms in Chinese characters. Digits allowed. No Thai letters. |
| Subtitle line limit | 44 display chars (marks not counted) | 42 | 18 characters |
| Font | Sarabun | Brand font or a clean sans | Noto Sans SC or a brand CJK font |
| Phrase splitting by hand | Microsoft Thai neural or other local voices: yes (`voice-phrasing.md`); VoxCPM2: commas only (`voxcpm2.md`) | Not needed for Google, ElevenLabs | Not needed |
| Check by ear | Names, tone marks, word breaks | Names, acronyms | Polyphonic characters, numbers, names |

Map labels, graphics and on-screen text follow the same language and font. Never fall back to a font without the glyphs.

## Voices by language

Show only providers that support the chosen language.

| Provider | Thai | English | Chinese |
|---|---|---|---|
| Microsoft Thai neural (th-TH-NiwatNeural male, th-TH-PremwadeeNeural female) | Yes | No | No |
| VoxCPM2 | Yes | Yes | Yes (README lists 30 languages incl. all three) |
| Google TTS (Chirp 3 HD) | Confirm th-TH in the live list | Yes (en-US) | Confirm a Mandarin (cmn-CN) voice in the live list |
| ElevenLabs | Not confirmed: check the live language list | Yes | Yes (Multilingual v2) |

Checked in December 2026; lists change, so open the provider's current list before offering an option marked "confirm".

## Engines by language

Engine docs are mostly Indonesian (bang-motion), Chinese (weilanx) and English (cartoon-3d-short); none documents Thai. For Thai add a Thai font and handle the missing spaces (see `build-method.md`). weilanx is strongest for Chinese; its subtitle limits (18 characters) match the Chinese row above.
