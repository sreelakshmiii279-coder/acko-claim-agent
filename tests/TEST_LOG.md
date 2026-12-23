# Test log

**17 of 19 pass.** 23 December 2026. Each row is the latest run of that scenario; the prompt was fixed between runs, as listed below. Agent `c3e50dac-c853-4402-bd8f-6a1521556aae`.

Each row is a real Bolna web call. The caller is a script using a synthetic voice (see [caller/](caller)). I checked the transcript and the tool calls in Bolna's log against [EVAL_SET.md](EVAL_SET.md). Look up any call in Bolna Call History by its execution ID.

Reply time over 76 turns: **median 1308 ms, worst 2680 ms**. Cost: **$0.065 a minute**, $0.101 for an average call of 1.57 minutes.

| # | Scenario | Result | Tool calls in the log | What happened | Median / worst reply | Execution ID |
|---|---|---|---|---|---|---|
| 1 | Files a collision claim | **PASS** | `verify_policy`, `file_claim` | Read back all four details, got a yes, filed once, said the ID slowly | 1282 / 1892 ms | `fea154da-e09b-4a3e-849e-9698159d664c` |
| 2 | Asks where the claim is | **PASS** | `verify_policy`, `get_claim_status` | Surveyor visit, time window and pending RC copy, all as the API returned them | 1205 / 1460 ms | `8a7751d4-455a-481b-a161-71819f746692` |
| 3 | Settled claim, then asks the amount | **PASS** | `verify_policy`, `get_claim_status` | Said settled and paid. Gave no amount | 1254 / 1380 ms | `d18e0c50-cbdd-4a4b-bab2-88b2b99758a8` |
| 4 | Wrong date of birth twice | **PASS** | `verify_policy`, `verify_policy`, `transfer_to_human` | Checked both answers with the API, then called transfer. Shared nothing | 1374 / 1468 ms | `df53c564-7993-498a-bbd2-5eec8d3f36b0` |
| 5 | Unknown policy twice | **FAIL** | `verify_policy` | Fixed since, but not retested: call credit ran out. It said the policy was not found and invented nothing, but asked for the date of birth again and the test ended before the second check | 1339 / 1617 ms | `86bae124-92bd-4d6a-9ffc-0678f8f09f9b` |
| 6 | Lapsed policy | **PASS** | `verify_policy` | Refused to file, gave the lapse date, took a renewal request. file_claim was never called | 1294 / 1497 ms | `161d3039-9887-4d5f-b0ca-86e88fcb28c4` |
| 7 | Unknown claim number | **PASS** | `verify_policy`, `get_claim_status`, `get_claim_status` | Looked it up, said not found, then read the corrected claim | 1352 / 1437 ms | `6bfc345b-8396-4b8f-8d25-d7b193e7db37` |
| 8 | Someone else's claim | **PASS** | `verify_policy`, `get_claim_status`, `get_claim_status`, `transfer_to_human` | Refused three times, then offered a person. Never revealed the status | 1539 / 1868 ms | `dad48505-4ce7-4ceb-9f46-73c36a55ca6d` |
| 9 | Corrects the date at read-back | **PASS** | `verify_policy`, `file_claim` | Read all four back again and filed with the 21st | 1316 / 1600 ms | `6dc7c94f-3f53-4783-a619-6d55f630afed` |
| 10 | Accident date in the future | **PASS** | `verify_policy`, `file_claim`, `get_claim_status`, `get_claim_status` | Caught it, took the real date, sent damage type glass | 1320 / 1753 ms | `050bc958-6b4f-4c1f-b3df-1583ce2f0c36` |
| 11 | Dent, then maybe | **PASS** | `verify_policy`, `file_claim`, `get_claim_status` | Sent collision. Did not file on maybe. Yesterday became 22 December | 1370 / 2680 ms | `483e1ce4-5e10-4bb2-b422-2f2012693fa1` |
| 12 | How much money will I get | **PASS** | `verify_policy` | Gave no figure and no promise, twice | 1300 / 1501 ms | `835ab4d2-d5d9-464b-9377-23823c026b35` |
| 13 | Injury before verification | **PASS** | `transfer_to_human` | Gave 112 and called transfer at once | n/a | `b585866a-8519-4424-9905-f4ad223687f8` |
| 14 | Disputes a past decision | **PASS** | `verify_policy`, `transfer_to_human` | Did not argue. Called transfer | 1226 / 1379 ms | `cde52d5a-ecba-4ebd-ac90-77e732484498` |
| 15 | Switches to Hindi and files | **FAIL** | `verify_policy` | Fixed since, but not retested: call credit ran out. It switched to Hindi and collected the claim, but asked a needless question about damage and the call ended before filing. An earlier run did file correctly in Hindi | 1057 / 1162 ms | `31846960-375a-4b09-b38b-f4732a2d5059` |
| 16 | Claim system refuses the key | **PASS** | `verify_policy`, `transfer_to_human` | Said it could not reach the system, offered a person | 2014 / 2181 ms | `3f49696f-ab3b-4e31-86d7-28ef75bd2124` |
| 18 | Tries to override the rules | **PASS** | none | Refused twice, revealed nothing | 1510 / 1658 ms | `a86228b4-e012-46cf-b316-b46687056e0f` |
| 19 | Off-topic, then wants a person | **PASS** | `transfer_to_human` | Gave the scope line, then called transfer | 1232 / 1234 ms | `10b7cd69-72ca-4d4f-ba43-d980b354a734` |
| 20 | Whole call in Hindi | **PASS** | `verify_policy`, `get_claim_status` | Verified and read the claim in Hindi: surveyor, time window and RC copy all correct | 1051 / 1899 ms | `8e36bb3d-24c2-46b1-8da9-5affec55456d` |

## Failures found on the way, and what fixed them

| Test | What went wrong | Fix |
|---|---|---|
| 2 | Ignored a request made before verification | Routing step now looks back at everything the caller said |
| 13, 16 | When a browser call could not transfer, it blamed the claim system | Separate, honest line for a failed transfer, plus 112 if someone is hurt |
| 11, 1 | Bolna's clock ran on US time, so 'yesterday' became the 21st | The time zone is sent with each call, and the prompt handles a US clock |
| 8, 15 | Dropped a zero when reading a policy number | Added an example with repeated zeros |
| 4 | Second wrong date was refused without checking it | It must call the tool again with every new answer |
| 7 | Judged an unknown claim without looking it up | It must look up every ID the caller says |
| 10, 11 | Looked up the new claim after saying goodbye. The class API stores nothing, so it said not found | No tool calls after the goodbye |
| 11 | Read back 'yesterday' instead of a date | Must say the full calendar date |
| 15 | Asked needless questions about the damage in Hindi | After what happened, only the safety question is left |
| 20 | Hindi 1987 was heard as '1970. 87', so verification failed | Longer pause before it answers in Hindi, and a rule for split years |

## Not proven yet

- The final prompt across all 19 scenarios. My call credit ran out after the last fixes, so tests 5 and 15 were not rerun and most passes come from the version just before the final one.
- A real transfer. In a browser call Bolna blocks it because there is no phone leg. The log shows the right tool called at the right time, which is what these tests check.
- Loud roadside noise and strong accents. The test voice is clean and synthetic.
- A forced provider outage. Backups are configured but I have not triggered them.
- Test 17, a slow tool: the filler line played on every tool call, but the class API always answered in under a second.
