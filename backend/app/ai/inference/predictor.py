from app.ai.nlp.query_parser import ParsedQuery, parse_shopping_query


class NLPredictor:
    """Unified inference entrypoint for intent classification and entity extraction."""

    def predict(self, text: str) -> ParsedQuery:
        return parse_shopping_query(text)


predictor = NLPredictor()
