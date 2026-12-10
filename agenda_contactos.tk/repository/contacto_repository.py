from uuid import UUID
from model.contacto import Contacto

class ContactoRepository:
    def __init__(self):
        self._contactos: list[Contacto] = []

    def add(self, contacto: Contacto) -> None:
        self._contactos.append(contacto)

    def get_all(self) -> list[Contacto]:
        return list(self._contactos)

    def get_by_uuid(self, uuid: UUID) -> Contacto | None:
        for contacto in self._contactos:
            if contacto.uuid == uuid:
                return contacto
        return None

    def update(self, contacto: Contacto) -> bool:
        for i, actual in enumerate(self._contactos):
            if actual.uuid == contacto.uuid:
                self._contactos[i] = contacto
                return True
        return False

    def delete(self, uuid: UUID) -> bool:
        contacto = self.get_by_uuid(uuid)
        if contacto is None:
            return False
        self._contactos.remove(contacto)
        return True