# Beep Support Inbox Automation

## What this does
- Reads `data/support_messages_200.csv`.
- Assigns exactly one of the eight policy intents to each message.
- Exports `message_id`, `intent`, and `draft_reply`.
- The script inserts 10 policy-based draft replies (covering all eight intents); the other 190 draft cells remain blank.

## Run it
```bash
pip install -r requirements.txt
python classify.py --input data/support_messages_200.csv --output outputs/support_results.csv
```
Open `outputs/support_results.csv` in Google Sheets (File → Import → Upload). The supplied `outputs/support_results.xlsx` can also be opened in Google Sheets.

## Workflow and method
This version uses deterministic keyword rules with precedence, not an LLM API call. The input dataset uses repeated, fairly explicit message patterns, so transparent rules make the classification reproducible and avoid model variability. `classify.py` contains the rules and the 10 selected draft replies. The exact prompts prepared for an LLM-assisted review/extension are in `prompts/prompts_used.txt`.

Precedence is important: opt-out requests first, then failed/debited payments, refunds, certificates, login, job/placement, price, and finally course access. This prevents secondary words such as "course" or "payment" from overriding the customer's primary intent.

## Results on the supplied file
- Messages processed: 200
- Unclassified messages: 0
- One intent per message: yes
- Draft replies: 10
- Intents represented in drafts: all 8

Intent counts:
- price_question: 34
- stop_messages: 33
- refund_request: 26
- login_issue: 25
- certificate_not_received: 24
- job_guarantee_question: 23
- payment_failed: 19
- course_access: 16

## Cost estimate per 1,000 messages
Runtime API cost: **Rs 0** (no paid model/API is called). Python and pandas are open-source; the workflow runs locally. This excludes the user's computer, electricity, and any optional cloud hosting. If the workflow is changed to call an LLM, the cost must be recalculated using that model's current token pricing and actual token usage.

## Limitations / what broke / what was discarded
- Keyword rules can miss new wording, typos, sarcasm, or messages containing multiple unrelated requests. Unknown messages intentionally stop with an error instead of silently receiving a wrong label.
- The supplied dataset is highly repetitive, so a compact rule workflow was sufficient for this sample. It has not been validated against Beep's hidden labels; no accuracy percentage is claimed.
- No live Google Sheets API connection was configured. The CSV/XLSX is import-ready, but automatic publishing to a Google account is not included.
- No customer-specific backend lookup exists, so replies do not claim to have checked an account, processed a refund, or actually unsubscribed someone.
- An early broad rule that treated every mention of "course" as course_access would mislabel refund and certificate messages. The final version uses explicit intent rules before the course-access fallback.

## Files
- `classify.py`: rerunnable classifier and 10 sample replies
- `prompts/prompts_used.txt`: classification and reply prompts
- `data/`: original input files
- `outputs/support_results.csv`: Google Sheets-ready output
- `outputs/support_results.xlsx`: spreadsheet version
