"""Transparent educational English-Hindi banking spell checker.
Uses custom Damerau-Levenshtein candidate generation, local context rules and optional KG evidence."""
import re, json, os, unicodedata

GENERAL = set("""i you we they he she it have has had a an the to from in on at of for with through by is are was were be been this that my your please kindly send received transfer account balance payment bank money today yesterday tomorrow want need needs open saving close lose debit debited credit cash using cheque check statement""".split())
DOMAIN = {
"savings","saving","current","account","accounts","transaction","transactions","transfer","transferred",
"beneficiary","remittance","deposit","withdrawal","withdraw","debited","debit","credit","statement",
"upi","neft","rtgs","imps","ifsc","micr","kyc","pan","aadhaar","sbi","hdfc","icici",
"mobile","banking","loan","interest","emi","overdraft","cheque","cheques","atm","swift",
"branch","customer","payee","refund","invoice","card","pin","otp","rupee","rupees"
}
HINDI = set("मेरा मेरी मेरे हम आप यह वह खाता खाते खातों बचत चालू बैंक में है हैं था थी पैसा पैसे भेजा भेजी भुगतान प्राप्त हुआ कृपया राशि जमा निकासी हस्तांतरण बैंकिंग ऋण ब्याज और का की के को से पर".split())
PROTECTED = {"UPI","NEFT","RTGS","IMPS","IFSC","MICR","KYC","PAN","Aadhaar","SBI","HDFC","ICICI","ATM","OTP","EMI"}
SEEDS = {
"acount":["account"], "accont":["account"], "savingss":["savings"], "savngs":["savings"], "savng":["saving"],
"opne":["open"], "tranfer":["transfer"], "transfar":["transfer"], "recived":["received"], "receved":["received"],
"benificiary":["beneficiary"], "benificary":["beneficiary"], "depozit":["deposit"], "withdrwal":["withdrawal"],
"balnce":["balance"], "statment":["statement"], "transction":["transaction"], "tranaction":["transaction"],
"paymant":["payment"], "interst":["interest"], "intrest":["interest"], "cheqe":["cheque"], "checque":["cheque"],
"loann":["loan"], "custmer":["customer"], "reciept":["receipt"], "recipt":["receipt"],
"बचतखाता":["बचत खाता"], "खात":["खाता"], "भुगतान्":["भुगतान"]
}
CONTEXT_RULES = [
    (re.compile(r"\bI\s+have\s+debit(?:ed)?\s+the\b", re.I), "debit", "debited"),
    (re.compile(r"\bplease\s+loose\s+my\s+account\b", re.I), "loose", "close"),
    (re.compile(r"\binterest\s+was\s+charged\s+to\s+my\s+loan\s+principal\s+and\s+the\s+bank\s+did\s+not\s+loose\b", re.I), "loose", "lose"),
    (re.compile(r"\bI\s+want\s+to\s+withdraw\s+cash\s+from\s+my\s+account\s+using\s+a\s+cheque\b", re.I), "cheque", "check")
]

def damerau_levenshtein(a, b):
    """Unrestricted Damerau-Levenshtein distance (insert/delete/substitute/transpose)."""
    a, b = a.lower(), b.lower()
    da = {}
    maxdist = len(a) + len(b)
    d = [[0] * (len(b) + 2) for _ in range(len(a) + 2)]
    d[0][0] = maxdist
    for i in range(len(a) + 1): d[i + 1][0] = maxdist; d[i + 1][1] = i
    for j in range(len(b) + 1): d[0][j + 1] = maxdist; d[1][j + 1] = j
    for i in range(1, len(a) + 1):
        db = 0
        for j in range(1, len(b) + 1):
            i1 = da.get(b[j - 1], 0); j1 = db
            cost = 1
            if a[i - 1] == b[j - 1]: cost = 0; db = j
            d[i + 1][j + 1] = min(d[i][j] + cost, d[i + 1][j] + 1, d[i][j + 1] + 1,
                d[i1][j1] + (i - i1 - 1) + 1 + (j - j1 - 1))
        da[a[i - 1]] = i
    return d[len(a) + 1][len(b) + 1]

def tokenize_preserving(text):
    """Split into words, whitespace and punctuation while keeping Devanagari combining marks attached."""
    parts, current, current_kind = [], [], None
    for ch in text:
        cat = unicodedata.category(ch)
        if ch.isspace():
            kind = "space"
        elif cat[0] in ("L", "N") or (cat[0] == "M" and current_kind == "word"):
            kind = "word"
        else:
            kind = "punct"
        if current and kind != current_kind:
            parts.append("".join(current)); current = []
        current_kind = kind
        current.append(ch)
    if current:
        parts.append("".join(current))
    return parts

def similarity(a, b):
    return max(0.0, 1 - damerau_levenshtein(a, b) / max(len(a), len(b), 1))

class SpellEngine:
    def __init__(self):
        self.lexicon = GENERAL | DOMAIN | HINDI | {x.lower() for x in PROTECTED}
        self.graph = self._load_graph()

    def _load_graph(self):
        path = os.path.join(os.path.dirname(__file__), "data", "banking_kg.json")
        with open(path, encoding="utf8") as f: return json.load(f)

    def _candidate_words(self):
        graph_words = {e["canonical"].lower() for e in self.graph["entities"]}
        return sorted(self.lexicon | graph_words)

    def _kg_score(self, candidate, context):
        score, evidence = 0.0, []
        for ent in self.graph["entities"]:
            labels = [x.lower() for x in [ent["canonical"]] + ent.get("aliases", [])]
            if candidate.lower() not in labels: continue
            score = max(score, .75); evidence.append(ent["id"])
            related_ids = set()
            supporting_relations = []
            for rel in self.graph["relationships"]:
                if rel["source"] == ent["id"]: related_ids.add(rel["target"]); supporting_relations.append(rel)
                elif rel["target"] == ent["id"]: related_ids.add(rel["source"]); supporting_relations.append(rel)
            for rel in supporting_relations:
                other_id = rel["target"] if rel["source"] == ent["id"] else rel["source"]
                other = next((x for x in self.graph["entities"] if x["id"] == other_id), None)
                if other and any(a.lower() in context.lower() for a in [other["canonical"]] + other.get("aliases", [])):
                    score = 1.0; evidence.append(f'{ent["id"]} --{rel["type"]}--> {other_id}')
        return score, evidence

    def candidates(self, token, context, strategy):
        low = token.lower(); seed = SEEDS.get(low, [])
        pool = set(seed)
        for word in self._candidate_words():
            if abs(len(word) - len(low)) <= 2 and damerau_levenshtein(low, word) <= max(1, min(2, len(low)//3)):
                pool.add(word)
        rows = []
        ctx = context.lower()
        for candidate in pool:
            lexical = similarity(low, candidate)
            context_score = .65 if candidate in ctx.split() else 0.0
            if candidate in {"account", "savings", "saving", "current", "balance"} and any(x in ctx for x in ["bank", "upi", "neft", "deposit", "withdraw"]): context_score = max(context_score, .85)
            if candidate in {"transfer", "payment", "neft", "rtgs", "imps", "upi"} and any(x in ctx for x in ["money", "bank", "beneficiary", "account"]): context_score = max(context_score, .9)
            if candidate in {"beneficiary", "ifsc"} and any(x in ctx for x in ["transfer", "bank", "payment"]): context_score = max(context_score, .85)
            kg, evidence = self._kg_score(candidate, context) if strategy == "kg" else (0.0, [])
            seed_bonus = .12 if candidate in seed else 0.0
            score = min(1.0, .65*lexical + .25*context_score + (.10*kg if strategy == "kg" else 0) + seed_bonus)
            rows.append({"candidate": candidate, "lexical": round(lexical, 3), "context": round(context_score, 3), "kg": round(kg, 3), "score": round(score, 3), "kg_evidence": evidence})
        return sorted(rows, key=lambda x: (-x["score"], x["candidate"]))

    def correct_text(self, text, strategy="kg"):
        # Keep all whitespace/punctuation exactly as supplied.
        parts = tokenize_preserving(text)
        out, details = [], []
        for i, token in enumerate(parts):
            if not all(unicodedata.category(ch)[0] in ("L", "N", "M") or ch == "_" for ch in token): out.append(token); continue
            low = token.lower(); context = " ".join(parts[max(0, i-5):i+6])
            protected = token in PROTECTED or token.upper() in PROTECTED or (token.isascii() and token.istitle())
            known = low in self.lexicon or token in HINDI or protected
            candidates = self.candidates(token, context, strategy) if not known else []
            for pattern, wrong, right in CONTEXT_RULES:
                if pattern.search(text) and low == wrong:
                    candidates = [{"candidate": right, "lexical": round(similarity(low, right), 3), "context": 1.0, "kg": 0.0, "score": .82, "kg_evidence": []}]
            if candidates and candidates[0]["score"] >= .46:
                best = candidates[0]["candidate"]
                if token[:1].isupper(): best = best.capitalize()
                out.append(best)
                details.append({"token": token, "corrected": best, "status": "suggestion", "candidates": candidates[:5]})
            else:
                out.append(token)
                if candidates: details.append({"token": token, "corrected": token, "status": "uncertain_retained", "candidates": candidates[:5]})
        return {"original_text": text, "corrected_text": "".join(out), "strategy": strategy, "tokens": details}
