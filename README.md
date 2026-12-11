# license.naira-studio.com

Servicio de **licencias, entitlements y actualizaciones** del software de NAIRA STUDIO.
Da cobertura a las apps **Electron (JS)** de SUYOKA, a las apps **PyQt6 (Python)**
(IDEAL APPS / Kura, NairaDL / QuickTube) y a los compradores y backers de Kickstarter.

- **Diseño y arquitectura:** [DOCS/ARQUITECTURA.md](DOCS/ARQUITECTURA.md)
- **Sistema de actualizaciones:** [DOCS/ACTUALIZACIONES.md](DOCS/ACTUALIZACIONES.md)

## Stack

Django 5.2 + Django REST Framework + PyNaCl (Ed25519). SQLite en dev, PostgreSQL en prod.
Deploy **Linode 0-Docker** (venv + gunicorn + systemd + nginx).

| Elemento | Valor |
|---|---|
| Dominio | `license.naira-studio.com` |
| Puerto dev | `8057` |
| Puerto prod | `8046` |
| i18n | `de, en, es, fr, hi, it, ja, pt` |

## Puesta en marcha (local)

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe manage.py migrate
.\start_8057.ps1 -Migrate
```

`start_8057.ps1` autolocaliza el `.venv`, carga `.env`, genera una `SECRET_KEY`
temporal y arranca en `http://127.0.0.1:8057`.

## API (`/api/v1/`)

| Método | Endpoint | Para qué |
|---|---|---|
| `GET` | `/public-key` | Clave pública + `key_id` |
| `POST` | `/activate` | `{license_key, product, machine_id, app_version}` → `{token, entitlements}` |
| `POST` | `/validate` | `{token\|license_key, machine_id}` → `{valid, entitlements, update}` |
| `POST` | `/deactivate` | Libera un dispositivo |
| `POST` | `/refresh` | Renueva el token |
| `GET` | `/products` · `/products/<slug>` | Catálogo público |
| `GET` | `/releases/latest` | Última release + `mandatory` / `min_supported` |
| `GET` | `/releases/<product>/<channel>.json` | Feed `electron-updater` |
| `POST` | `/backers/redeem` | `{code\|email}` → `Customer` + licencias |
| `GET` | `/entitlements` | Derechos del cliente autenticado |
| `GET` | `/health` | Sonda systemd/nginx |

## Claves de firma Ed25519

La clave privada **nunca** sale del servidor. Genera un par por entorno:

```powershell
.\.venv\Scripts\python.exe -c "from signing.services import generate_keypair; print(generate_keypair())"
```

Copia el resultado a `SIGNING_PRIVATE_KEY_B64` / `SIGNING_PUBLIC_KEY_B64` del `.env`.
En dev, sin claves configuradas, se usa una clave derivada (solo para desarrollo).

## Backers de Kickstarter

```powershell
python manage.py import_backers backers.csv            # dry-run
python manage.py import_backers backers.csv --apply     # escribe
python manage.py import_backers backers.csv --apply --redeem
```

CSV: `email, name, backer_number, pledge_tier, pledge_amount`.

## SDKs

- `SDK/electron/` — SDK Electron (JS): licencias + `UpdateManager`.
- `SDK/python/naira_license/` — SDK Python/PyQt6: `UpdateChecker` + diálogos.
- `SDK/mock/` — ejemplos JSON para desarrollar apps sin backend.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

Gate anti-red i18n y `SECURE_SSL_REDIRECT = False if TESTING` aplicados en `config/settings`.
