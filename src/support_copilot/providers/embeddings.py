from __future__ import annotations

from math import sqrt

from support_copilot.providers.base import EmbeddingProvider


class HashEmbeddingProvider(EmbeddingProvider):
    def __init__(self, dimensions: int = 32) -> None:
        self.dimensions = dimensions

    def embed_text(self, text: str) -> list[float]:
        vector = [0.0] * self.dimensions
        for token in text.lower().split():
            index = hash(token) % self.dimensions
            vector[index] += 1.0
        norm = sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]
