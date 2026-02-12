class WeightedRuleBasedModel:
    def __init__(self, weights=None):
        if weights is None:
            weights = {
                'keywords': 0.5,
                'blacklisted_apps': 0.3,
                'pattern_anomalies': 0.2
            }
        self.weights = weights

    def calculate_risk(self, keyword_count, blacklisted_app_time, pattern_anomalies):
        risk = (keyword_count * self.weights['keywords'] +
                blacklisted_app_time * self.weights['blacklisted_apps'] +
                pattern_anomalies * self.weights['pattern_anomalies'])
        return risk

class Normalization:
    @staticmethod
    def normalize_to_100(risk_score, max_possible_risk=50):
        # Assuming max_possible_risk is a reasonable upper bound
        normalized = min(100, (risk_score / max_possible_risk) * 100)
        return round(normalized, 2)

class RiskScoringEngine:
    def __init__(self):
        self.model = WeightedRuleBasedModel()
        self.normalizer = Normalization()

    def compute_risk_score(self, keyword_count, blacklisted_app_time, pattern_anomalies):
        raw_risk = self.model.calculate_risk(keyword_count, blacklisted_app_time, pattern_anomalies)
        normalized_risk = self.normalizer.normalize_to_100(raw_risk)
        return normalized_risk

    def get_risk_category(self, score):
        if score <= 30:
            return "Low"
        elif score <= 70:
            return "Medium"
        else:
            return "High"
