def classify(extraction, model):
    return {**extraction, "model": model, "confidence": 0.99}
