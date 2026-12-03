import os
import re
import json
from collections import Counter

OUT_DIR = r"Cuoi_Ky\He_Thong_On_Thi_ISTQB"
JSON_PATH = os.path.join(OUT_DIR, "questions_data.json")
JS_PATH = os.path.join(OUT_DIR, "questions_data.js")

STOP_WORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "being",
    "have", "has", "had", "do", "does", "did", "will", "would", "shall",
    "should", "may", "might", "must", "can", "could", "to", "of", "in",
    "for", "on", "with", "at", "by", "from", "up", "about", "into", "over",
    "after", "beneath", "under", "above", "and", "or", "but", "if", "then",
    "else", "when", "where", "why", "how", "all", "any", "both", "each",
    "few", "more", "most", "other", "some", "such", "no", "nor", "not",
    "only", "own", "same", "so", "than", "too", "very", "that", "this",
    "these", "those", "which", "who", "whom", "what", "whose", "it", "its",
    "they", "them", "their", "we", "us", "our", "you", "your", "he", "him",
    "his", "she", "her", "following", "statements", "statement", "true",
    "false", "correct", "incorrect", "best", "describes", "describe",
    "example", "examples", "used", "using", "use", "make", "makes", "made",
    "given", "question", "option", "options", "select", "one", "two",
    "during", "between", "through", "before", "while", "because", "there",
    "here", "also", "just", "well", "as", "not", "been", "being", "having",
    "number", "need", "needed", "needs", "will", "should", "would", "could",
    "may", "might", "must", "can", "many", "much", "different", "new",
    "first", "last", "next", "part", "based", "related", "likely", "least",
    "more", "less", "than", "from", "into", "onto", "upon", "within", "without"
}

# Curated high-signal ISTQB CTFL v4.0 domain phrases (ordered longest first)
DOMAIN_PHRASES = [
    "equivalence partitioning", "boundary value analysis", "decision table testing",
    "decision table", "state transition diagram", "state transition table",
    "state transition testing", "state transition", "statement coverage",
    "branch coverage", "decision coverage", "white-box testing", "white-box",
    "black-box testing", "black-box", "experience-based", "error guessing",
    "exploratory testing", "checklist-based testing", "checklist-based",
    "collaborative user story", "acceptance criteria", "acceptance test-driven development",
    "behavior-driven development", "test-driven development", "three-point estimation",
    "planning poker", "wideband delphi", "estimation based on ratios",
    "metrics-based", "expert-based", "whole team approach", "whole team",
    "shift-left", "test pyramid", "testing quadrants", "entry criteria",
    "exit criteria", "definition of done", "definition of ready",
    "product risk", "project risk", "risk analysis", "risk assessment",
    "risk mitigation", "risk-based testing", "risk level",
    "confirmation testing", "regression testing", "maintenance testing",
    "impact analysis", "component testing", "component integration testing",
    "integration testing", "system testing", "system integration testing",
    "acceptance testing", "alpha testing", "beta testing", "usability testing",
    "performance testing", "security testing", "functional testing",
    "non-functional testing", "static testing", "dynamic testing",
    "static analysis", "informal review", "technical review", "walkthrough",
    "inspection", "perspective-based", "scenario-based", "ad hoc",
    "review initiation", "individual review", "communication and analysis",
    "fixing and reporting", "moderator", "facilitator", "scribe", "recorder",
    "review leader", "author", "test manager", "test execution",
    "test planning", "test monitoring", "test control", "test analysis",
    "test design", "test implementation", "test completion", "test summary report",
    "test progress report", "test completion report", "test charter",
    "session-based", "testware", "test basis", "test object", "test oracle",
    "test suite", "test case", "test script", "test condition", "test data",
    "test environment", "defect report", "anomaly report", "configuration management",
    "version control", "traceability", "pilot project", "test automation",
    "retrospective", "devops", "continuous integration", "quality assurance",
    "quality control", "debugging", "root cause", "failure", "defect", "error",
    "mistake", "pesticide paradox", "tests wear out", "absence-of-defects",
    "absence-of-errors", "defects cluster", "exhaustive testing",
    "early testing", "context dependent", "independence of testing",
    "cognitive bias", "prioritization", "additional coverage", "dependencies",
    "severity", "priority", "3 c's", "3 cs", "card, conversation, confirmation",
    "invest", "given/when/then", "stubs", "drivers", "retirement", "migration",
    "archiving", "extrapolation", "consensus", "likelihood", "impact",
    "checklist", "list", "tdd", "bdd", "atdd", "ci/cd", "roi", "sdlc"
]
DOMAIN_PHRASES = sorted(set(DOMAIN_PHRASES), key=lambda x: -len(x))


def extract_words(text):
    return re.findall(r"[a-zA-Z0-9][a-zA-Z0-9\-\/']*|[0-9]+(?:\.[0-9]+)?%?", text)


def find_exact_substring(text, phrase):
    """Find phrase in text (case-insensitive, word boundary) and return exact casing from text."""
    pat = re.compile(r"(?i)(?<![a-zA-Z0-9])" + re.escape(phrase) + r"(?![a-zA-Z0-9])")
    m = pat.search(text)
    return m.group(0) if m else None


def stem_word(w):
    w = w.lower().strip("-'")
    for suf in ("ations", "ation", "ments", "ment", "ings", "ing", "ities", "ity", "ies", "ied", "ed", "es", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def get_stem_keywords(stem, explanation=""):
    found = []
    stem_low = stem.lower()

    # 1. Domain phrases present in stem
    for ph in DOMAIN_PHRASES:
        exact = find_exact_substring(stem, ph)
        if exact:
            # avoid adding sub-phrase of an already found longer phrase
            if not any(exact.lower() in f.lower() for f in found):
                found.append(exact)
        if len(found) >= 2:
            break

    # 2. Look for ALL-CAPS emphasized words in stem (e.g. MOST, NOT, LEAST, FALSE, TRUE, RETIRE, LAST, TWO)
    caps = re.findall(r"\b(?:NOT|NEVER|LEAST|FALSE|LAST|RETIRE|ADDITIONAL|MINIMUM|MAXIMUM|TWO)\b", stem)
    for c in caps:
        if c.lower() not in [x.lower() for x in found]:
            found.append(c)

    # 3. If still < 1 keyword, pick most informative content n-gram from stem
    if not found:
        words = [w for w in extract_words(stem) if w.lower() not in STOP_WORDS and len(w) > 3]
        if words:
            found.append(words[0])
            if len(words) > 1:
                found.append(words[-1])

    return found[:3]


def is_unique_to_correct(phrase, correct_texts, wrong_texts):
    """Returns True ONLY if phrase appears in at least one correct option and in ZERO wrong options."""
    if not phrase or not phrase.strip():
        return False
    # If phrase starts/ends with alphanumeric, use word boundaries; otherwise use exact case-insensitive substring
    starts_alnum = phrase[0].isalnum()
    ends_alnum = phrase[-1].isalnum()
    pat_str = r"(?i)" + (r"(?<![a-zA-Z0-9])" if starts_alnum else "") + re.escape(phrase) + (r"(?![a-zA-Z0-9])" if ends_alnum else "")
    pat = re.compile(pat_str)
    in_correct = any(pat.search(ct) for ct in correct_texts)
    in_wrong = any(pat.search(wt) for wt in wrong_texts)
    return in_correct and not in_wrong


def get_unique_answer_keywords(q, stem_kws):
    """Find 100% unique discriminative keyword(s) for EACH correct option that appear in NO wrong option."""
    correct_opts = [o for o in q["options"] if o["key"] in q["correct"]]
    wrong_opts = [o for o in q["options"] if o["key"] not in q["correct"]]
    wrong_texts = [o["text"] for o in wrong_opts]

    stem_stems = {stem_word(w) for w in extract_words(q["stem"]) if w.lower() not in STOP_WORDS and len(w) >= 3}
    # Also split hyphenated stem keywords (e.g., checklist-based -> checklist, list, check)
    extra_stem_tokens = set()
    for sk in stem_kws:
        for part in re.split(r"[\s\-]+", sk.lower()):
            if len(part) >= 3:
                extra_stem_tokens.add(part)
                extra_stem_tokens.add(stem_word(part))
                if part == "checklist":
                    extra_stem_tokens.add("list")
    stem_stems |= extra_stem_tokens

    expl_low = (q.get("explanation", "") + " " + q.get("explanation_vi", "")).lower()

    results = []  # list of exact substrings from correct options (guaranteed unique vs wrong options)

    for copt in correct_opts:
        ctext = copt["text"]
        # If option is very short (e.g. a number, sequence, matching code like '1A, 2C, 3B, 4D' or '54.17 ± 7.5')
        if len(ctext) <= 32:
            if is_unique_to_correct(ctext, [ctext], wrong_texts):
                results.append(ctext)
                continue

        candidates = []

        # Priority 1: Domain phrase unique to this correct option
        for ph in DOMAIN_PHRASES:
            exact = find_exact_substring(ctext, ph)
            if exact and is_unique_to_correct(exact, [ctext], wrong_texts):
                score = 100 + len(exact)
                if exact.lower() in expl_low:
                    score += 30
                candidates.append((score, exact))

        # Priority 2: Word/2-gram in correct option that shares root/substring with stem AND is 100% unique vs wrong options
        words = extract_words(ctext)
        for i, w in enumerate(words):
            wl = w.lower()
            if wl in STOP_WORDS or len(wl) < 3:
                continue
            if is_unique_to_correct(w, [ctext], wrong_texts):
                w_stem = stem_word(w)
                score = 20 + min(len(w), 14)
                # Huge bonus if directly echoes a stem keyword (e.g. checklist -> list, executed -> execution)
                if w_stem in stem_stems or any(wl in st or st in wl for st in extra_stem_tokens if len(wl) >= 4 and len(st) >= 4):
                    score += 85
                # Bonus if explicitly mentioned in explanation
                if wl in expl_low:
                    score += 35
                # Try expanding to a clean 2-word phrase if adjacent word is also meaningful
                if i + 1 < len(words) and words[i + 1].lower() not in STOP_WORDS and len(words[i + 1]) >= 3:
                    bigram = f"{w} {words[i+1]}"
                    if find_exact_substring(ctext, bigram) and is_unique_to_correct(bigram, [ctext], wrong_texts):
                        b_score = score + 18
                        if bigram.lower() in expl_low:
                            b_score += 25
                        candidates.append((b_score, find_exact_substring(ctext, bigram)))
                candidates.append((score, w))

        # Priority 3: 2-word to 5-word exact spans from ctext unique to correct option (handles swapped order like 'decision coverage ... statement coverage')
        tokens = re.findall(r"\S+", ctext)
        if not candidates:
            for n in (2, 3, 4, 5):
                for i in range(len(tokens) - n + 1):
                    span = " ".join(tokens[i : i + n]).strip(".,;:()")
                    if len(span) < 4:
                        continue
                    if is_unique_to_correct(span, [ctext], wrong_texts):
                        score = 40 - n * 3 + (15 if span.lower() in expl_low else 0)
                        candidates.append((score, span))
                if candidates:
                    break

        if candidates:
            candidates.sort(key=lambda x: -x[0])
            best = candidates[0][1]
            results.append(best)
        else:
            # Ultimate fallback: full option text (guaranteed 100% unique)
            results.append(ctext)

    # Deduplicate preserving order
    final = []
    for r in results:
        if r.lower() not in [x.lower() for x in final]:
            final.append(r)
    return final


def main():
    with open(JSON_PATH, encoding="utf-8") as f:
        all_q = json.load(f)

    verified_100_unique = 0
    for q in all_q:
        stem_kws = get_stem_keywords(q["stem"], q.get("explanation", ""))
        ans_kws = get_unique_answer_keywords(q, stem_kws)

        # Verify 100% uniqueness of ans_kws against wrong options
        wrong_texts = [o["text"] for o in q["options"] if o["key"] not in q["correct"]]
        correct_texts = [o["text"] for o in q["options"] if o["key"] in q["correct"]]
        all_unique = bool(ans_kws) and all(
            is_unique_to_correct(ak, correct_texts, wrong_texts) for ak in ans_kws
        )
        if all_unique:
            verified_100_unique += 1

        q["kw_stem"] = stem_kws
        q["kw_answer"] = ans_kws
        q["kw_unique"] = all_unique

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(all_q, f, ensure_ascii=False, indent=2)

    with open(JS_PATH, "w", encoding="utf-8") as f:
        f.write("window.ISTQB_QUESTIONS = ")
        json.dump(all_q, f, ensure_ascii=False, indent=2)
        f.write(";\n")

    print(f"Processed {len(all_q)} questions.")
    print(f"100% UNIQUE discriminative answer keywords verified: {verified_100_unique}/{len(all_q)} ({verified_100_unique/len(all_q)*100:.1f}%)")
    print("\n--- SAMPLE: Đề 1 (first 12 questions + any checklist question) ---")
    for q in all_q[:12]:
        print(f"{q['id']} ({q['q_num']}): STEM={q['kw_stem']}  ==>  ANS={q['kw_answer']} (unique={q['kw_unique']})")
    print("\n--- SAMPLE: Checklist questions ---")
    for q in all_q:
        if "checklist" in q["stem"].lower():
            print(f"{q['id']} ({q['q_num']}): STEM={q['kw_stem']}  ==>  ANS={q['kw_answer']} (unique={q['kw_unique']})")


if __name__ == "__main__":
    main()
