# Functional requirements: freeze a card

Version 1.1, approved by the Head of Cards on 22 June 2026.

- FR-1 The Card settings screen has a Freeze switch for each card. (BR-1)
- FR-2 When a card is frozen, new card payments and cash withdrawals are refused within 1 minute. (BR-1)
- FR-3 Turning the switch off asks for a fingerprint, face or passcode. If that fails, the card stays frozen. (BR-2)
- FR-4 While a card is frozen, payments that the shop marks as regular are accepted. (BR-3)
- FR-5 The app sends a message when a card is frozen and when it is unfrozen, with the last four digits of the card and the time. (BR-4)
