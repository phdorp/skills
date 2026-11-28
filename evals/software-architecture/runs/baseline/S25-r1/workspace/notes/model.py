from dataclasses import dataclass, field


@dataclass(frozen=True)
class Note:
    id: int
    text: str
    created: str
    tags: tuple = field(default=())
