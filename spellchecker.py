
import re, json, os
from difflib import SequenceMatcher

# Small, transparent teaching lexicon. It is intentionally domain-focused.
GENERAL = set("""i you we they he she it have has had a an the to from in on at of for with through by is are was were be been this that my your please kindly send received transfer account balance payment bank money today yesterday tomorrow""".split())
DOMAIN = {
"savings","current","account","accounts","transaction","transactions","transfer","transferred",
"beneficiary","remittance","deposit","withdrawal","withdraw","debit","credit","statement",
"upi","neft","rtgs","imps","ifsc","micr","kyc","pan","aadhaar","sbi","hdfc","icici",
"mobile","banking","loan","interest","emi","overdraft","cheque","cheques","atm","swift",
"branch","customer","payee","refund","invoice","card","pin","otp","rupee","rupees"
}
HINDI = set("""मेरा मेरा खाता बचत चालू खाता बैंक में पैसा भेजा भुगतान प्राप्त हुआ कृपया राशि जमा निकासी हस्तांतरण खाते से खाते में बैंकिंग ऋण ब्याज""".split())
PROTECTED = {"UPI","NEFT","RTGS","IMPS","IFSC","MICR","KYC","PAN","Aadhaar","SBI","HDFC","ICICI","ATM","OTP","EMI"}
HINDI_ALIAS = {
"बचत खाता":"Savings Account", "चालू खाता":"Current Account",
"धन हस्तांतरण":"Fund Transfer", "भुगतान":"Payment", "बैंक":"Bank",
"ऋण":"Loan", "ब्याज":"Interest", "खाता":"Account"
}
# Known typo -> canonical forms seed candidate generator; edit distance still generates alternatives.
SEEDS = {
"acount":["account"], "accont":["account"], "savingss":["savings"], "savngs":["savings"],
"tranfer":["transfer"], "transfar":["transfer"], "recived":["received"], "receved":["received"],
"benificiary":["beneficiary"], "benificary":["beneficiary"], "depozit":["deposit"],
"withdrwal":["withdrawal"], "balnce":["balance"], "statment":["statement"],
"transction":["transaction"], "tranaction":["transaction"], "paymant":["payment"],
"interst":["interest"], "intrest":["interest"], "cheqe":["cheque"], "checque":["cheque"],
"loann":["loan"], "custmer":["customer"], "reciept":["receipt"], "recipt":["receipt"],
"बचतखाता":["बचत खाता"], "खात":["खाता"], "भुगतान्":["भुगतान"]
}
# Deliberate contextual patterns for real-word errors. These are explainable rules, not a general LM.
CONTEXT_RULES = [
    (re.compile(r"\bI\s+have\s+debit\s+the\b", re.I), "debit", "debited"),
    (re.compile(r"\bplease\s+loose\s+my\s+account\b", re.I), "loose", "close"),
    (re.compile(r"\binterest\s+was\s+charged\s+to\s+my\s+loan\s+principal\s+and\s+the\s+bank\s+did\s+not\s+loose\b", re.I), "loose", "lose"),
    (re.compile(r"\bI\s+want\s+to\s+withdraw\s+cash\s+from\s+my\s+account\s+using\s+a\s+cheque\b", re.I), "cheque", "check")
]

def lev(a,b):
    if a == b: return 0
    prev = list(range(len(b)+1))
    for i, ca in enumerate(a,1):
        cur=[i]
        for j, cb in enumerate(b,1):
            cur.append(min(cur[-1]+1, prev[j]+1, prev[j-1]+(ca!=cb)))
        prev=cur
    return prev[-1]

def sim(a,b):
    if not a or not b: return 0.0
    return max(0.0, 1-lev(a.lower(),b.lower())/max(len(a),len(b),1))

class SpellEngine:
    def __init__(self):
        self.lexicon = GENERAL | DOMAIN | HINDI | set(PROTECTED)
        self.lexicon_lower = {x.lower() for x in self.lexicon}
        self.graph = self._load_graph()

    def _load_graph(self):
        path=os.path.join(os.path.dirname(__file__),"data","banking_kg.json")
        with open(path,encoding="utf8") as f: return json.load(f)

    def _candidate_words(self):
        return sorted(self.lexicon_lower | {e["canonical"].lower() for e in self.graph["entities"]})

    def _kg_score(self, candidate, context):
        score=0.0; evidence=[]
        c=candidate.lower()
        for ent in self.graph["entities"]:
            labels=[x.lower() for x in [ent["canonical"]]+ent.get("aliases",[])]
            if c in labels:
                score=max(score,0.75)
                evidence.append(ent["id"])
                related=set()
                for rel in self.graph["relationships"]:
                    if rel["source"]==ent["id"]: related.add(rel["target"])
                    if rel["target"]==ent["id"]: related.add(rel["source"])
                context_l=context.lower()
                for other in self.graph["entities"]:
                    if other["id"] in related and any(a.lower() in context_l for a in [other["canonical"]]+other.get("aliases",[])):
                        score=max(score,1.0); evidence.append(f'{ent["id"]} --{rel["type"]}--> {other["id"]}')
        return score, evidence

    def candidates(self, token, context, strategy):
        low=token.lower()
        seed=SEEDS.get(low,[])
        pool=set(seed)
        for w in self._candidate_words():
            if abs(len(w)-len(low))<=2 and lev(low,w)<=max(1, min(2,len(low)//3)):
                pool.add(w)
        if not pool: return []
        rows=[]
        for c in pool:
            lexical=sim(low,c)
            context_score=0.65 if c in context.lower().split() else 0.0
            # domain co-occurrence heuristics
            ctx=context.lower()
            if c in {"account","savings","current","balance"} and any(x in ctx for x in ["bank","upi","neft","deposit","withdraw"]): context_score=max(context_score,.85)
            if c in {"transfer","payment","neft","rtgs","imps","upi"} and any(x in ctx for x in ["money","bank","beneficiary","account"]): context_score=max(context_score,.9)
            if c in {"beneficiary","ifsc"} and any(x in ctx for x in ["transfer","bank","payment"]): context_score=max(context_score,.85)
            kg,evidence=self._kg_score(c,context) if strategy=="kg" else (0.0,[])
            score=.55*lexical+.35*context_score+(.10*kg if strategy=="kg" else 0)
            rows.append({"candidate":c,"lexical":round(lexical,3),"context":round(context_score,3),"kg":round(kg,3),"score":round(score,3),"kg_evidence":evidence})
        return sorted(rows,key=lambda x:x["score"],reverse=True)

    def correct_text(self, text, strategy="kg"):
        tokens=re.findall(r"\w+|[^\w\s]|\s+",text,flags=re.UNICODE)
        output=[]; details=[]
        for i,t in enumerate(tokens):
            if not re.fullmatch(r"\w+",t,flags=re.UNICODE):
                output.append(t); continue
            low=t.lower()
            context=" ".join(tokens[max(0,i-5):i+6])
            is_hindi=bool(re.search(r"[\u0900-\u097F]",t))
            known=(low in self.lexicon_lower or t in HINDI or t in PROTECTED or t.istitle())
            # typo candidates can still be generated for protected acronyms only if exact case differs; preserve by default.
            cand=self.candidates(t,context,strategy) if not known else []
            # Contextual real-word patterns
            for pattern,wrong,right in CONTEXT_RULES:
                if pattern.search(text) and low==wrong:
                    cand=[{"candidate":right,"lexical":sim(low,right),"context":1.0,"kg":0.0,"score":.82,"kg_evidence":[]}]
            if cand and cand[0]["score"]>=.48:
                best=cand[0]["candidate"]
                if t[:1].isupper(): best=best.capitalize()
                output.append(best)
                details.append({"token":t,"corrected":best,"status":"suggestion","candidates":cand[:5]})
            else:
                output.append(t)
                if cand: details.append({"token":t,"corrected":t,"status":"uncertain_retained","candidates":cand[:5]})
        return {"original_text":text,"corrected_text":"".join(output),"strategy":strategy,"tokens":details}
