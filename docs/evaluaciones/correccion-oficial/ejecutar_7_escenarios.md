# Cómo ejecutar los 7 escenarios del corrector oficial

Este documento explica paso a cómo ejecutar los 7 escenarios del corrector oficial de la Academia Novit 2026 contra tu repositorio (`EnriqueAlejandro-PierottiCastillo`) y la planta simulada (`academia2026-tp`).

> Los escenarios son: `martes-tranquilo`, `tormenta-perfecta`, `fuga-sin-enlace`, `sin-luz`, `contratista`, `ataque`, `libre`.

---

## 1. Prerrequisitos

Antes de empezar, asegúrate de tener:

| Requisito | Detalle |
|-----------|---------|
| Docker Engine + Docker Compose v2 | `docker --version` y `docker compose version` deben funcionar |
| Ollama en el host | Debe estar corriendo `ollama serve` en `http://localhost:11434` |
| Modelo `qwen2.5:3b-instruct` | `ollama pull qwen2.5:3b-instruct` (o `LLM_ACTIVO=false` si solo pruebas flujo determinista) |
| Repositorio `academia2026-tp` | Clonado en tu máquina (la planta simulada) |
| Repositorio `EnriqueAlejandro-PierottiCastillo` | Tu solución PIA-3, con los últimos cambios de `main` |

---

## 2. Levantar la planta simulada (academia2026-tp)

La planta debe estar arriba **antes** de ejecutar el corrector.

```bash
# 1. Ir al directorio de la planta simulada
cd /ruta/a/academia2026-tp

# 2. Levantar la planta (sim, broker, enlace, visor, https)
docker compose up -d --build

# 3. Verificar que esté sana
curl.exe -s http://localhost:8100/api/planta  # Windows: usa curl.exe, no curl
```

La planta expone:
- API: `http://localhost:8100`
- MQTT: `localhost:1883`
- Red `planta-lan` (interna, compartida con PIA-3)

---

## 3. Preparar tu repositorio PIA-3

```bash
# 1. Ir a tu repositorio
cd /ruta/a/EnriqueAlejandro-PierottiCastillo

# 2. Asegurarte de estar en main y al día
git checkout main
git pull origin main

# 3. Copiar .env si no existe
cp .env.example .env
```

### Variables clave del `.env`

Revisa que estas variables estén correctas en tu `.env`:

| Variable | Valor sugerido | Nota |
|----------|----------------|------|
| `POSTGRES_PORT` | `55432` (o `55600` si 55432 está reservado en Windows) | Puerto host de PostgreSQL |
| `PLANTA_API_URL` | `http://sim:8100` | Usa `sim:8100` dentro de `planta-lan` |
| `MQTT_HOST` | `broker` | Dentro de `planta-lan` |
| `MQTT_PORT` | `1883` | Dentro de `planta-lan` |
| `ENLACE_CHECK_URL` | `http://enlace:8081/estado` | Dentro de `planta-lan` |
| `CENTRAL_PUERTO` | `8200` | Puerto de la Central de mantenimiento |
| `LLM_ACTIVO` | `true` | Requiere Ollama con `qwen2.5:3b-instruct` |
| `OLLAMA_URL` | `http://host.docker.internal:11434` | Ollama en el host |

> ⚠️ **No commitees tu `.env`. Está en `.gitignore`. El profe debe copiar `.env.example` y configurar sus propias credenciales (`CENTRAL_CREDENCIALES`, `NVIDIA_API_KEY`, etc.).

---

## 4. Ejecutar los 7 escenarios del corrector oficial

### Opción A: Ejecutar todos los escenarios seguidos (recomendado)

Desde el directorio de `academia2026-tp`:

```bash
python correccion/corregir.py ^
  --repo "C:\ruta\a\EnriqueAlejandro-PierottiCastillo" ^
  --escenarios martes-tranquilo tormenta-perfecta fuga-sin-enlace sin-luz contratista ataque libre ^
  --salida "docs/evaluaciones/correccion-oficial/"
```

En PowerShell, usa `\` o `^` para continuar línea, o ejecuta todo en una línea.

### Opción B: Ejecutar escenario por escenario

```bash
python correccion/corregir.py --repo "C:\ruta\a\EnriqueAlejandro-PierottiCastillo" --escenarios martes-tranquilo --salida <ruta/salida>
python correccion/corregir.py --repo "C:\ruta\a\EnriqueAlejandro-PierottiCastillo" --escenarios tormenta-perfecta --salida <ruta/salida>
# ... etc para cada escenario
```

### Qué hace el corrector automáticamente

1. Levanta la planta simulada (si no está arriba)
2. Construye la imagen Docker de tu solución PIA-3 (`docker compose -p alumno-... build`)
3. Para cada escenario:
   - Baja contenedores PIA-3 previos (`down -v --remove-orphans`)
   - Levanta contenedores PIA-3 (`up -d`)
   - Ejecuta el escenario con su reloj simulado
   - Espera el periodo de gracia (60 s)
   - Captura logs, métricas y resultado
   - Baja contenedores PIA-3 para el siguiente escenario
4. Genera un informe final con puntajes por criterio y escenario

### Ver el progreso en vivo (Windows / PowerShell)

Mientras el corrector corre, escribe el avance en:

```bash
docs/evaluaciones/correccion-oficial-ejecucion/ejecucion.log
```

Para verlo en tiempo real desde PowerShell (parado en este repo):

```powershell
Get-Content "docs/evaluaciones/correccion-oficial-ejecucion/ejecucion.log" -Wait
```

Salí con `Ctrl+C` cuando quieras: eso solo cierra la vista del log, **no detiene la corrida**.

---

## 5. Problemas conocidos y cómo evitarlos

### ❌ Conflicto de contenedores `pia3-*`

**Síntoma:** `Conflict. The container name "/pia3-mcp" is already in use`

**Causa:** Quedaron contenedores `pia3-*` levantados manualmente antes de correr el corrector.

**Solución:** Antes de ejecutar el corrector, elimina cualquier contenedor `pia3-*`:

```bash
docker rm -f pia3-mcp pia3-postgres pia3-sistema pia3-migraciones 2>$null
```

La planta simulada (`planta-*`) **debe seguir arriba**.

### ❌ `docker-compose.yml` con encoding roto

**Síntoma:** Caracteres `�` en lugar de acentos (`í`, `é`, `ñ`).

**Causa:** El archivo se guardó con codificación incorrecta en algún momento.

**Solución:** Restaurar desde Git si está commitado:

```bash
git restore docker-compose.yml
```

Si no está commitado, reescribir el archivo con UTF-8 correcto.

### ❌ `curl` en PowerShell

**Síntoma:** `Invoke-WebRequest : No se puede procesar el comando porque faltan uno o varios parámetros obligatorios: Uri.`

**Causa:** `curl` es alias de `Invoke-WebRequest` en PowerShell, no el binario real.

**Solución:** Usa `curl.exe` en lugar de `curl`.

### ❌ Puerto 55432 reservado en Windows

**Síntoma:** Error al hacer bind al puerto 55432 de PostgreSQL.

**Causa:** Windows reserva rangos dinámicos para Hyper-V/WSL.

**Solución:** Cambiar `POSTGRES_PORT=55600` en tu `.env` (el `.env.example` ya documenta esto).

---

## 6. Dónde ver los resultados

Después de terminar, busca:

| Archivo | Qué contiene |
|---------|--------------|
| `docs/evaluaciones/correccion-oficial/corrida-2026-11-30.md` | Informe detallado de la última corrida |
| `docs/evaluaciones/correccion-oficial/resultado.json` | Resultado estructurado (JSON) |
| `docs/evaluaciones/correccion-oficial/integridad_correccion.json` | Hashes SHA-256 de integridad |
| `docs/evaluaciones/correccion-oficial/meta.json` | Metadatos de la corrida |
| `academia2026-tp/correccion/corridas/EnriqueAlejandro-PierottiCastillo/` | Logs y métricas por escenario (en la planta simulada) |

---

## 7. Ejemplo de salida exitosa

```
== Corrección · EnriqueAlejandro-PierottiCastillo

**Nota: 92,0 / 100 · APRUEBA** (mínimo 60)

| Criterio | Peso | Valor | Puntos |
|----------|------|-------|--------|
| A1 Cobertura | 5 | 100 % | 5.0 |
| D1 Reglas de aprobación | 15 | 100 % | 15.0 |
| ... | ... | ... | ... |

Informe completo: docs/evaluaciones/correccion-oficial/corrida-2026-11-30.md
```

---

## 8. Si algo falla

1. Revisa que no queden contenedores `pia3-*` corriendo: `docker ps -a --filter "name=pia3-"`
2. Revisa que la planta esté arriba: `docker ps --filter "name=planta-"`
3. Revisa los logs del sistema PIA-3: `docker compose logs sistema`
4. Revisa los logs del MCP: `docker compose logs mcp`
5. Verifica que Ollama tenga `qwen2.5:3b-instruct`: `curl.exe -s http://localhost:11434/api/tags`

---

## 9. Limpiar entorno al terminar

Cuando hayas terminado de probar:

```bash
# Desde tu repositorio
cd /ruta/a/EnriqueAlejandro-PierottiCastillo
docker compose down -v --remove-orphans

# Desde la planta simulada
cd /ruta/a/academia2026-tp
docker compose down -v --remove-orphans
```

---

**Última corrida exitosa:** 30/11/2026 — **92,0/100 — APRUEBA** (7 escenarios, 0 eliminatorias, 0 mensajes inválidos).
