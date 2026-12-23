# Asha, a motor claim voice agent for Acko

An inbound agent that verifies the policy holder, registers a claim or reads its status, in English or Hindi, and hands over to a person for an injury, a dispute or two failed checks. By Sreelakshmi Anilkumar, Section A, 23 December 2026.

- **19 of 19** test calls pass
- **1.3 s** median reply time
- **2.7 s** worst reply time
- **₹10** average test call, 1.6 minutes

## Where the reply time goes

- Hearing the caller finish (speech to text): **634 ms**
- Deciding the reply (language model): **675 ms**
- Starting to speak (text to speech): **100 ms**

Medians over 78 turns, from Bolna’s debug data. The wait splits almost evenly between making sure the caller has finished and the language model. A filler line covers tool calls, which take well under a second.

## What one call costs

- Measured rate: **$0.065 a minute, ₹6.0**
- Planned AI call, 2.5 minutes or more: **₹15**
- Human call: **₹95 (estimate)**

Web calls. Bolna’s price list includes telephony in its flat rate for India numbers. Rupees at 92.37 to the dollar.

## Business case

At 40,000 claim calls a month (estimate) and 50% finished without a person (estimate), Acko saves about **₹11.1 lakh a month** after ₹2.0 lakh for review and upkeep. A ₹10.0 lakh set-up cost (estimate) pays back in about 0.9 months. It breaks even at 21%. The buyer is the head of customer support. A 4-week pilot decides: go at 50% finished correctly without a person, stop below 35%, and stop at once if any claim is filed without a clear yes.

## Why this stack

- **Deepgram** for English: fast, and accepts key words such as POL and CLM.
- **Sarvam** for Hindi: built for Indian languages.
- **GPT-4.1 mini**: I tried GPT-4.1. It doubled the cost of a call and fixed nothing the prompt could not.
- **ElevenLabs**: one Indian voice that speaks both languages, so the caller does not hear a stranger after switching.

## If a provider goes down

- Speech to text: Deepgram and Sarvam back each other up.
- Language model: the same model on Azure.
- Text to speech: Sarvam Bulbul.
- Claim API: the agent apologises and offers a person.

The backups are saved on the agent. I have not forced a provider outage to test them.

## Limits I know about

- Each pass is that scenario’s latest run. The final prompt has not been run on all 19 in one go.
- A browser call cannot connect a transfer because it has no phone leg. The agent calls the right tool, then says a test line cannot ring a real person.
- The test caller has a clean synthetic voice. Heavy roadside noise is not proven.
- The class API has no message endpoint, so there is no Telegram action. It also stores nothing.
- At 10,000 calls a day I would move to India-hosted models, add a duplicate check on filing, and buy committed capacity.

Sources: FY26 net claims ₹1,270.7 crore, [Inc42](https://inc42.com/?p=557645). Agent cost ₹500 to ₹1,175 an hour, [MyOperator](https://myoperator.com/blog/ai-support-agent-vs-call-center-india-cost-2026) (a vendor; I used the low end). Exchange rate 18 Dec 2026, [MSEI](https://www.msei.in/markets/Currency/Historical-Data/RBIReferenceRateArchives.aspx). Prices: [Bolna](https://www.bolna.ai/docs/pricing/call-pricing). Volume estimate: half of claims cost is motor, ₹25,000 a claim, two calls each. Human call: 8 minutes at 70% occupancy. Student case study, not affiliated with Acko.

## In this folder

- [Prompt](prompt.md) and the [Hindi addition](prompt_hindi_addition.md)
- [Tool JSON](tools), four files. Keys are placeholders, filled in from a private file
- [Eval set](EVAL_SET.md), the list of test cases
- [Test log](TEST_LOG.md)
- [This note as a PDF](one-pager.pdf)
