from uuid import UUID
from model.contacto import Contacto
from repository.contacto_repository import ContactoRepository
from repository.grupo_repository import GrupoRepository

class ContactoService:
    def __init__(self, contacto_repository: ContactoRepository, 
                 grupo_repository: GrupoRepository):
        self._contacto_repository = contacto_repository
        self._grupo_repository = grupo_repository

    def _validar(self, nombre:str, telefono:str, grupo_uuid: UUID):
        if not nombre.strip():
            raise ValueError("El nombre es obligatorio 😡")
        if not telefono.strip():
            raise ValueError("El numero de telefono es obligatorio 😡")
        if self._grupo_repository.get_by_uuid(grupo_uuid) is None:
            raise ValueError("Debes elegir un grupo valido")

    def crear(self, nombre:str, telefono: str, grupo_uuid: UUID) -> Contacto:
        self._validar(nombre, telefono, grupo_uuid)
        contacto = Contacto(nombre.strip(), telefono.strip(), grupo_uuid)
        self._contacto_repository.add(contacto)
        return contacto

    def listar(self) -> list[Contacto]:
        return self._contacto_repository.get_all()

    def eliminar(self, uuid: UUID) -> None:
        if not self._contacto_repository.delete(uuid):
            raise ValueError("El contacto no existe")

    def actualizar(self, uuid: UUID, nombre:str, telefono: str,
                   grupo_uuid: UUID) -> None:
        self._validar(nombre, telefono, grupo_uuid)
        contacto = self._contacto_repository.get_by_uuid(uuid)
        if contacto is None:
            raise ValueError("El contacto no existe")
        contacto.nombre = nombre.strip()
        contacto.telefono = telefono.strip()
        contacto.grupo_uuid = grupo_uuid
        self._contacto_repository.update(contacto)

    def eliminar(self, uuid: UUID) -> None:
        if not self._contacto_repository.delete(uuid):
            raise ValueError("El contacto no existe")

    def buscar(self, texto: str) -> list[Contacto]:
        texto = texto.strip().lower()
        if not texto:
            raise ValueError("Escribe un nombre o telefono para buscar")
        resultados = [c for c in self._contacto_repository.get_all()
                      if texto in c.nombre.lower() or texto in c.telefono]
        if not resultados:
            raise ValueError("El contacto no existe")
        return resultados
        
    def listar_por_grupo(self, grupo_uuid: UUID) -> list[Contacto]:
        return [c for c in self._contacto_repository.get_all()
                if c.grupo_uuid == grupo_uuid]
    
