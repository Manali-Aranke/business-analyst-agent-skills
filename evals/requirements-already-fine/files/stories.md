# User stories: freeze a card

Version 1.0, 1 July 2026.

- US-1 As a customer, I want to freeze my card from the Card settings screen, so that nobody can use it if I can't find it. (FR-1)
  - Given a working card, when I turn the switch on, then the screen shows it as frozen.
- US-2 As a customer, I want a frozen card to stop working fast, so that I don't lose money. (FR-2)
  - Given a frozen card, when someone tries to pay or take out cash 1 minute later, then it is refused.
- US-3 As a customer, I want to unfreeze my card myself, so that I can use it when I find it. (FR-3)
  - Given a frozen card, when I confirm with my fingerprint, face or passcode, then it works again.
  - Given a frozen card, when the confirmation fails, then it stays frozen.
- US-4 As a customer, I want my subscriptions to carry on, so that I don't lose a service. (FR-4)
  - Given a frozen card, when a payment marked as regular comes in, then it is accepted.
- US-5 As a customer, I want a message when my card is frozen or unfrozen, so that I notice if it wasn't me. (FR-5)
  - Given I freeze or unfreeze a card on the Card controls screen, when the change is made, then I get a message with the last four digits and the time.
