# Platforma za razmenu planinarskih staza i uspona

Projekat iz Distribuiranih računarskih sistema, tim 1.

Za kontrolnu tačku su urađene registracija, prijava i odjava. Svaki novi korisnik dobija ulogu planinara. Posle prijave se prikazuju ime, imejl i uloga.

## Prvo pokretanje

Potrebni su Python 3.14, Node.js 22 i Docker Desktop. MySQL se pokreće kroz Docker.

Pokreni Docker Desktop i otvori PowerShell u glavnom folderu projekta. Ove komande se pokreću samo prvi put.

```powershell
py -3.14 init_env.py
py -3.14 -m venv Engine\.venv
.\Engine\.venv\Scripts\python.exe -m pip install -r Engine\requirements.txt -c Engine\requirements.lock
npm.cmd ci --prefix Client
```

Ako već imaš `.env`, preskoči prvu komandu.

## Pokretanje aplikacije

U prvom terminalu pokreni bazu i Flask.

```powershell
docker compose -f compose.local.yaml up -d --wait mysql
Set-Location Engine
.\.venv\Scripts\python.exe -m flask --app app db upgrade
.\.venv\Scripts\python.exe -m flask --app app run --host 127.0.0.1 --port 5000
```

U drugom terminalu iz glavnog foldera pokreni React.

```powershell
Set-Location Client
npm.cmd run dev
```

Otvori [http://127.0.0.1:5173](http://127.0.0.1:5173). Flask radi na portu 5000, a MySQL na 13306.

Za zaustavljanje pritisni `Ctrl+C` u oba terminala. Iz glavnog foldera pokreni `docker compose -f compose.local.yaml stop mysql`. Podaci ostaju sačuvani.

## Demo nalozi

U folderu `Engine` pokreni `.\.venv\Scripts\python.exe -m flask --app app demo-users` i unesi lozinku koju želiš da koristiš za sva tri naloga.

- Planinar – `hiker@example.com`
- Autor – `author@example.com`
- Administrator – `admin@example.com`

Za prijavu se koristi JWT koji važi 30 minuta. Odjava briše token iz pregledača, ali on na serveru važi do isteka.

## Testovi

Testovi koriste posebnu MySQL bazu na portu 13307. Pokreću se iz glavnog foldera.

```powershell
docker compose -f compose.local.yaml up -d --wait mysql-test
Set-Location Engine
.\.venv\Scripts\python.exe -m pytest -q
Set-Location ..
docker compose -f compose.local.yaml stop mysql-test
```
