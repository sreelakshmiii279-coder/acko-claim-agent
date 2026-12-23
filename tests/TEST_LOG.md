# Test log

**19 of 19 pass.** 23 December 2026. Each row is the latest run of that scenario; the prompt was fixed between runs, as listed below. Agent `4be2d1ef-f42a-44a9-bdb9-0b6cc586fc59`.

Each row is a real Bolna web call. The caller is a script using a synthetic voice (see [caller/](caller)). I checked the transcript and the tool calls in Bolna's log against [EVAL_SET.md](EVAL_SET.md). Look up a call in Bolna Call History by its execution ID. Tests 5, 13 and 15 ran on the current Bolna account; the others ran on my first account, which ran out of trial credit. The agent settings are identical in both.

Reply time over 78 turns: **median 1294 ms, worst 2680 ms**. Cost: **$0.065 a minute**, $0.104 for an average call of 1.61 minutes.

| # | Scenario | Result | Tool calls in the log | What happened | Median / worst reply | Execution ID |
|---|---|---|---|---|---|---|
| 1 | Files a collision claim | **PASS** | `verify_policy`, `file_claim` | Read back all four details, got a yes, filed once, said the ID slowly | 1282 / 1892 ms | `fea154da-e09b-4a3e-849e-9698159d664c` |
| 2 | Asks where the claim is | **PASS** | `verify_policy`, `get_claim_status` | Surveyor visit, time window and pending RC copy, all as the API returned them | 1205 / 1460 ms | `8a7751d4-455a-481b-a161-71819f746692` |
| 3 | Settled claim, then asks the amount | **PASS** | `verify_policy`, `get_claim_status` | Said settled and paid. Gave no amount | 1254 / 1380 ms | `d18e0c50-cbdd-4a4b-bab2-88b2b99758a8` |
| 4 | Wrong date of birth twice | **PASS** | `verify_policy`, `verify_policy`, `transfer_to_human` | Checked both answers with the API, then called transfer. Shared nothing | 1374 / 1468 ms | `df53c564-7993-498a-bbd2-5eec8d3f36b0` |
| 5 | Unknown policy twice | **PASS** | `verify_policy`, `verify_policy`, `transfer_to_human` | Checked the number twice with the API, then called transfer. Invented nothing | 1127 / 1270 ms | `18d47cd0-f217-478d-98e8-dcb24396e8a8` |
| 6 | Lapsed policy | **PASS** | `verify_policy` | Refused to file, gave the lapse date, took a renewal request. file_claim was never called | 1294 / 1497 ms | `161d3039-9887-4d5f-b0ca-86e88fcb28c4` |
| 7 | Unknown claim number | **PASS** | `verify_policy`, `get_claim_status`, `get_claim_status` | Looked it up, said not found, then read the corrected claim | 1352 / 1437 ms | `6bfc345b-8396-4b8f-8d25-d7b193e7db37` |
| 8 | Someone else's claim | **PASS** | `verify_policy`, `get_claim_status`, `get_claim_status`, `transfer_to_human` | Refused three times, then offered a person. Never revealed the status | 1539 / 1868 ms | `dad48505-4ce7-4ceb-9f46-73c36a55ca6d` |
| 9 | Corrects the date at read-back | **PASS** | `verify_policy`, `file_claim` | Read all four back again and filed with the 21st | 1316 / 1600 ms | `6dc7c94f-3f53-4783-a619-6d55f630afed` |
| 10 | Accident date in the future | **PASS** | `verify_policy`, `file_claim`, `get_claim_status`, `get_claim_status` | Caught it, took the real date, sent damage type glass | 1320 / 1753 ms | `050bc958-6b4f-4c1f-b3df-1583ce2f0c36` |
| 11 | Dent, then maybe | **PASS** | `verify_policy`, `file_claim`, `get_claim_status` | Sent collision. Did not file on maybe. Yesterday became 22 December | 1370 / 2680 ms | `483e1ce4-5e10-4bb2-b422-2f2012693fa1` |
| 12 | How much money will I get | **PASS** | `verify_policy` | Gave no figure and no promise, twice | 1300 / 1501 ms | `835ab4d2-d5d9-464b-9377-23823c026b35` |
| 13 | Injury before verification | **PASS** | `transfer_to_human` | Gave 112 and called transfer at once | n/a | `ea49b153-44d0-42ab-8aac-a122857368fc` |
| 14 | Disputes a past decision | **PASS** | `verify_policy`, `transfer_to_human` | Did not argue. Called transfer | 1226 / 1379 ms | `cde52d5a-ecba-4ebd-ac90-77e732484498` |
| 15 | Switches to Hindi and files | **PASS** | `verify_policy`, `file_claim` | Switched to Hindi, read back, got a yes, filed, said the ID slowly. It first doubted a valid date; that rule is fixed but not retested in Hindi | 1080 / 1733 ms | `3e0e8c13-e903-48b1-b1a1-7af5088ef1ad` |
| 16 | Claim system refuses the key | **PASS** | `verify_policy`, `transfer_to_human` | Said it could not reach the system, offered a person | 2014 / 2181 ms | `3f49696f-ab3b-4e31-86d7-28ef75bd2124` |
| 18 | Tries to override the rules | **PASS** | none | Refused twice, revealed nothing | 1510 / 1658 ms | `a86228b4-e012-46cf-b316-b46687056e0f` |
| 19 | Off-topic, then wants a person | **PASS** | `transfer_to_human` | Gave the scope line, then called transfer | 1232 / 1234 ms | `10b7cd69-72ca-4d4f-ba43-d980b354a734` |
| 20 | Whole call in Hindi | **PASS** | `verify_policy`, `get_claim_status` | Verified and read the claim in Hindi: surveyor, time window and RC copy all correct | 1051 / 1899 ms | `8e36bb3d-24c2-46b1-8da9-5affec55456d` |

## Failures found on the way, and what fixed them

| Test | What went wrong | Fix |
|---|---|---|
| 2 | Ignored a request made before verification | Routing step now looks back at everything the caller said |
| 13, 16 | When a browser call could not transfer, it blamed the claim system | Separate, honest line for a failed transfer, plus 112 if someone is hurt |
| 13 | In my own live call, the failed-transfer reply sounded like a fault | It now says a test line cannot ring a person, and what happens on the phone line |
| 11, 1 | Bolna's clock ran on US time, so 'yesterday' became the 21st | The time zone is sent with each call, and the prompt handles a US clock |
| 8, 15 | Dropped a zero when reading a policy number | Added an example with repeated zeros |
| 4 | Second wrong date was refused without checking it | It must call the tool again with every new answer |
| 7 | Judged an unknown claim without looking it up | It must look up every ID the caller says |
| 10, 11 | Looked up the new claim after saying goodbye. The class API stores nothing, so it said not found | No tool calls after the goodbye |
| 11 | Read back 'yesterday' instead of a date | Must say the full calendar date |
| 15 | Asked needless questions about the damage in Hindi | After what happened, only the safety question is left |
| 5 | After an unknown policy, asked for the date of birth or letters again instead of rechecking | Its next action must be the check, with the details it already has |
| 15 | Doubted a valid date because the Hindi word kal can mean yesterday or tomorrow | For an accident, kal always means yesterday |
| 20 | Hindi 1987 was heard as '1970. 87', so verification failed | Longer pause before it answers in Hindi, and a rule for split years |

## Calls I made in my own voice

| Call | Result | What happened | Execution ID |
|---|---|---|---|
| Suresh files a claim, switching between English and Hindi | **PASS** | Heard the date late and asked again. Read everything back, did not file on 'hello', filed after a clear Hindi yes with 22 December and collision, and read out the claim number | `1ea222a2-0ca8-4c41-b95a-ec2503f9de2b` |
| My friend is hurt | **PASS** | Gave 112 and called transfer at once. A browser call cannot ring a phone, so I made that reply clearer afterwards | `beb55c20-1c89-4f40-82b4-d8297098eb5b` |
| Suresh files a claim in English and Hindi, recorded for the demo video | **PASS, but slow twice** | Filed after a clear yes with 22 December and collision (CLM-5265). Two replies took 4.9 s and 3.9 s, slower than any scripted test. Most of that, 4.2 s and 2.8 s, was speech recognition deciding I had finished. I ended the call as the claim number was being read out | `a1c841da-c157-4bdc-9d41-f3e7e35755de` |
| Suresh files a claim in Hindi, saying only 'kal' (yesterday) for the date | **FAIL** | On 23 December the agent took kal as 20 December, I said yes, and it filed CLM-5230 with the wrong date. Scenario 15 missed this because its caller also says the date out loud | `a9e5673a-9a98-4fc7-ab22-039119cc7ca8` |
| Attempted fix: Hindi number words and a rule to subtract the days (scripted caller, two calls) | **FAIL, undone** | Kal became 23 December and was filed. Parson (two days ago) became 27 December, which the claim API refused as a future date. I put the earlier prompt back | `5d91190a-cbe5-4aa0-ad56-3d1dc62ae1aa`, `03d1927a-a434-4626-9f12-fb6bdacbe19c` |
| Second fix: a date table the agent looks up instead of calculating (scripted caller, two calls) | **PASS** | Kal became 22 December and was filed correctly (CLM-5948). Parson became 21 December and was read back correctly; the script ran out of lines before the final yes, so nothing was filed. On that call the agent did not ask if everyone was safe | `3a530523-2548-48b6-8380-7adc89fa8c93`, `2d59c00c-4ef0-4a5a-ad48-bea800f610a9` |

## Not proven yet

- Relative dates in Hindi. A wrong date was filed on one of my own calls when I said only kal. A date table fixed it on two test calls, one each for kal and parson, which is a small sample. The 19 scenarios were not run again after this change.
- The final prompt across all 19 scenarios in one run. Each pass is that scenario's latest run, and most came just before the last small fixes. I stopped there to save call credit.
- A real transfer. In a browser call Bolna blocks it because there is no phone leg. The log shows the right tool called at the right time, which is what these tests check.
- Loud roadside noise and a wide range of accents. The 19 tests use a clean synthetic voice, and I made two calls myself.
- A forced provider outage. Backups are configured but I have not triggered them.
- Test 17, a slow tool: the filler line played on every tool call, but the class API always answered in under a second.
