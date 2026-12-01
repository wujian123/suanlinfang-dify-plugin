# SuanLinFang AI Capabilities for Dify

AI image generation & editing, speech-to-text, text-to-speech and document
OCR for [Dify](https://dify.ai) workflows and agents, backed by the
[SuanLinFang](https://suanlinfang.cn) API. One provider, thirteen tools,
bring your own SuanLinFang API key.

Source repository: <https://github.com/wujian123/suanlinfang-dify-plugin>

## Connection requirements

- A SuanLinFang account and API key (create one at
  [suanlinfang.cn](https://suanlinfang.cn/consume-web/api-keys.html);
  new users can claim a CNY 5 trial credit after binding a phone number).
- Outbound access from the Dify plugin runtime to `https://suanlinfang.cn`
  (all API calls) and presigned `*.aliyuncs.com` object-storage URLs
  (large-file uploads and result downloads).

## Features

- **Image generation** — text-to-image and image-to-image (edit) in a
  single call: `generate_image` submits the task, waits in place and
  returns a presigned download link; 1024×1024 PNG, model auto-selected
  by default, live model prices via `list_image_models`.
- **Speech-to-text** — short audio (≤3 min / 20MB) synchronously; long
  audio tasks up to 2 hours / 500MB with 180s segmentation and stitching.
  Auto language detection (Mandarin, English, 22 Chinese dialects) and
  hotword biasing for proper nouns.
- **Text-to-speech** — multi-voice synthesis; text up to 200,000 characters
  via async tasks (500-char chunked, short and long text share this single
  submit path; batch status query for up to 100 tasks in one call).
- **Document OCR** — whole scanned PDFs up to 500 pages
  (standard/accurate tiers; accurate tier accepts custom prompts) —
  jobs too large to feed through an agent's own vision; single-image
  recognition is left to the agent itself.

## Setup

1. Register at [suanlinfang.cn](https://suanlinfang.cn) (new users can
   claim a CNY 5 trial credit after binding a phone number) and create an API key at
   [API Keys](https://suanlinfang.cn/consume-web/api-keys.html).
2. In Dify, install this plugin and paste the key (starts with `nk-`)
   into the provider credentials. The key is validated with a read-only
   request (`GET /v1/tts/voices`) that is not billed.

## Usage

Every tool returns a JSON artifact for chaining in Workflow nodes.

- `generate_image` submits and waits in one call (default max 120s,
  adjustable 10~300); on timeout it returns a `taskNo` — continue with
  `get_image_task`.
- Sync tools (`transcribe_audio`, `list_tts_voices`)
  return results directly.
- Other task tools (`submit_*` / `get_*` pairs) return a `taskNo`; poll
  with the matching `get_*` tool every 10-30 seconds until `status` is
  `success`/`failed`.

## Billing

Billed to your SuanLinFang account by usage: image generation per image
(model-tiered); STT per hour of audio; TTS per character; document OCR
per page — all at live prices (call `list_models` for current numbers
instead of memorizing them). Failed requests are not billed.

## Privacy

See [PRIVACY.md](PRIVACY.md). The plugin sends only the inputs required
by each tool (audio/image/PDF URLs, text, question sets) to
`suanlinfang.cn`; the API key stays in your Dify workspace and is never
logged.
