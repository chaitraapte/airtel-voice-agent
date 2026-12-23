# No dead ends: an internet support voice agent

Asha answers "my internet is not working" calls in English and Hindi. She verifies the caller, finds the cause with live tools, and ends every call with one clear next step.

**[Call Asha in your browser](https://chaitraapte.github.io/airtel-voice-agent/)** · **[Pitch deck](https://chaitraapte.github.io/airtel-voice-agent/deck.html)** · [Test log](tests/TEST_LOG.md) · [Eval set](tests/EVAL_SET.md) · [One-page note](docs/ONE_PAGER.md)

Student project for MRS 4, Mesa School of Business. Mock API and mock accounts. Not affiliated with Airtel.

## How a call flows

```mermaid
flowchart TD
  A[Caller says internet is down] --> B[Ask mobile, read it back, ask last 4]
  B --> V{verify_account}
  V -- fails twice --> H
  V -- verified --> D{Data left?}
  D -- 0 GB --> D1[Say data is used up and plan date, offer a human]
  D1 -- accepts --> H
  D1 -- declines --> G
  D -- yes --> O{check_outage}
  O -- outage --> O1[Say cause and fix time]
  O -- none --> L{run_line_test}
  A -. asks for a human, or a tool fails twice .-> H
  L -- fault --> S[Read one self-fix, ask if it worked]
  L -- line ok --> Q{Still down?}
  S --> Q
  Q -- working --> G[Close]
  Q -- still down --> C{Summary read back. Clear yes?}
  C -- yes --> T[raise_ticket, read ID slowly]
  C -- no --> G
  H[Simulated transfer: I am transferring your call because...] --> H2[2-line summary] --> X[Call ends]
```

## Components

```mermaid
flowchart LR
  C[Caller: browser or phone] <--> B
  subgraph B[Bolna agent]
    STT[Speech to text<br/>Deepgram Nova-3<br/>backup Sarvam Saaras v4] --> LLM[Language model<br/>GPT-5.6 Luna<br/>backup Azure GPT-5.4 mini] --> TTS[Text to speech<br/>Sarvam Bulbul v4 Flash<br/>English and Hindi voices]
  end
  LLM <-->|HTTPS, class key| API[Mesa mock API<br/>accounts, outages,<br/>line-test, tickets]
```

## What is in this repo

| Path | What it is |
|---|---|
| [agent/prompt.md](agent/prompt.md) | System prompt. [prompt.hi.md](agent/prompt.hi.md) is added when the call is in Hindi |
| [agent/tools/](agent/tools) | Tool JSON for the 4 API tools |
| [agent/config.json](agent/config.json) | Models, voices, backups and call settings |
| [scripts/deploy.py](scripts/deploy.py) | Creates or updates the Bolna agent from `agent/` |
| [scripts/check_secrets.sh](scripts/check_secrets.sh) | Blocks a commit that contains a key or phone number |
| [tests/](tests) | Eval set, automated voice caller and test log |

## Set it up

1. Copy `.env.example` to `.env` and fill in `BOLNA_API_KEY` and `MESA_API_KEY`. `.env` is never committed.
2. Run `python3 scripts/deploy.py`. It needs only Python 3.
3. Optional: run `python3 tests/run_calls.py 1 2` to place test calls. This needs macOS and Chrome, and spends Bolna credit.

In the tool JSON, `${MESA_API_KEY}` is a placeholder. The deploy script fills it from `.env`.

## Choices worth knowing

- **`raise_ticket` was changed from the case text.** The original description also fired when a caller asked for a human. Now a request for a human goes to the transfer steps instead, never a ticket.
- **Transfer is simulated: announcement, then call end.** Asha says "I am transferring your call because <reason>", gives a 2-line summary (who, issue, what was tried) and the call ends after she finishes speaking. No phone is dialled and no person joins. The [call page](docs/index.html) ends the call: it waits until the announcement and summary have been spoken, then hangs up. Bolna's [prompt-based hangup](https://www.bolna.ai/docs/outbound/hangup-calls.md) is also switched on, but it did not end the call in two tests.
- **Deepgram instead of Sarvam for speech recognition.** Sarvam ended the caller's turn during a 0.18 second pause inside a phone number, so half the number was lost.
- **GPT-5.6 Luna instead of GPT-5.4 mini.** GPT-5.4 mini called `verify_account` with made-up last 4 digits before asking for them. We did not use GPT-4.1 mini because it shuts down on 31 December 2026.

## Known limits

- **Not ready for customers.** 6 of 17 scenarios have a passing call, but only 3 of those 6 with the current call flow. See the [test log](tests/TEST_LOG.md).
- Hindi calls have not passed yet: the phone number gains or loses a digit.
- The call end after a transfer works only on the call page. A call started from the Bolna dashboard ends after 60 seconds of silence instead.
- Transfer is simulated. A live version needs a phone line and Bolna's Transfer Call tool.
- The automated tests use clear synthetic voices, not noisy homes.
