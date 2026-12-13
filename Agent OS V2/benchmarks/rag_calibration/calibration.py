"""ميزات مجمّعة وانحدار لوجستي لهذه التجربة فقط."""
from dataclasses import dataclass
from math import log1p
import re
import unicodedata

import numpy as np

FEATURES = (
    'cosine', 'cosine_vs_best_rival', 'rr_fused', 'rr_dense', 'rr_lexical', 'agreement',
    'claim_overlap', 'qualifier_overlap', 'weakest_clause_overlap', 'numeric_agreement',
    'query_log_length', 'packet_log_length',
)
L2 = 0.15
THRESHOLDS = tuple(i / 100 for i in range(20, 86, 5))
WORDS = re.compile(r'[^\W_]+', re.UNICODE)
CLAUSE = re.compile(r'[;,؛،؟?!\n]|\.(?=\s|$)')
NUMBERS = re.compile(r'\d+(?:[.,٫]\d+)*')


def tokens(text):
    text = unicodedata.normalize('NFKC', text.casefold())
    return WORDS.findall(''.join(ch for ch in text if unicodedata.category(ch) != 'Mn'))


def numbers(text):
    text = ''.join(str(unicodedata.decimal(ch)) if ch.isdecimal() else ch for ch in text)
    return {value.replace('٫', '.') for value in NUMBERS.findall(text)}


def coverage(need, have):
    return len(need & have) / len(need) if need else 0.0


def features(query, language, ranked, pool, rows, distances, lexical_ranks, dense_ranks):
    query_words = tokens(query)
    query_terms = set(query_words)
    clauses = [set(tokens(part)) for part in CLAUSE.split(query)]
    clauses = [clause for clause in clauses if clause]
    query_numbers = numbers(query)
    similarities = {i: 1 - distance**2 / 2 for i, distance in distances.items()}
    nearest = sorted(similarities, key=similarities.get, reverse=True)[:2]
    ranks = {i: rank for rank, i in enumerate(ranked, 1)}
    vectors = []
    for i in pool:
        record = rows[i]
        claim = record['claim'][language]
        qualifiers = ' '.join([*record['conditions'][language], *record['limits'][language]])
        packet = claim + ' ' + qualifiers
        claim_terms = set(tokens(claim))
        qualifier_terms = set(tokens(qualifiers))
        packet_terms = claim_terms | qualifier_terms
        rival = next((similarities[j] for j in nearest if j != i), -1.0)
        similarity = similarities.get(i, -1.0)
        vectors.append((
            similarity, similarity - rival, 1 / ranks[i],
            1 / dense_ranks[i] if i in dense_ranks else 0.0,
            1 / lexical_ranks[i] if i in lexical_ranks else 0.0,
            float(i in dense_ranks and i in lexical_ranks),
            coverage(query_terms, claim_terms), coverage(query_terms, qualifier_terms),
            min((coverage(clause, packet_terms) for clause in clauses), default=0.0),
            coverage(query_numbers, numbers(packet)), log1p(len(query_words)), log1p(len(tokens(packet))),
        ))
    return np.asarray(vectors, dtype=np.float64).reshape(-1, len(FEATURES))


def sigmoid(z):
    return np.exp(-np.logaddexp(0, -z))


@dataclass(frozen=True)
class Model:
    mean: np.ndarray
    scale: np.ndarray
    weights: np.ndarray

    def predict(self, x):
        return sigmoid((x - self.mean) / self.scale @ self.weights[:-1] + self.weights[-1])

    def json(self):
        return {key: value.tolist() for key, value in vars(self).items()}

    @classmethod
    def load(cls, payload):
        model = cls(**{key: np.asarray(data, dtype=np.float64) for key, data in payload.items()})
        if (model.mean.shape != (len(FEATURES),) or model.scale.shape != (len(FEATURES),)
                or model.weights.shape != (len(FEATURES) + 1,) or np.any(model.scale <= 0)
                or not all(np.all(np.isfinite(value)) for value in vars(model).values())):
            raise ValueError('معاملات غير صالحة')
        return model


def fit(x, y):
    if x.shape != (len(y), len(FEATURES)) or set(y) != {0, 1}:
        raise ValueError('يلزم وجود مرشحين موجبين وسالبين للتدريب')
    mean, sd = x.mean(axis=0), x.std(axis=0)
    scale = np.where(sd > 1e-8, sd, 1.0)
    z = np.column_stack(((x - mean) / scale, np.ones(len(y))))
    penalty = np.asarray([L2] * len(FEATURES) + [0.0])
    weights = np.zeros(z.shape[1])

    def objective(w):
        logits = z @ w
        return np.mean(np.logaddexp(0, logits) - y * logits) + 0.5 * np.dot(penalty * w, w)

    for _ in range(50):
        p = sigmoid(z @ weights)
        gradient = z.T @ (p - y) / len(y) + penalty * weights
        if np.max(np.abs(gradient)) < 1e-8:
            return Model(mean, scale, weights)
        hessian = z.T @ (z * (p * (1 - p))[:, None]) / len(y) + np.diag(penalty)
        step = np.linalg.solve(hessian, gradient)
        old = objective(weights)
        for half in range(20):
            candidate = weights - step * 0.5**half
            if objective(candidate) < old:
                weights = candidate
                break
        else:
            raise RuntimeError('لم يتحسّن هدف ملاءمة الانحدار')
    raise RuntimeError('لم يتقارب الانحدار ضمن الحد')


def choose(pool, probabilities, threshold):
    return [i for i, probability in zip(pool, probabilities, strict=True) if probability >= threshold]
