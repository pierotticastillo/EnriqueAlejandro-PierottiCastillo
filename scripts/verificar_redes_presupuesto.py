"""Verificación estática de redes y presupuesto (P1-10).

Comprueba que el docker-compose.yml de PIA-3 cumple los límites
declarados en el plan:

* Presupuesto agregado de planta: 4 CPU / 8 GB
* postgres: 1.0 CPU / 1.5 GB
* migraciones: 0.5 CPU / 0.5 GB (efímero)
* sistema: 2.0 CPU / 3.0 GB
* mcp: 0.5 CPU / 0.5 GB
* reserva: 0.0 CPU / 2.0 GB

* Todas las redes de salida pasan por el proxy del enlace (enlace:3128)
  y las variables HTTP_PROXY / HTTPS_PROXY apuntan a él.
* Todos los servicios están en planta-lan o en una red interna válida
  (sin salida directa a internet).

Uso:
    python scripts/verificar_redes_presupuesto.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import yaml

COMPOSE_FILE = Path(__file__).resolve().parent.parent / "docker-compose.yml"

# Presupuesto declarado por servicio (CPU, memoria en GB)
# rag-indexar es efímero (perfil `rag`), no cuenta para el presupuesto continuo.
PRESUPUESTO_ESPERADO = {
    "postgres": (1.0, 1.5),
    "migraciones": (0.5, 0.5),
    "sistema": (2.0, 3.0),
    "mcp": (0.5, 0.5),
}

# Servicios efímeros que no cuentan para el presupuesto continuo
SERVICIOS_EFIMEROS = {"rag-indexar"}

# Redes internas válidas (no necesitan planta-lan ni proxy de salida)
REDES_INTERNAS_VALIDAS = {"interna", "debug"}

PRESUPUESTO_TOTAL_CPU = 4.0
PRESUPUESTO_TOTAL_MEMORIA_GB = 8.0


def _parse_memoria(valor: str) -> float:
    """Convierte una cadena de memoria de Docker a gigabytes."""
    valor = valor.upper().strip()
    if valor.endswith("G"):
        return float(valor[:-1])
    if valor.endswith("M"):
        return float(valor[:-1]) / 1024.0
    if valor.endswith("K"):
        return float(valor[:-1]) / (1024.0 * 1024.0)
    return float(valor)


def _parse_cpu(valor: str) -> float:
    """Convierte una cadena de CPU de Docker a número decimal."""
    return float(str(valor).replace("cpu", "").strip())


def main() -> int:
    errores: list[str] = []
    advertencias: list[str] = []

    with open(COMPOSE_FILE, encoding="utf-8") as f:
        compose = yaml.safe_load(f)

    servicios = compose.get("services", {})
    if not servicios:
        errores.append("No se encontraron servicios en el compose.")
        return 1

    total_cpu = 0.0
    total_memoria = 0.0

    for nombre, servicio in servicios.items():
        # 1. Límites de recursos definidos
        deploy = servicio.get("deploy", {})
        resources = deploy.get("resources", {})
        limits = resources.get("limits", {})
        cpus_str = limits.get("cpus")
        memoria_str = limits.get("memory")

        if cpus_str is None or memoria_str is None:
            advertencias.append(
                f"{nombre}: no tiene límites de CPU/memoria definidos en deploy.resources.limits"
            )
            continue

        cpus = _parse_cpu(cpus_str)
        memoria_gb = _parse_memoria(memoria_str)

        # Los servicios efímeros no cuentan para el presupuesto continuo
        if nombre not in SERVICIOS_EFIMEROS:
            total_cpu += cpus
            total_memoria += memoria_gb

        # 2. Verificar que esté en el presupuesto esperado
        if nombre in PRESUPUESTO_ESPERADO:
            cpu_esp, mem_esp = PRESUPUESTO_ESPERADO[nombre]
            if cpus != cpu_esp:
                advertencias.append(
                    f"{nombre}: CPU {cpus} != esperado {cpu_esp}"
                )
            if memoria_gb != mem_esp:
                advertencias.append(
                    f"{nombre}: memoria {memoria_gb} GB != esperado {mem_esp} GB"
                )

        # 3. Redes: debe estar en planta-lan o en una red interna válida
        networks = servicio.get("networks", [])
        if isinstance(networks, list):
            tiene_planta_lan = "planta-lan" in networks
            tiene_red_interna = bool(set(networks) & REDES_INTERNAS_VALIDAS)
            if not tiene_planta_lan and not tiene_red_interna:
                advertencias.append(
                    f"{nombre}: no está en planta-lan ni en red interna válida (redes: {networks})"
                )

        # 4. Variables de proxy: solo servicios en planta-lan necesitan proxy al enlace
        if "planta-lan" in networks:
            env = servicio.get("environment", {})
            if isinstance(env, dict):
                http_proxy = env.get("HTTP_PROXY", "")
                https_proxy = env.get("HTTPS_PROXY", "")
                if "enlace:3128" not in str(http_proxy):
                    advertencias.append(
                        f"{nombre}: HTTP_PROXY no apunta a enlace:3128 ({http_proxy})"
                    )
                if "enlace:3128" not in str(https_proxy):
                    advertencias.append(
                        f"{nombre}: HTTPS_PROXY no apunta a enlace:3128 ({https_proxy})"
                    )

    # 5. Verificar presupuesto total
    if total_cpu > PRESUPUESTO_TOTAL_CPU:
        errores.append(
            f"CPU total {total_cpu} excede el presupuesto de {PRESUPUESTO_TOTAL_CPU}"
        )
    if total_memoria > PRESUPUESTO_TOTAL_MEMORIA_GB:
        errores.append(
            f"Memoria total {total_memoria:.2f} GB excede el presupuesto de "
            f"{PRESUPUESTO_TOTAL_MEMORIA_GB} GB"
        )

    # Reporte
    print("=== Verificación P1-10: Redes y presupuesto ===")
    print(f"\nPresupuesto total: CPU {total_cpu}/{PRESUPUESTO_TOTAL_CPU}, "
          f"Memoria {total_memoria:.2f}/{PRESUPUESTO_TOTAL_MEMORIA_GB} GB")

    if errores:
        print("\n[ERRORES] (bloqueantes):")
        for e in errores:
            print(f"  - {e}")

    if advertencias:
        print("\n[ADVERTENCIAS] (revisar):")
        for a in advertencias:
            print(f"  - {a}")

    if not errores and not advertencias:
        print("\n[OK] Todo en orden: presupuesto y redes dentro de los límites.")
        return 0

    if errores:
        return 1

    # Solo advertencias, no bloqueantes
    print("\n[AVISO] Hay advertencias pero no errores bloqueantes.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
