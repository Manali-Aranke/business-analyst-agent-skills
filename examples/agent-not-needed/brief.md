# Automation brief: Invoice reminders

Status: Draft
Process owner: Finance Manager

Someone filters a spreadsheet each morning and sends reminders by hand, about 50 minutes a day. Dates, amounts, addresses and paid status are already in the accounting system and the three texts are fixed, so scheduled rules can do this. Check first whether the accounting system has built-in reminders. The account manager still makes the 45-day call. Last month 4 customers were reminded after paying; find the cause before go-live.

**No step here needs an AI agent.**

## Goal

| Measure | Today | Where today's figure comes from | Target |
|---|---|---|---|
| Minutes a day spent sending reminders | 50 | Time sheet, June | 5, for checking exceptions (proposed) |

## Who does what

| Step | Best done by | Why | Minutes today |
|---|---|---|---|
| S1 Pick the invoices due a reminder and send it, once a day | A fixed rule | Fixed dates, fixed texts and data already in the accounting system | 50 (Time sheet, June) |
| S2 Tell the account manager to ring | A fixed rule | A date and a status | Not known |
| S3 Ring the customer | A person | A conversation about an overdue debt | Not known |

## Fixed rules

- **S1** After the nightly bank update, for each unpaid invoice send reminder A 7 days before the due date, reminder B on the due date and reminder C 14 days after it, using the Legal-approved text
  - Safeguard: Read the paid status at the moment of sending, not from an earlier export
  - Safeguard: If the nightly bank update failed or is incomplete, send nothing and alert the Accounts team
  - Safeguard: Never send the same reminder twice for one invoice
  - Safeguard: Log every reminder; list failed or bounced emails for the Accounts team
  - Safeguard: Test with dummy invoices: each of the three dates, a paid invoice and a failed bank update
  - Safeguard: The Accounts team can pause sending
- **S2** If an invoice is still unpaid 45 days after its due date (to confirm), create a task for the account manager

## When to switch it off

- **When:** Any reminder goes to a customer whose payment was already recorded, or wrong reminders are sent (proposed)
- **Who:** Finance Manager, or anyone in the Accounts team

## Open questions

- For the Accounts team: for the 4 customers last month, when did they pay, when did the payment appear in the system, and when was the spreadsheet taken? A payment not yet recorded by the nightly update can still draw a reminder.
- For the Finance Manager: does the 45 days run from the due date?
- For the Finance Manager: should disputed or part-paid invoices be held back?
- For the dev team: can the accounting system schedule these reminders itself?
