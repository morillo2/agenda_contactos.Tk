from dataclasses import dataclass, field
from uuid import UUID, uuid4

@dataclass
class Grupo:
    nombre: str
    uuid: UUID = field(default_factory=uuid4)