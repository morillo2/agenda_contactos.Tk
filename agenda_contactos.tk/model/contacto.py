from dataclasses import dataclass, field
from uuid import UUID, uuid4

@dataclass
class Contacto:
    nombre: str
    telefono: str
    grupo_uuid: UUID
    uuid: UUID = field(default_factory=uuid4)

    