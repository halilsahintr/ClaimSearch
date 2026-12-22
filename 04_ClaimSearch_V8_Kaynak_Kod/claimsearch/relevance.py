"""Conservative retrieval gates, not a fact verifier or a probability estimator."""
import re
from collections import Counter
import numpy as np

STOP=set("""a an the is are was were be been being am in on at to of from for with by as and or but not no nor it its this that these those they their them we our you your he his she her i me my do does did have has had can could would should will shall might may must about than then so such very more most less least some any all each both other another related relationship effect effects affect affects influenced influence influences impact impacts association associated evidence study studies research results show shows shown find findings found suggest suggests increase increases decreased decrease decreases improve improves improved significantly significant important caused causes cause help helps role based using use used among between during across after before within without versus vs per high low higher lower new novel many much often health rate rates reduce reduces reducing reduction reduced made into general different model models also whether what how why which where who when""".split())

def terms(text):
    words=re.findall(r"[a-z0-9]+",text.lower())
    return set(w for w in words if w not in STOP and (len(w)>1 or w in {"a","b","c","d","e","k"} and "vitamin" in words))

def stem(w):
    # Conservative English suffix normalization; protect short gene symbols.
    if len(w)>5 and w.endswith("ies"): return w[:-3]+"y"
    if len(w)>5 and w.endswith(("sses","xes","ches","shes")): return w[:-2]
    if len(w)>4 and w.endswith("s") and not w.endswith(("ss","us","is")):return w[:-1]
    return w

def anchors(text):return {stem(w) for w in terms(text)}

def assess(query, title, abstract, cosine, frequencies=None):
    """Two independent signals: MiniLM cosine and content-term coverage.
    No unsupported percentage/probability; hard floor rejects weak candidates."""
    q=anchors(query)
    if not q:return None
    a=anchors(title+" "+abstract); title_terms=anchors(title)
    match=q&a
    coverage=len(match)/len(q)
    title_coverage=len(q&title_terms)/len(q)
    sim=float(cosine)
    # For short topics require the core concept; rare terms (e.g. a named
    # disease) must not disappear from an otherwise generic result.
    rare=sorted(q,key=lambda w:((frequencies or {}).get(w,0),w))
    required=set(rare[:1 if len(q)<=3 else 2])
    topic_ok=bool(match&required) if frequencies is not None else bool(match)
    if len(q)<=2:
        accept=coverage==1 and sim>=.33
    elif len(q)==3:
        accept=topic_ok and ((coverage==1 and sim>=.31) or (len(match)>=2 and sim>=.40))
    else:
        accept=topic_ok and ((len(match)>=2 and coverage>=.70 and sim>=.29) or (len(match)>=2 and coverage>=.40 and sim>=.36) or (len(match)>=2 and sim>=.62))
    if not accept:return None
    score=.72*sim+.20*coverage+.08*title_coverage
    return {"score":round(score,5),"cosine":round(sim,5),"term_coverage":round(coverage,5)}

def scientific_query(query):
    """Disambiguate the brief literal Earth-shape question from the book/metaphor.
    Do not rewrite longer queries that explicitly give a different context."""
    q=" ".join(query.lower().strip(" .?!").split())
    if re.fullmatch(r"(?:the )?(?:world|earth) (?:is|is not|isn't) (?:flat|round|spherical)",q) or re.fullmatch(r"is (?:the )?(?:world|earth) (?:flat|round|spherical)",q):
        return "Earth shape curvature"
    return query
