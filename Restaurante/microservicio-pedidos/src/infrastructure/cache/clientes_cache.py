from threading import Lock


class ClientesCache:
    """Cache local en memoria para validacion cruzada de clientes."""

    def __init__(self) -> None:
        self._clientes: dict[str, dict] = {}
        self._lock = Lock()

    def upsert(self, payload: dict) -> None:
        cliente_id = payload.get("id")
        if not cliente_id:
            return
        with self._lock:
            self._clientes[cliente_id] = {
                "id": cliente_id,
                "nombre": payload.get("nombre"),
                "cel": payload.get("cel"),
                "email": payload.get("email"),
            }

    def exists(self, cliente_id: str) -> bool:
        with self._lock:
            return cliente_id in self._clientes

    def all(self) -> list[dict]:
        with self._lock:
            return list(self._clientes.values())


clientes_cache = ClientesCache()
