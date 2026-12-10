from uuid import UUID
from model.grupo import Grupo
from repository.grupo_repository import GrupoRepository
from repository.contacto_repository import ContactoRepository

class GrupoService:
    def __init__(self, grupo_repository: GrupoRepository,
                 contacto_repository: ContactoRepository):
        self._grupo_repository = grupo_repository
        self._contacto_repository = contacto_repository

    def crear(self, nombre:str) -> Grupo:
        nombre = nombre.strip()
        if not nombre:
            raise ValueError("El nombre del grupo es obligatorio 😡")
        grupo = Grupo(nombre)
        self._grupo_repository.add(grupo)
        return grupo

    def listar(self) -> list[Grupo]:
        return self._grupo_repository.get_all()

    def obtener(self, uuid: UUID) -> Grupo | None:
        return self._grupo_repository.get_buy_uuid(uuid)

    def actualizar(self, uuid: UUID, nombre: str) -> None:
        nombre = nombre.strip()
        if not nombre:
            raise ValueError("El nombre del grupo es obligatorio 😡")
        grupo = self._grupo_repository.get_buy_uuid(uuid)
        if grupo is None:
            raise ValueError("El grupo no existe")
        grupo.nombre = nombre
        self._grupo_repository.update(grupo)

    def eliminar(self, uuid: UUID) -> None:
        if not self._grupo_repository.delete(uuid):
            raise ValueError("El grupo no existe")
        for contacto in self._contacto_repository.get_all():
            if contacto.grupo_uuid == uuid:
                self._contacto_repository.delete(contacto.uuid)

        