# CR-2: contactless limit raised from £50 to £80

**CR-2, approved by the Card Risk Committee on 26 May 2026 for the July release, raises the limit for one contactless payment from £50 to £80. Six items need updating: BR-02, FR-03, US-03, HT-2, TC-04 and TC-05.**

| Item | Where | Now | Change to |
|---|---|---|---|
| BR-02 | requirements.md, line 8 | "can be up to £50" | "can be up to £80" |
| FR-03 | requirements.md, line 17 | "refuses a contactless card payment above £50" | "refuses a contactless card payment above £80" |
| US-03 | stories.md, line 5 | "when an amount is over £50" | "when an amount is over £80" |
| HT-2 (in-app help text) | stories.md, line 12 | "Paying more than fifty pounds?" | "Paying more than eighty pounds?" |
| TC-04 | test-cases.csv | Tap a card for £50.00: accepted without a PIN | Tap a card for £80.00: accepted without a PIN |
| TC-05 | test-cases.csv | Tap a card for £50.01: refused, asked to insert the card | Tap a card for £80.01: refused, asked to insert the card |

## Checked and unaffected
- **BR-05, FR-06, US-05, TC-08, TC-09:** their £50 is the limit for refunds without a receipt, a different rule. **Don't replace it.**
- **HT-3:** about refunds without a receipt and states no figure.
- **BR-03, FR-02, US-02, TC-03:** the PIN prompt after five payments or £150 is not part of CR-2.
- **TC-07:** uses three £50 payments to reach the £150 total. Each is still within the new limit, so the expected result holds.
- **BR-04, FR-04, US-04, TC-06:** phone payments confirmed by fingerprint or face have no contactless limit.
- **CR-1** (rejected) and **CR-3** (not yet decided) change nothing.

## Questions
- For the Card Risk Committee: should the £150 total stay as it is? With an £80 limit, two payments can reach £160, so the PIN would be asked on the third payment.
