"""فحص بنيوي تجريبي للحزمة الواحدة. لا يقرأ ملصقات أو يستعمل درجات الاسترجاع."""
import re
import unicodedata
from time import perf_counter

FIELDS = ('claim', 'conditions', 'limits')
STOP = frozenset('''a an the be am is are was were been being it its this that these those
    and or of to from for in at by as on with without if when only under while unless except given
    i we you they he she my our your what how why when where who which whether can could should would
    do does did will have has had some any each there about use using need want
    من في على عن الى الي مع عند عندما بعد قبل حتى ان ما ماذا كيف اين متى لماذا هل اي اية
    هو هي هما هم هن هذا هذه ذلك تلك الذي التي الذين ثم او ام و ف ب ل لا ليس بدون دون غير فقط
    استخدم استخدام يستعمل يمكن يلزم ينبغي نحتاج اريد اريدنا كل بعض بينما اذا الا'''.split())
ARABIC = re.compile('[\u0621-\u064a]+$')
TOKENS = re.compile(r'[a-z][a-z0-9_]*(?:[./:-][a-z0-9_]+)*|\d+(?:[.,]\d+)*|[\u0621-\u064a]+')
CONCRETE = re.compile(r'\b(?:\d+(?:[.,]\d+)*|[A-Z]{2,}[A-Z\d]*|[A-Za-z][\w]*(?:[._:/-][A-Za-z0-9_]+)+)\b')
SPLIT = re.compile(r'(?<=[?؟])\s*|\b(?:and\s+(?=what|how|when|which|why|where)|و(?=ما\s|ماذا\s|كيف\s|متي\s|هل\s|اي\s))', re.I)
QUALIFIER = re.compile(r'\b(without|except|unless|only|under|during|when|while|given|if|with|بدون|دون|باستثناء|فقط|حين|بينما|عند|عندما|اذا|مع)\s+', re.I)
NEGATIVE = re.compile(r'\b(no|not|never|cannot|unsupported|excludes?|لا|ليس|لن|غير|دون|بدون)\b', re.I)
EXCLUSION = frozenset(('without', 'except', 'unless', 'بدون', 'دون', 'باستثناء'))
POLAR = re.compile(r'^\s*(?:is|are|does|do|can|could|should|will|would|has|هل)\b', re.I)
DECISION_CUE = re.compile(r'\b(?:must|should|may|can|cannot|require\w*|support\w*|avoid|use|do not|'
                          r'يجب|يجوز|يمكن|ينبغي|يتطلب|يدعم|استخدم|تجنب|لا|ليس)\b', re.I)


def normalize(text):
    text = unicodedata.normalize('NFKC', text).translate(str.maketrans('أإآٱىـ', 'ااااي '))
    return ''.join(str(unicodedata.decimal(c)) if c.isdecimal() else c
                   for c in text if unicodedata.category(c) != 'Mn')


def stems(text):
    out = set()
    for word in TOKENS.findall(normalize(text).casefold()):
        if word in STOP or len(word) < 2 and not word.isdecimal():
            continue
        if ARABIC.fullmatch(word):
            for prefix in ('وبال', 'وال', 'بال', 'كال', 'فال', 'لل', 'ال'):
                if word.startswith(prefix) and len(word) >= len(prefix) + 3:
                    word = word[len(prefix):]
                    break
        elif word.isalpha():
            for suffix in ('ing', 'ed', 's'):
                if word.endswith(suffix) and len(word) >= len(suffix) + 4:
                    word = word[:-len(suffix)]
                    break
        if word not in STOP:
            out.add(word)
    return out


def parse_facet(facet):
    qualifiers = []
    core_parts = []
    cursor = 0
    for match in QUALIFIER.finditer(facet):
        if match.start() < cursor:
            continue
        body = re.split(r'[,،;؛?؟]', facet[match.end():], maxsplit=1)[0]
        nxt = QUALIFIER.search(body)
        if nxt:
            body = body[:nxt.start()]
        anchors = stems(body)
        if anchors:
            qualifiers.append((match.group(1).casefold(), anchors))
            core_parts.append(facet[cursor:match.start()])
            cursor = match.end() + len(body)
    core_parts.append(facet[cursor:])
    return {'core': stems(' '.join(core_parts)), 'all': stems(facet), 'concrete': set().union(
        *(stems(x.group()) for x in CONCRETE.finditer(facet))),
        'qualifiers': qualifiers, 'polar': bool(POLAR.search(facet))}


def covers(anchors, words):
    return len(anchors & words) >= min(len(anchors), max(1, (2 * len(anchors) + 2) // 3))


def assess(facet, packet):
    claim = packet['claim']
    claim_words = stems(claim)
    texts = [claim, *packet['conditions'], *packet['limits']]
    units = [(stems(text), bool(NEGATIVE.search(normalize(text)))) for text in texts]
    limits = units[1 + len(packet['conditions']):]
    focus = facet['core'] & claim_words
    missing_concrete = facet['concrete'] - set().union(*(words for words, _ in units))
    missing, opposed = [], []
    for label, terms in facet['qualifiers']:
        qualifier = [label, *sorted(terms)]
        compatible = [words for words, negated in units if negated == (label in EXCLUSION)]
        if not any(covers(terms, words) for words in compatible):
            missing.append(qualifier)
        elif label not in EXCLUSION and any(covers(terms, words) and negated for words, negated in limits):
            opposed.append(qualifier)
    novelty = claim_words - facet['all']
    resolves = bool(novelty or (facet['polar'] and DECISION_CUE.search(normalize(claim))))
    if not facet['core'] or len(focus) < min(2, len(facet['core'])):
        verdict = 'topic'
    elif opposed:
        verdict = 'constraint'
    elif missing or missing_concrete or not resolves:
        verdict = 'insufficient'
    else:
        verdict = 'direct'
    return {'decision': verdict, 'matched_focus': sorted(focus), 'missing_concrete': sorted(missing_concrete),
            'missing_qualifiers': missing, 'opposed_qualifiers': opposed, 'new_claim_terms': sorted(novelty)}


class StructuredJudge:
    def replace_grounded(self, query, language, ranked, grounded, rows):
        start = perf_counter()
        pool = set(ranked[:4]) | set(grounded[:2])
        facets = [parsed for part in SPLIT.split(normalize(query)) if (parsed := parse_facet(part))['all']]
        self.trace = []
        chosen = []
        for i in ranked:
            if i not in pool:
                continue
            record = rows[i]
            packet = {key: record[key][language] for key in FIELDS}
            details = [assess(facet, packet) for facet in facets]
            accepted = any(hit['decision'] == 'direct' for hit in details)
            self.trace.append({'id': record['id'], 'accepted': accepted, 'facets': details})
            if accepted:
                chosen.append(i)
        self.elapsed_ms = (perf_counter() - start) * 1000
        return chosen
