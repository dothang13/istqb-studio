import os
import re
import json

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
    "here", "also", "just", "well", "as", "been", "being", "having",
    "number", "need", "needed", "needs", "many", "much", "different", "new",
    "first", "last", "next", "part", "based", "related", "likely", "least",
    "less", "onto", "upon", "within", "without"
}

# Too-generic single words that should NOT be chosen alone as answer keywords
GENERIC_SINGLE_WORDS = {
    "test", "tests", "testing", "tester", "testers", "software", "system",
    "project", "team", "work", "product", "products", "process", "quality",
    "code", "data", "time", "user", "users", "requirements", "requirement",
    "development", "developer", "developers", "application", "result", "results",
    "case", "cases", "level", "levels", "type", "types", "tool", "tools",
    "defect", "defects", "error", "errors", "risk", "risks", "review", "reviews",
    "report", "reports", "information", "activity", "activities", "approach"
}

DOMAIN_PHRASES = sorted(set([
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
    "test execution tools", "test execution tool", "test management tool",
    "static analysis tool", "test design tool",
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
]), key=lambda x: -len(x))


_PAT_CACHE = {}

def has_kw(text, kw):
    if not kw or not kw.strip():
        return False
    kl = kw.lower()
    if kl not in text.lower():
        return False
    pat = _PAT_CACHE.get(kl)
    if pat is None:
        s_al = kw[0].isalnum()
        e_al = kw[-1].isalnum()
        pat = re.compile(r"(?i)" + (r"(?<![a-zA-Z0-9])" if s_al else "") + re.escape(kw) + (r"(?![a-zA-Z0-9])" if e_al else ""))
        _PAT_CACHE[kl] = pat
    return bool(pat.search(text))


def find_exact_substring(text, phrase):
    if not phrase or not phrase.strip():
        return None
    kl = phrase.lower()
    if kl not in text.lower():
        return None
    pat = _PAT_CACHE.get(kl)
    if pat is None:
        s_al = phrase[0].isalnum()
        e_al = phrase[-1].isalnum()
        pat = re.compile(r"(?i)" + (r"(?<![a-zA-Z0-9])" if s_al else "") + re.escape(phrase) + (r"(?![a-zA-Z0-9])" if e_al else ""))
        _PAT_CACHE[kl] = pat
    m = pat.search(text)
    return m.group(0) if m else None


def extract_words(text):
    return re.findall(r"[a-zA-Z0-9][a-zA-Z0-9\-\/']*|[0-9]+(?:\.[0-9]+)?%?", text)


def stem_word(w):
    w = w.lower().strip("-'")
    for suf in ("ations", "ation", "ments", "ment", "ings", "ing", "ities", "ity", "ies", "ied", "ed", "es", "s"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def is_unique_local(phrase, correct_texts, wrong_texts):
    in_c = any(has_kw(ct, phrase) for ct in correct_texts)
    in_w = any(has_kw(wt, phrase) for wt in wrong_texts)
    return in_c and not in_w


def is_globally_conflict_free(q, stem_kws, ans_kw, all_q):
    """Returns True if across ALL other questions whose stem contains ALL stem_kws,
    NO wrong option contains ans_kw."""
    for other in all_q:
        if other["id"] == q["id"]:
            continue
        if all(has_kw(other["stem"], sk) for sk in stem_kws):
            for o in other["options"]:
                if o["key"] not in other["correct"] and has_kw(o["text"], ans_kw):
                    return False
    return True


def get_base_stem_keywords(stem):
    found = []
    for ph in DOMAIN_PHRASES:
        exact = find_exact_substring(stem, ph)
        if exact and not any(exact.lower() in f.lower() for f in found):
            found.append(exact)
        if len(found) >= 2:
            break

    caps = re.findall(r"\b(?:NOT|NEVER|LEAST|FALSE|LAST|RETIRE|ADDITIONAL|MINIMUM|MAXIMUM|TWO)\b", stem)
    for c in caps:
        if c.lower() not in [x.lower() for x in found]:
            found.append(c)

    if not found:
        words = [w for w in extract_words(stem) if w.lower() not in STOP_WORDS and len(w) > 3]
        if words:
            found.append(words[0])
            if len(words) > 1:
                found.append(words[-1])
    return found[:3]


def refine_stem_keywords(q, base_skws, all_q):
    """Ensure stem keywords uniquely identify THIS question (modulo exact duplicates)
    so no two different questions ever share the exact same kw_stem trigger."""
    skws = list(base_skws)

    def get_non_dup_peers(curr_skws):
        q_norm = re.sub(r"[^a-z0-9]+", " ", q["stem"].lower()).strip()[:90]
        peers = []
        for o in all_q:
            if o["id"] == q["id"]:
                continue
            o_norm = re.sub(r"[^a-z0-9]+", " ", o["stem"].lower()).strip()[:90]
            if o_norm == q_norm:
                continue  # exact duplicate question across exam sets
            if all(has_kw(o["stem"], sk) for sk in curr_skws):
                peers.append(o)
        return peers

    # Candidate distinctive words/phrases from this question's stem
    raw_words = extract_words(q["stem"])
    cand_words = []
    seen_w = set()
    for w in raw_words:
        wl = w.lower()
        if wl in STOP_WORDS or len(wl) < 3 or wl in seen_w:
            continue
        if any(wl in sk.lower() or sk.lower() in wl for sk in skws):
            continue
        seen_w.add(wl)
        cand_words.append(w)

    # Greedily add the most discriminative stem word (max 3 stem keywords total) until 0 peers remain
    while len(skws) < 3:
        peers = get_non_dup_peers(skws)
        if not peers:
            break
        if not cand_words:
            break
        # Prefer non-generic words that eliminate the maximum number of peer questions
        best_w = min(
            cand_words,
            key=lambda w: (
                sum(1 for p in peers if has_kw(p["stem"], w)),
                1 if w.lower() in GENERIC_SINGLE_WORDS else 0,
                -min(len(w), 12),
            ),
        )
        rem = sum(1 for p in peers if has_kw(p["stem"], best_w))
        if rem < len(peers):
            skws.append(best_w)
            cand_words = [w for w in cand_words if w.lower() != best_w.lower()]
        else:
            break

    return skws


def get_ranked_answer_candidates(q, ctext, wrong_texts, stem_kws):
    """Generate ranked list of locally-unique candidate phrases from a single correct option."""
    if len(ctext) <= 32 and is_unique_local(ctext, [ctext], wrong_texts):
        return [ctext]

    stem_stems = {stem_word(w) for w in extract_words(q["stem"]) if w.lower() not in STOP_WORDS and len(w) >= 3}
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

    candidates = {}

    def add_cand(phrase, score):
        key = phrase.lower()
        if key not in candidates or score > candidates[key][0]:
            candidates[key] = (score, phrase)

    # 1. Domain phrases
    for ph in DOMAIN_PHRASES:
        exact = find_exact_substring(ctext, ph)
        if exact and is_unique_local(exact, [ctext], wrong_texts):
            is_single_generic = (" " not in exact and exact.lower() in GENERIC_SINGLE_WORDS)
            sc = (30 if is_single_generic else 110) + len(exact) + (25 if exact.lower() in expl_low else 0)
            add_cand(exact, sc)

    # 2. Meaningful words & bigrams
    words = extract_words(ctext)
    for i, w in enumerate(words):
        wl = w.lower()
        if wl in STOP_WORDS or len(wl) < 3:
            continue
        if is_unique_local(w, [ctext], wrong_texts):
            w_stem = stem_word(w)
            is_generic = wl in GENERIC_SINGLE_WORDS
            base_sc = (5 if is_generic else 35) + min(len(w), 14)
            if not is_generic and (
                w_stem in stem_stems
                or any(wl in st or st in wl for st in extra_stem_tokens if len(wl) >= 4 and len(st) >= 4)
            ):
                base_sc += 80
            if wl in expl_low:
                base_sc += 25
            if not is_generic:
                add_cand(w, base_sc)

            # Adjacent 2-word phrase (stronger & more globally unique!)
            if i + 1 < len(words) and words[i + 1].lower() not in STOP_WORDS and len(words[i + 1]) >= 3:
                bg = find_exact_substring(ctext, f"{w} {words[i+1]}")
                if bg and is_unique_local(bg, [ctext], wrong_texts):
                    add_cand(bg, base_sc + 35)
            if i > 0 and words[i - 1].lower() not in STOP_WORDS and len(words[i - 1]) >= 3:
                bg = find_exact_substring(ctext, f"{words[i-1]} {w}")
                if bg and is_unique_local(bg, [ctext], wrong_texts):
                    add_cand(bg, base_sc + 35)

    # 3. Clean 2-to-4 word spans only if < 5 candidates so far
    if len(candidates) < 5:
        tokens = re.findall(r"\S+", ctext)
        for n in (2, 3, 4):
            for i in range(len(tokens) - n + 1):
                span = " ".join(tokens[i : i + n]).strip(".,;:()")
                if len(span) < 5:
                    continue
                if is_unique_local(span, [ctext], wrong_texts):
                    sc = 45 - n * 4 + (20 if span.lower() in expl_low else 0)
                    add_cand(span, sc)
            if len(candidates) >= 8:
                break

    ranked = [p for _, p in sorted(candidates.values(), key=lambda x: -x[0])]
    if ctext not in ranked:
        ranked.append(ctext)
    return ranked


def main():
    with open(JSON_PATH, encoding="utf-8") as f:
        all_q = json.load(f)

    global_safe_count = 0
    local_unique_count = 0

    for q in all_q:
        skws = refine_stem_keywords(q, get_base_stem_keywords(q["stem"]), all_q)
        correct_opts = [o for o in q["options"] if o["key"] in q["correct"]]
        wrong_texts = [o["text"] for o in q["options"] if o["key"] not in q["correct"]]

        chosen_ans_kws = []
        is_q_global_safe = True

        for copt in correct_opts:
            ctext = copt["text"]
            cands = get_ranked_answer_candidates(q, ctext, wrong_texts, skws)

            # Pick highest-ranked candidate that is ALSO globally conflict-free across all 610 questions!
            picked = None
            for cand in cands:
                if is_globally_conflict_free(q, skws, cand, all_q):
                    picked = cand
                    break

            # If still conflicted, refine stem keywords with 1 extra distinctive word and retry!
            if picked is None:
                skws = refine_stem_keywords(q, skws, all_q)
                for cand in cands:
                    if is_globally_conflict_free(q, skws, cand, all_q):
                        picked = cand
                        break

            if picked is None:
                picked = cands[0] if cands else ctext
                is_q_global_safe = False

            if picked.lower() not in [x.lower() for x in chosen_ans_kws]:
                chosen_ans_kws.append(picked)

        correct_texts = [o["text"] for o in correct_opts]
        is_q_local_unique = bool(chosen_ans_kws) and all(
            is_unique_local(ak, correct_texts, wrong_texts) for ak in chosen_ans_kws
        )

        if is_q_local_unique:
            local_unique_count += 1
        if is_q_global_safe:
            global_safe_count += 1

        q["kw_stem"] = skws
        q["kw_answer"] = chosen_ans_kws
        q["kw_unique"] = is_q_local_unique
        q["kw_global_safe"] = is_q_global_safe

    with open(JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(all_q, f, ensure_ascii=False, indent=2)

    with open(JS_PATH, "w", encoding="utf-8") as f:
        f.write("window.ISTQB_QUESTIONS = ")
        json.dump(all_q, f, ensure_ascii=False, indent=2)
        f.write(";\n")

    print(f"Total: {len(all_q)}")
    print(f"Local unique: {local_unique_count}/{len(all_q)}")
    print(f"GLOBAL CONFLICT-FREE across ALL 610 questions: {global_safe_count}/{len(all_q)} ({global_safe_count/len(all_q)*100:.1f}%)")
    # Count how many distinct questions share exact same kw_stem tuple
    from collections import Counter
    stem_tuples = Counter(tuple(sorted(k.lower() for k in q["kw_stem"])) for q in all_q if not q.get("is_duplicate"))
    shared_stems = {k: v for k, v in stem_tuples.items() if v > 1}
    print(f"Non-duplicate questions sharing exact same kw_stem: {sum(shared_stems.values())} across {len(shared_stems)} groups")
    print("\nCheck de_01_01 vs de_01_18:")
    for qid in ["de_01_01", "de_01_18", "de_01_06", "de_01_23", "de_01_25", "de_01_28", "de_01_29"]:
        q = next(x for x in all_q if x["id"] == qid)
        print(f"  {qid}: STEM={q['kw_stem']} ==> ANS={q['kw_answer']} (global_safe={q['kw_global_safe']})")


if __name__ == "__main__":
    main()
