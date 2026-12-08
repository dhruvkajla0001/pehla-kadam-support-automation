"""
Beep support inbox classifier.
Usage:
    python classify.py --input data/support_messages_200.csv --output outputs/support_results.csv

This is a transparent, deterministic keyword/rule workflow. It does not call an LLM
or send customer data to an external service. Review ambiguous/new wording manually.
"""
import argparse
import re
import pandas as pd


SAMPLE_REPLIES = {
    "M010": "Aapka amount debit hua hai lekin course open nahi hua, toh please apna UPI transaction ID share karein. Eligible failed payments ka auto-reversal 5–7 working days mein hota hai; instant refund ka promise nahi kar sakte.",
    "M012": "Agar purchase ko 7 din se kam hue hain aur aapne course ka 30% se kam dekha hai, toh aap full refund ke eligible hain. Please confirm karein ki course ka kitna hissa watch kiya hai.",
    "M005": "Congratulations on passing the final test. Certificate 24 hours ke andar issue ho jata hai. Agar 24 hours ke baad bhi nahi mila, please apna registered email ya mobile number share karein.",
    "M006": "Aapko login OTP nahi mil raha hai, samajh gaya. Please apna registered mobile number ya email ID share karein, taaki issue check kiya ja sake.",
    "M031": "Please tell us which course you purchased and what you see when you try to open it. We can then help check the course-access issue.",
    "M001": "Spoken English course ki price Rs 249 hai. Abhi koi discount code available nahi hai aur EMI option bhi nahi hai.",
    "M002": "We do not guarantee jobs, placements or internships. The course is designed to help you build practical skills through learning and practice, and you receive a course certificate.",
    "M004": "Aapko unsubscribe kar diya gaya hai.",
    "M024": "Data Analytics Pro course ki price Rs 1,499 hai. EMI option available nahi hai aur abhi koi discount code bhi nahi hai.",
    "M022": "A certificate does not guarantee that companies will contact you or offer a job. The course provides skills, practice and a certificate to support your learning."
}

INTENTS = {
    "payment_failed", "refund_request", "certificate_not_received", "login_issue",
    "course_access", "price_question", "job_guarantee_question", "stop_messages"
}

RULES = [
    ("stop_messages", [
        r"\bstop\b", r"\bunsubscribe\b", r"\bremove my number\b",
        r"mat bhejo", r"stop sending"
    ]),
    ("payment_failed", [
        r"payment failed", r"transaction failed", r"amount gone",
        r"money debited", r"amount deducted", r"paisa kat",
        r"upi se pay", r"payment pending", r"paid 249 but it shows"
    ]),
    ("refund_request", [
        r"\brefund\b", r"return my money", r"cancel my order",
        r"bought by mistake", r"galti se buy"
    ]),
    ("job_guarantee_question", [
        r"placement guarantee", r"job guarantee", r"internship dilwa",
        r"course ke baad job", r"companies call me", r"job milegi"
    ]),
    ("certificate_not_received", [
        r"\bcertificate\b", r"test pass", r"completed course but certificate"
    ]),
    ("login_issue", [
        r"\botp\b", r"cannot login", r"can't login", r"login loop",
        r"forgot password", r"user not found", r"login karte hi logout",
        r"login ke liye"
    ]),
    ("price_question", [
        r"\bprice\b", r"\bdiscount\b", r"\bemi\b", r"mehenga",
        r"\b249\b", r"\b1499\b", r"\brs\b", r"₹"
    ]),
    ("course_access", [
        r"\bcourse\b", r"\bmodules?\b", r"\bvideos?\b", r"\baudio\b",
        r"\blessons?\b", r"app me", r"\baccess\b"
    ]),
]

def classify(message: str) -> str:
    text = str(message).lower()
    for intent, patterns in RULES:
        if any(re.search(pattern, text) for pattern in patterns):
            return intent
    raise ValueError(f"Unclassified message needs review: {message!r}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data/support_messages_200.csv")
    parser.add_argument("--output", default="outputs/support_results.csv")
    args = parser.parse_args()

    data = pd.read_csv(args.input)
    required = {"message_id", "message"}
    missing = required - set(data.columns)
    if missing:
        raise ValueError(f"Input is missing columns: {sorted(missing)}")

    data["intent"] = data["message"].apply(classify)
    data["draft_reply"] = data["message_id"].map(SAMPLE_REPLIES).fillna("")
    output = data[["message_id", "intent", "draft_reply"]]
    assert output["message_id"].is_unique
    assert set(output["intent"]).issubset(INTENTS)
    output.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"Classified {len(output)} messages.")
    print(output["intent"].value_counts().to_string())
    print(f"Output: {args.output}")
    print(f"Draft replies populated: {(output['draft_reply'] != '').sum()}")

if __name__ == "__main__":
    main()
