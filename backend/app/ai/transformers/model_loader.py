from typing import Any


class ModelRegistry:
    """Lazy registry for lightweight local or transformer models."""

    def __init__(self) -> None:
        self._models: dict[str, Any] = {}

    def get(self, name: str) -> Any | None:
        return self._models.get(name)

    def register(self, name: str, model: Any) -> None:
        self._models[name] = model


model_registry = ModelRegistry()
