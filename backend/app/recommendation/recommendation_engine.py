"""One frozen ranking pipeline with an explicit non-research catalog preview."""
from functools import lru_cache
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import log, log1p, sqrt
from .user_signals import ConsumptionEvent, compute_user_signals

ARMS = {
    "qh": ("Skip × repetition", "1.09 QH"),
    "none": ("Relevance only", "0"),
    "fixed": ("Fixed", "0.10"),
    "h": ("Repetition only", "0.63 H"),
    "fixed_ref": ("Fixed reference", "0.05854667723"),
    "h_ref": ("Repetition reference", "0.61884266138 H"),
    "mean_q": ("Historical mean Q", "1.09 × 0.59756992 H"),
}


def controller(mode, signals):
    q, h = signals.q_value, signals.h_value
    g = min(.999, dict(qh=1.09*q*h, none=0., fixed=.10, h=.63*h,
                       fixed_ref=.05854667723, h_ref=.61884266138*h,
                       mean_q=1.09*.59756992*h)[mode])
    label, formula = ARMS[mode]
    return dict(controller_type=mode, q_value=q, h_value=h, g_value=g, gamma=g,
                formula=formula, explanation=f"{label} · repeat cost {g/(1-g):.4f}")


@dataclass(frozen=True)
class Observation:
    user: int
    item: int
    tag: int
    played: int
    duration: int
    timestamp: object
    effective: bool | None = None
    long: bool | None = None


def normalize(values):
    if not values:
        return {}
    lo, hi = min(values.values()), max(values.values())
    return {i: (x-lo)/(hi-lo) if hi > lo else 0. for i,x in values.items()}


def rerank(scores, tags, gamma, depth):
    # Scores retain count-descending / lexical-ID order for exact ties.
    remaining = list(scores)
    used = set()
    cost = gamma/(1-gamma)
    result = []
    for rank in range(1, min(depth,len(remaining))+1):
        def adjusted(i):
            return scores[i]["relevance_score"] - (cost if tags[i] in used else 0.)
        i = max(remaining, key=adjusted)
        repeat = tags[i] in used
        result.append(dict(scores[i], video_id=i, rank=rank, gamma=gamma,
                           category_penalty=cost if repeat else 0., final_score=adjusted(i),
                           reason=(f"Repeated tag: deducted {cost:.4f}" if repeat else
                                   "First appearance of this tag in the list")))
        remaining.remove(i)
        used.add(tags[i])
    return result


@lru_cache(maxsize=65536)
def cosine(common, viewers_i, viewers_j):
    return common / sqrt(viewers_i * viewers_j)

class Snapshot:
    """Input is a completed history in stored order. No outcome labels are accepted."""
    def __init__(self, rows, user, catalog, *, preview=False, stats=None):
        rows = [e for e in rows if e.duration > 0 and e.played > 0]
        if any(e.timestamp is None for e in rows):
            raise ValueError("Timestamp required")
        viewers = defaultdict(set)
        counts, engagement, personal = Counter(), Counter(), Counter()
        tags, history, seen = {}, [], set()
        for e in rows:
            tags.setdefault(e.item,e.tag)
            counts[e.item] += 1
            viewers[e.item].add(e.user)
            if e.user == user:
                seen.add(e.item)
                personal[tags[e.item]] += 1
                history.append(ConsumptionEvent(e.item,tags[e.item],e.played,e.duration,
                                                timestamp=e.timestamp))
        self.signals = compute_user_signals(history)
        self.issues = []
        if not history:
            self.issues.append("No positive playback history")
        complete = bool(rows) and all(type(e.effective) is bool and type(e.long) is bool for e in rows)
        size = len(rows)
        if stats is not None:
            counts, engagement, audience, pairs, complete = stats
            tags = dict(catalog)
            size = sum(counts.values())
        if not complete:
            self.issues.append("Engagement flags unavailable")
        if len((counts.keys() & catalog.keys()) - seen) < 500:
            self.issues.append("Fewer than 500 unseen observed items")
        if self.issues and not preview:
            raise ValueError(" / ".join(self.issues))
        self.tags = {**catalog, **tags}
        global_tags = Counter()
        for i,n in counts.items():
            global_tags[tags[i]] += n
        if complete and stats is None:
            for e in rows:
                engagement[e.item] += int(e.effective) + int(e.long)
        prior = sum(engagement.values())/size if size else 0.
        def base(i):
            # Catalog preview alone admits unobserved items and omits unavailable engagement.
            n = counts[i]
            return log(max(n,1)) + (log1p((engagement[i]+5*prior)/(n+5)) if complete and n else 0.)
        candidates = set(catalog)-seen
        if not self.issues:
            candidates &= counts.keys()
        tie = lambda i: (-counts[i], str(i))
        pool = sorted(candidates,key=lambda i:(-base(i), *tie(i)))[:500]
        hybrid, cf = {}, {}
        for i in sorted(pool,key=tie):
            tag = self.tags[i]
            pi = global_tags[tag]/size if size else 0.
            affinity = log((personal[tag]+5*pi)/((len(history)+5)*pi)) if pi else 0.
            hybrid[i] = base(i) + .5*affinity
            if stats is not None:
                cf[i] = sum(cosine(pairs[i][j], audience[i], audience[j])
                            for j in sorted(pairs.get(i,{})))
            else:
                cf[i] = sum(len(viewers[i] & viewers[j])/sqrt(len(viewers[i])*len(viewers[j]))
                        for j in sorted(seen)) if viewers[i] else 0.
        b,c = normalize(hybrid),normalize(cf)
        max_count = max(counts.values(),default=1)
        self.raw_cf, self.raw_hybrid = cf, hybrid
        self.scores = {i:dict(cf_score=c[i], hybrid_score=b[i],
                              popularity_score=counts[i]/max(1,max_count),
                              relevance_score=.25*b[i]+.75*c[i])
                       for i in hybrid}

    def rank(self, mode="qh", depth=10):
        if depth not in (5,10,20):
            raise ValueError("Use K=5,10,20")
        ctrl = controller(mode,self.signals)
        return ctrl, rerank(self.scores,self.tags,ctrl["gamma"],depth)
        b,c = normalize(hybrid),normalize(cf)
        max_count = max(counts.values(),default=1)
        self.raw_cf, self.raw_hybrid = cf, hybrid
        self.scores = {i:dict(cf_score=c[i], hybrid_score=b[i],
                              popularity_score=counts[i]/max(1,max_count),
                              relevance_score=.25*b[i]+.75*c[i])
                       for i in hybrid}

    def rank(self, mode="qh", depth=10):
        if depth not in (5,10,20):
            raise ValueError("Use K=5,10,20")
        ctrl = controller(mode,self.signals)
        return ctrl, rerank(self.scores,self.tags,ctrl["gamma"],depth)
