# Asha: a motor claim voice agent for Acko

An inbound voice agent on Bolna. It verifies a policy holder, registers a motor claim or reads its status, in English or Hindi, and hands over to a person for an injury, a dispute or two failed checks.

Student case study for Mesa School (MRS #4, 23 December 2026). Mock API and mock data. Not affiliated with or endorsed by Acko.

- **Call it:** https://sreelakshmiii279-coder.github.io/acko-claim-agent/
- **Pitch deck:** https://sreelakshmiii279-coder.github.io/acko-claim-agent/deck.html
- **One-page note:** https://sreelakshmiii279-coder.github.io/acko-claim-agent/one-pager.html
- **Bolna agent ID:** `4be2d1ef-f42a-44a9-bdb9-0b6cc586fc59`

## What is in here

| Path | What it is |
|---|---|
| [submission/](submission) | Everything the brief asks for in one folder: one-page note, prompt, tool JSON, test log |
| [agent/prompt.md](agent/prompt.md) | The system prompt. [prompt_hi.md](agent/prompt_hi.md) is added when the call is in Hindi |
| [agent/tools/](agent/tools) | One JSON file per tool: `verify_policy`, `get_claim_status`, `file_claim`, `transfer_to_human` |
| [agent/config.json](agent/config.json) | Models, voices, fallbacks, languages, timing |
| [scripts/deploy.py](scripts/deploy.py) | Creates or updates the Bolna agent from these files |
| [tests/EVAL_SET.md](tests/EVAL_SET.md) | The test cases |
| [tests/TEST_LOG.md](tests/TEST_LOG.md) | Results, with failures and fixes |
| [tests/caller/](tests/caller) | An automated caller that holds real voice calls with the agent |
| [docs/](docs) | The public call page, deck and one-page note |

## Architecture

```mermaid
flowchart LR
  C([Caller<br/>browser or phone]) <--> B[Bolna call engine]
  B --> STT["Speech to text<br/>EN: Deepgram Nova-3<br/>HI: Sarvam Saaras v4<br/>each backs up the other"]
  STT --> LLM["Language model<br/>OpenAI GPT-4.1 mini<br/>backup: same model on Azure"]
  LLM --> TTS["Text to speech<br/>ElevenLabs Flash v2.5<br/>backup: Sarvam Bulbul v3"]
  TTS --> B
  LLM -- "verify_policy · GET /policies" --> API[(Mesa sandbox<br/>claim API)]
  LLM -- "get_claim_status · GET /claims" --> API
  LLM -- "file_claim · POST /claims<br/>only after a clear yes" --> API
  LLM -- "transfer_to_human<br/>injury, dispute, two failed checks" --> H([Human colleague])
  B --> LOG[(Bolna call log<br/>transcript, latency, cost)]
```

## Set it up

You need Python 3.10 or later and a Bolna account. No packages are needed to deploy.

1. Copy `.env.example` to `.env`. Fill in your Bolna key, the class API key and a transfer number.
2. Run `python scripts/deploy.py`. It creates the agent and saves its ID to `.env`. Run it again to update.
3. To run the voice tests: install Chrome, `pip install edge-tts`, then `npm install` in `tests/caller`. Run `python scripts/deploy.py --badkey` once for test 16. Then `python tests/caller/make_audio.py` and `node tests/caller/run.mjs 1 2 3`.

No secret is in this repo. The `pk_` key on the call page is a public web-call key, made to sit in a page. It works only from this site's address and has daily limits.

## Known limits

- A browser call has no phone leg, so Bolna cannot connect the transfer there. The agent calls the right tool, then says honestly that it could not connect.
- The class API stores nothing: a filed claim cannot be looked up afterwards.
- The main assessment brief mentions a Telegram action through a sandbox notify endpoint. The Acko pack documents three endpoints and none of them sends messages, so I did not invent one.
- The automated caller uses clean synthetic speech. It does not prove behaviour in heavy roadside noise.
