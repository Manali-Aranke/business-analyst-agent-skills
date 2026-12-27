# Business requirements: instant transfers

Version 1.1, 27 March 2026. Owner: Business analyst. Status: for sign-off.

## In scope

Sending, receiving and tracking instant transfers in the app and on the website.

## Out of scope

Scheduled transfers stay on the overnight service in this release. Transfers outside the country.

## Requirements

- BR-01 An instant transfer reaches the other bank within 10 seconds of the customer pressing Send. (G-1)
- BR-02 The customer sees the name on the receiving account before sending, and is warned if it doesn't match. (G-3)
- BR-03 One transfer can be up to £25,000. (G-1)
- BR-04 Every transfer is checked for fraud before money leaves the account. (G-2)
- BR-05 If the other bank isn't available, the customer can choose to wait or to cancel. A transfer that waits is sent as soon as the other bank is back, for up to 24 hours. (G-2)
- BR-06 The customer can see whether a transfer was sent, is waiting or was refused, and why. (G-3)
- BR-07 A customer who paid the wrong person can ask for the money back in the app. The request goes to the other bank within one working day. (G-3)
- BR-08 The service is up 99.95% of the time, measured each month. (G-1)
