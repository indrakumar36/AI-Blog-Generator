"""Natural Language Processing utilities built with NLTK.

Provides tokenization, stopword removal, keyword extraction,
word frequency analysis, topic analysis, and readability scoring.
"""

from __future__ import annotations

import contextlib
import io
import re
import string
from typing import Dict, List, Tuple

import nltk
from nltk.probability import FreqDist
from nltk.tokenize import PunktSentenceTokenizer, TreebankWordTokenizer

# Offline fallback English stopwords in case NLTK corpora are unavailable
_FALLBACK_STOPWORDS = {
    "a", "about", "above", "after", "again", "against", "all", "am", "an", "and",
    "any", "are", "aren't", "as", "at", "be", "because", "been", "before", "being",
    "below", "between", "both", "but", "by", "can", "can't", "cannot", "could",
    "couldn't", "did", "didn't", "do", "does", "doesn't", "doing", "don't", "down",
    "during", "each", "few", "for", "from", "further", "had", "hadn't", "has",
    "hasn't", "have", "haven't", "having", "he", "her", "here", "hers", "herself",
    "him", "himself", "his", "how", "i", "if", "in", "into", "is", "isn't", "it",
    "its", "itself", "just", "me", "more", "most", "mustn't", "my", "myself", "no",
    "nor", "not", "now", "of", "off", "on", "once", "only", "or", "other", "our",
    "ours", "ourselves", "out", "over", "own", "same", "shan't", "she", "should",
    "shouldn't", "so", "some", "such", "than", "that", "the", "their", "theirs",
    "them", "themselves", "then", "there", "these", "they", "this", "those",
    "through", "to", "too", "under", "until", "up", "very", "was", "wasn't", "we",
    "were", "weren't", "what", "when", "where", "which", "while", "who", "whom",
    "why", "will", "with", "won't", "would", "wouldn't", "you", "your", "yours",
    "yourself", "yourselves", "also", "many", "well", "using", "used", "use",
    "within", "across", "among", "even", "may", "might", "much", "need", "often",
}

# Domain keyword expansions for short topics so generated blogs stay grounded and specific
_DOMAIN_EXPANSIONS: Dict[str, Dict[str, object]] = {
    "ai_ml": {
        "triggers": {
            "ai", "artificial", "intelligence", "machine", "learning", "deep",
            "neural", "nlp", "generative", "llm", "model", "data", "analytics",
            "automation", "vision", "predictive",
        },
        "domain_label": "Artificial Intelligence & Data Science",
        "keywords": [
            "automation", "training data", "model accuracy", "predictive analytics",
            "neural architectures", "feature engineering", "ethical governance",
            "scalability", "deployment pipelines", "real-time inference",
        ],
    },
    "software": {
        "triggers": {
            "python", "programming", "code", "coding", "software", "developer",
            "development", "api", "web", "backend", "frontend", "devops",
            "cloud", "framework", "testing", "javascript", "java",
        },
        "domain_label": "Software Engineering & Development",
        "keywords": [
            "clean code", "modularity", "automation", "testing workflows",
            "standard libraries", "performance tuning", "version control",
            "debugging", "maintainability", "scalable architecture",
        ],
    },
    "marketing": {
        "triggers": {
            "marketing", "digital", "seo", "content", "brand", "social",
            "campaign", "audience", "growth", "conversion", "email", "ecommerce",
            "analytics", "traffic", "advertising",
        },
        "domain_label": "Digital Marketing & Content Strategy",
        "keywords": [
            "audience engagement", "search visibility", "conversion optimization",
            "content strategy", "organic traffic", "customer journey",
            "performance metrics", "brand authority", "campaign analytics",
            "lead generation",
        ],
    },
    "security": {
        "triggers": {
            "cybersecurity", "security", "cyber", "threat", "network", "privacy",
            "encryption", "vulnerability", "zero", "trust", "malware", "phishing",
            "compliance", "firewall", "risk",
        },
        "domain_label": "Cybersecurity & Risk Management",
        "keywords": [
            "threat detection", "risk mitigation", "access control",
            "data encryption", "zero-trust architecture", "incident response",
            "vulnerability management", "network defense", "compliance",
            "security posture",
        ],
    },
}

_GENERAL_KEYWORDS = [
    "best practices", "practical workflows", "measurable outcomes",
    "efficiency", "scalability", "implementation strategy", "quality assurance",
    "continuous improvement",
]


class NLPProcessor:
    """Core NLTK-powered NLP engine for topic analysis, tokenization, and readability."""

    def __init__(self, auto_download: bool = False) -> None:
        self._punkt_available = False
        self._stopwords_available = False
        self._sent_tokenizer = PunktSentenceTokenizer()
        self._word_tokenizer = TreebankWordTokenizer()
        self._ensure_resources(auto_download=auto_download)
        self._stop_words = self._load_stopwords()

    def _ensure_resources(self, auto_download: bool) -> None:
        """Check for required NLTK resources and optionally download them quietly."""
        for resource_path, download_name in [
            ("tokenizers/punkt", "punkt"),
            ("tokenizers/punkt_tab", "punkt_tab"),
        ]:
            try:
                nltk.data.find(resource_path)
                self._punkt_available = True
            except LookupError:
                if auto_download:
                    try:
                        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                            nltk.download(download_name, quiet=True)
                        nltk.data.find(resource_path)
                        self._punkt_available = True
                    except Exception:
                        pass

        try:
            nltk.data.find("corpora/stopwords")
            self._stopwords_available = True
        except LookupError:
            if auto_download:
                try:
                    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                        nltk.download("stopwords", quiet=True)
                    nltk.data.find("corpora/stopwords")
                    self._stopwords_available = True
                except Exception:
                    pass

    def _load_stopwords(self) -> set[str]:
        """Load English stopwords from NLTK with safe fallback."""
        if self._stopwords_available:
            try:
                from nltk.corpus import stopwords
                return set(stopwords.words("english")) | {"also", "using", "used", "use"}
            except Exception:
                pass
        return set(_FALLBACK_STOPWORDS)

    @staticmethod
    def strip_markdown(text: str) -> str:
        """Remove Markdown syntax while preserving readable prose structure."""
        if not text:
            return ""
        cleaned = re.sub(r"```[\s\S]*?```", " ", text)
        cleaned = re.sub(r"`([^`]*)`", r"\1", cleaned)
        cleaned = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", cleaned)
        cleaned = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", cleaned)
        cleaned = re.sub(r"^#{1,6}\s+", "", cleaned, flags=re.MULTILINE)
        cleaned = re.sub(r"^\s*[-*+]\s+", "", cleaned, flags=re.MULTILINE)
        cleaned = re.sub(r"^\s*\d+\.\s+", "", cleaned, flags=re.MULTILINE)
        cleaned = re.sub(r"[*_~>|]", " ", cleaned)
        cleaned = re.sub(r"\n{2,}", "\n\n", cleaned)
        return cleaned.strip()

    def tokenize_sentences(self, text: str) -> List[str]:
        """Split text into sentences using NLTK's sentence tokenizer per paragraph block."""
        if not text or not text.strip():
            return []
        clean_text = self.strip_markdown(text)
        blocks = [blk.strip() for blk in re.split(r"\n+", clean_text) if blk.strip()]
        results: List[str] = []
        for blk in blocks:
            if self._punkt_available:
                try:
                    sents = nltk.tokenize.sent_tokenize(blk)
                    results.extend(s.strip() for s in sents if len(s.strip()) > 1)
                    continue
                except Exception:
                    pass
            try:
                sents = self._sent_tokenizer.tokenize(blk)
                results.extend(s.strip() for s in sents if len(s.strip()) > 1)
            except Exception:
                raw = re.split(r"(?<=[.!?])\s+", blk)
                results.extend(s.strip() for s in raw if len(s.strip()) > 1)
        return results

    def tokenize_words(self, text: str, alpha_only: bool = True) -> List[str]:
        """Tokenize text into words using NLTK's word tokenizer."""
        if not text or not text.strip():
            return []
        clean_text = self.strip_markdown(text)
        tokens: List[str]
        if self._punkt_available:
            try:
                tokens = nltk.tokenize.word_tokenize(clean_text)
            except Exception:
                tokens = self._word_tokenizer.tokenize(clean_text)
        else:
            # Built-in NLTK TreebankWordTokenizer works without external corpus downloads
            tokens = self._word_tokenizer.tokenize(clean_text)

        normalized: List[str] = []
        punct_set = set(string.punctuation)
        for tok in tokens:
            tok_clean = tok.strip(string.punctuation).lower()
            if not tok_clean or tok_clean in punct_set:
                continue
            if alpha_only and not re.search(r"[a-z]", tok_clean):
                continue
            normalized.append(tok_clean)
        return normalized

    def remove_stopwords(self, tokens: List[str]) -> List[str]:
        """Filter out English stopwords and very short noise tokens."""
        return [
            tok for tok in tokens
            if tok.lower() not in self._stop_words and len(tok) > 2
        ]

    def word_frequency(
        self,
        text: str,
        top_n: int = 15,
        exclude_stopwords: bool = True,
    ) -> List[Tuple[str, int]]:
        """Compute word frequency distribution using NLTK FreqDist."""
        tokens = self.tokenize_words(text, alpha_only=True)
        if exclude_stopwords:
            tokens = self.remove_stopwords(tokens)
        if not tokens:
            return []
        fdist = FreqDist(tokens)
        return fdist.most_common(top_n)

    def extract_keywords(self, text: str, top_n: int = 10) -> List[Tuple[str, int]]:
        """Extract top weighted keywords (unigrams + frequent bigrams) from text."""
        tokens = self.remove_stopwords(self.tokenize_words(text, alpha_only=True))
        if not tokens:
            return []

        unigram_freq = FreqDist(tokens)
        # Identify meaningful adjacent two-word phrases
        bigrams = [f"{tokens[i]} {tokens[i + 1]}" for i in range(len(tokens) - 1)]
        bigram_freq = FreqDist(bigrams)

        combined: Dict[str, int] = dict(unigram_freq)
        for bg, count in bigram_freq.items():
            if count >= 2:
                combined[bg] = count

        ranked = sorted(combined.items(), key=lambda item: (-item[1], item[0]))
        return ranked[:top_n]

    def detect_domain(self, topic: str) -> Tuple[str, List[str]]:
        """Classify topic domain and return domain-relevant semantic keywords."""
        topic_tokens = set(self.tokenize_words(topic, alpha_only=True))
        best_domain = "General Technology & Industry"
        best_keywords = list(_GENERAL_KEYWORDS)
        best_hits = 0

        for config in _DOMAIN_EXPANSIONS.values():
            triggers = config["triggers"]
            hits = len(topic_tokens & triggers)  # type: ignore[operator]
            if hits > best_hits:
                best_hits = hits
                best_domain = str(config["domain_label"])
                best_keywords = list(config["keywords"])  # type: ignore[arg-type]

        return best_domain, best_keywords

    def analyze_topic(self, topic: str, max_keywords: int = 8) -> Dict[str, object]:
        """Validate and analyze a user-provided topic string using NLTK."""
        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("Topic cannot be empty. Please enter a valid blog topic.")

        cleaned_topic = re.sub(r"\s+", " ", topic.strip())
        if len(cleaned_topic) < 3 or not re.search(r"[A-Za-z]{2,}", cleaned_topic):
            raise ValueError(
                "Please enter a descriptive topic with at least one meaningful word."
            )

        raw_tokens = self.tokenize_words(cleaned_topic, alpha_only=True)
        core_tokens = self.remove_stopwords(raw_tokens)
        if not core_tokens:
            core_tokens = raw_tokens

        domain_label, domain_keywords = self.detect_domain(cleaned_topic)

        # Build deduplicated keyword list prioritizing the exact topic phrase and core terms
        keywords: List[str] = []
        seen = set()

        def _add_kw(term: str) -> None:
            key = term.strip().lower()
            if key and key not in seen:
                seen.add(key)
                keywords.append(key)

        if len(raw_tokens) <= 4:
            _add_kw(cleaned_topic.lower())
        for tok in core_tokens:
            _add_kw(tok)
        for kw in domain_keywords:
            if len(keywords) >= max_keywords:
                break
            _add_kw(kw)

        # Infer likely search intent from topic phrasing
        lower_topic = cleaned_topic.lower()
        if any(w in lower_topic for w in ("how", "guide", "tutorial", "build", "steps")):
            intent = "Instructional / How-To"
        elif any(w in lower_topic for w in ("vs", "compare", "comparison", "best", "top")):
            intent = "Comparative / Evaluative"
        else:
            intent = "Informational / Educational"

        return {
            "topic": cleaned_topic,
            "tokens": raw_tokens,
            "core_terms": core_tokens,
            "keywords": keywords[:max_keywords],
            "domain": domain_label,
            "search_intent": intent,
            "nltk_punkt_active": self._punkt_available,
            "nltk_stopwords_active": self._stopwords_available,
        }

    @staticmethod
    def count_syllables(word: str) -> int:
        """Estimate syllable count in an English word using vowel-group rules."""
        cleaned = re.sub(r"[^a-z]", "", word.lower())
        if not cleaned:
            return 0
        if len(cleaned) <= 3:
            return 1

        # Remove silent trailing 'e', 'es', 'ed' where appropriate
        cleaned = re.sub(r"(?:[^laeiouy]es|ed|[^laeiouy]e)$", "", cleaned)
        cleaned = re.sub(r"^y", "", cleaned)
        vowel_groups = re.findall(r"[aeiouy]{1,2}", cleaned)
        return max(1, len(vowel_groups))

    def compute_readability(self, text: str) -> Dict[str, object]:
        """Calculate Flesch Reading Ease and Flesch-Kincaid Grade Level."""
        sentences = self.tokenize_sentences(text)
        words = self.tokenize_words(text, alpha_only=True)

        sentence_count = max(1, len(sentences))
        word_count = max(1, len(words))
        total_syllables = sum(self.count_syllables(w) for w in words)

        avg_sentence_length = word_count / sentence_count
        avg_syllables_per_word = total_syllables / word_count

        flesch_ease = 206.835 - (1.015 * avg_sentence_length) - (84.6 * avg_syllables_per_word)
        flesch_ease = round(max(0.0, min(100.0, flesch_ease)), 2)

        fk_grade = (0.39 * avg_sentence_length) + (11.8 * avg_syllables_per_word) - 15.59
        fk_grade = round(max(1.0, fk_grade), 2)

        if flesch_ease >= 80:
            label = "Easy (Conversational)"
        elif flesch_ease >= 65:
            label = "Standard (Clear & Accessible)"
        elif flesch_ease >= 50:
            label = "Fairly Standard (Blog/Article)"
        elif flesch_ease >= 35:
            label = "Moderately Technical"
        else:
            label = "Academic / Dense"

        return {
            "flesch_reading_ease": flesch_ease,
            "flesch_kincaid_grade": fk_grade,
            "readability_label": label,
            "avg_sentence_length": round(avg_sentence_length, 2),
            "avg_syllables_per_word": round(avg_syllables_per_word, 2),
            "total_syllables": total_syllables,
        }
