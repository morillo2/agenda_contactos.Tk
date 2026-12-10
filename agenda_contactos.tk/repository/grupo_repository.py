from uuid import UUID
from model.grupo import Grupo

class GrupoRepository:
    def __init__(self):
        self._grupos: list[Grupo] = []

    def add(self, grupo: Grupo) -> None:
        self._grupos.append(grupo)

    def get_all(self) -> list[Grupo]:
        return list(self._grupos)

    def get_by_uuid(self, uuid: UUID) -> Grupo | None:
        for grupo in self._grupos:
            if grupo.uuid == uuid:
                return grupo
        return None

    def update(self, grupo: Grupo) -> bool:
        for i, actual in enumerate(self._grupos):
            if actual.uuid == grupo.uuid:
                self._grupos[i] = grupo
                return True
        return False

    def delete(self, uuid: UUID) -> bool:
        grupo = self.get_by_uuid(uuid)
        if grupo is None:
            return False
        self._grupos.remove(grupo)
        return True