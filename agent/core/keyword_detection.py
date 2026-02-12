class SuspiciousWordMatcher:
    def __init__(self, suspicious_words=None):
        if suspicious_words is None:
            suspicious_words = ["password", "login", "admin", "hack", "exploit", "virus", "malware", "keylogger", "trojan"]
        self.suspicious_words = set(word.lower() for word in suspicious_words)

    def match_words(self, text):
        text_lower = text.lower()
        matches = []
        for word in self.suspicious_words:
            if word in text_lower:
                matches.append(word)
        return matches

class FrequencyCounter:
    def __init__(self):
        self.word_counts = {}

    def count_occurrences(self, words):
        for word in words:
            if word in self.word_counts:
                self.word_counts[word] += 1
            else:
                self.word_counts[word] = 1

    def get_total_count(self):
        return sum(self.word_counts.values())

    def reset_counts(self):
        self.word_counts.clear()

    def get_word_frequencies(self):
        return self.word_counts.copy()

class KeywordDetectionEngine:
    def __init__(self):
        self.matcher = SuspiciousWordMatcher()
        self.counter = FrequencyCounter()

    def detect_and_count(self, text):
        matches = self.matcher.match_words(text)
        self.counter.count_occurrences(matches)
        return len(matches)

    def get_suspicious_keyword_count(self):
        return self.counter.get_total_count()

    def reset_detection(self):
        self.counter.reset_counts()

    def get_detected_keywords(self):
        return self.counter.get_word_frequencies()
