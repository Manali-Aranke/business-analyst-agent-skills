# Card payments: business and functional requirements

Wrenfield Bank. Version 2.3, 30 April 2026.

## Business requirements

- BR-01 A customer can pay by holding a card or phone to the reader.
- BR-02 One contactless payment by card can be up to £50. Above that the customer uses the PIN.
- BR-03 After five contactless payments in a row, or £150 in total, the next one asks for the PIN.
- BR-04 A phone payment confirmed by fingerprint or face has no contactless limit.
- BR-05 A shop can refund up to £50 to a card without a receipt.

## Functional requirements

- FR-01 The reader accepts contactless cards and phones. (BR-01)
- FR-02 The system counts contactless payments and their total since the last PIN. At five payments or £150 it asks for the PIN and sets both back to zero. (BR-03)
- FR-03 The system refuses a contactless card payment above £50 and asks the customer to insert the card. (BR-02)
- FR-04 A phone payment that carries a fingerprint or face confirmation skips the limit check. (BR-04)
- FR-05 The payment list shows the shop's name, the amount and the time. (BR-01)
- FR-06 The refund screen asks for a receipt number when the refund is above £50. (BR-05)
