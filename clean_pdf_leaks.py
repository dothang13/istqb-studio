import os
import re
import json

OUT_DIR = r"Cuoi_Ky\He_Thong_On_Thi_ISTQB"
JSON_PATH = os.path.join(OUT_DIR, "questions_data.json")
JS_PATH = os.path.join(OUT_DIR, "questions_data.js")

LEAK_PATTERNS = [
    r"\bRelease\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s*202\d\b",
    r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{1,2},\s*202\d\b",
    r"\b0?\d{1,2}/0?\d{1,2}/202\d\b",
    r"\b(?:ngày\s+)?\d{1,2}\s+tháng\s+(?:\d{1,2}|Một|Hai|Ba|Tư|Năm|Sáu|Bảy|Tám|Chín|Mười|Mười Một|Mười Hai)(?:\s*,)?\s*(?:năm\s+)?202\d\b",
    r"\bVersion\s+1\.\d+\b",
    r"\bPage\s+\d+\s+of\s+\d+\b",
    r"©\s*International Software Testing Qualifications Board",
    r"International Software Testing Qualifications Board",
    r"Certified Tester,\s*Foundation Level",
    r"Sample Exams?\s+set\s+[A-D]",
    r"Sample Exam\s*[–-]\s*(?:Questions|Answers)",
    r"Copyright ASTQB,\s*All Rights Reserved",
]

COMBINED = re.compile("|".join(LEAK_PATTERNS), re.I)


def clean_str(s):
    if not s:
        return s
    cleaned = COMBINED.sub("", s)
    # Clean leftover double spaces or dangling punctuation at end/start
    cleaned = re.sub(r"[ \t]{2,}", " ", cleaned)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    cleaned = cleaned.strip()
    return cleaned


def main():
    with open(JSON_PATH, encoding="utf-8") as f:
        qs = json.load(f)

    hits = []
    for q in qs:
        for field in ["stem", "stem_vi", "explanation", "explanation_vi"]:
            val = q.get(field) or ""
            if COMBINED.search(val):
                hits.append((q["id"], field, COMBINED.findall(val)))
                q[field] = clean_str(val)

        for o in q["options"]:
            for of in ["text", "text_vi"]:
                val = o.get(of) or ""
                if COMBINED.search(val):
                    hits.append((q["id"], f"opt_{o['key']}_{of}", COMBINED.findall(val)))
                    o[of] = clean_str(val)

        # Also clean kw_answer or kw_stem if any leaked date got picked as keyword!
        for kf in ["kw_stem", "kw_answer"]:
            if q.get(kf):
                q[kf] = [clean_str(k) for k in q[kf] if not COMBINED.search(k)]

    print(f"Cleaned {len(hits)} PDF header/date leaks across all 610 questions:")
    for h in hits:
        print(" ", h)

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(qs, f, ensure_ascii=False, indent=2)

    with open(JS_PATH, "w", encoding="utf-8") as f:
        f.write("window.ISTQB_QUESTIONS = ")
        json.dump(qs, f, ensure_ascii=False, indent=2)
        f.write(";\n")


if __name__ == "__main__":
    main()
