# Requirements check: Freeze a card

The three documents line up: every business requirement (BR-1 to BR-4) is carried through to a functional requirement and a user story, the one-minute limit matches, and nothing was added without a requirement. One naming slip in US-5 is worth correcting.

## Documents compared

| | Document | Version | Numbered requirements |
|---|---|---|---|
| BRD | Business requirements | 1.3, approved 8 June 2026 | 4 |
| FRD | Functional requirements | 1.1, approved 22 June 2026 | 5 |
| Stories | User stories | 1.0, 1 July 2026 | 5 |

## Tidy up

| | Problem | Where | Change |
|---|---|---|---|
| F1 | **Mistake in the text.** US-5 calls the screen 'Card controls'. FR-1 and US-1 call it 'Card settings'. | Stories L15: "on the Card controls screen"<br>FRD L5: "The Card settings screen has a Freeze switch"<br>Stories L5: "from the Card settings screen" | In the US-5 acceptance criterion, change 'Card controls' to 'Card settings'. |

## How the requirements connect

| BRD | FRD | Stories |
|---|---|---|
| BR-1 A customer can freeze a card in the app at any time, and it stops working within 1 minute. | FR-1, FR-2 | US-1, US-2 |
| BR-2 A customer can unfreeze the card in the app after confirming with a fingerprint, face or ... | FR-3 | US-3 |
| BR-3 Regular payments such as subscriptions still go through while the card is frozen. | FR-4 | US-4 |
| BR-4 The customer gets a message each time a card is frozen or unfrozen. | FR-5 | US-5 |
