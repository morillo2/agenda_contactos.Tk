from repository.grupo_repository import GrupoRepository
from repository.contacto_repository import ContactoRepository
from service.grupo_service import GrupoService
from service.contacto_service import ContactoService
from ui.app_window import AppWindow


def main():
    grupo_repo = GrupoRepository()
    contacto_repo = ContactoRepository()
    grupo_service = GrupoService(grupo_repo, contacto_repo)
    contacto_service = ContactoService(contacto_repo, grupo_repo)

    app = AppWindow(grupo_service, contacto_service)
    app.mainloop()


if __name__ == "__main__":
    main()