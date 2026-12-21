# Platforma za razmenu planinarskih staza i uspona

Projekat iz Distribuiranih računarskih sistema, tim 1.

Za kontrolnu tačku su urađene registracija, prijava i odjava. Svaki novi korisnik dobija ulogu planinara. Posle prijave se prikazuju ime, imejl i uloga.

Implementiran je i backend za upravljanje planinarskim stazama. Omogućeno je kreiranje staza, dobavljanje svih staza i dobavljanje pojedinačne staze. Samo korisnici sa ulogom autora mogu kreirati nove staze. Podaci se validiraju na serverskoj strani i čuvaju u MySQL bazi.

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

## Planinarske staze

Za svaku planinarsku stazu čuvaju se:

- Naziv staze
- Planinski masiv
- Dužina staze (km)
- Težina staze (easy, medium, hard)
- Nadmorska visina (m)
- Geografska širina i dužina vrha
- Procenjeno trajanje uspona (min)
- ID autora
- Datum i vreme kreiranja

### API endpointi

| Metoda | Endpoint | Opis | Pristup |
| --- | --- | --- | --- |
| POST | `/api/trails` | Kreiranje nove staze | Autor |
| GET | `/api/trails` | Dobavljanje svih staza | Javni |
| GET | `/api/trails/{id}` | Dobavljanje pojedinačne staze | Javni |

Za kreiranje staze potrebno je proslediti JWT token kroz Authorization zaglavlje.

Pregled planinarskih staza trenutno ne zahteva prijavu.


## Testovi

Testovi koriste posebnu MySQL bazu na portu 13307. Pokreću se iz glavnog foldera.

```powershell
docker compose -f compose.local.yaml up -d --wait mysql-test
Set-Location Engine
.\.venv\Scripts\python.exe -m pytest -q
Set-Location ..
docker compose -f compose.local.yaml stop mysql-test
```


### Pokrivenost testovima

- Autentifikacija i korisničke uloge: 23 testa.
- Planinarske staze: 24 testa.

Testovi planinarskih staza obuhvataju kreiranje, čuvanje podataka u bazi, proveru korisničkih dozvola, validaciju podataka i dobavljanje staza.

Trenutni rezultat: 47/47 uspešno izvršenih testova.


## Frontend – planinarske staze

Implementirane su sledeće funkcionalnosti:

- Osnovna navigacija aplikacije prilagođena ulozi korisnika.
- Početna stranica sa prikazom svih planinarskih staza.
- Stranica sa detaljnim podacima pojedinačne staze.
- Forma za kreiranje novih planinarskih staza.
- Ograničavanje pristupa formi isključivo korisnicima sa ulogom autora.
- Prikaz grešaka serverske validacije.
- Automatsko preusmeravanje na detalje uspešno kreirane staze.
- Responzivan prikaz forme.

### Rute

| Ruta | Opis | Pristup |
| --- | --- | --- |
| `/` | Lista planinarskih staza | Javni |
| `/staze/:id` | Detalji pojedinačne staze | Javni |
| `/staze/nova` | Kreiranje nove staze | Autor |

### Provera frontenda

Ručno su testirani prikaz staza, prikaz detalja, kreiranje staze, validacija podataka i ograničavanje pristupa prema ulozi korisnika.

Uspešno je izvršen i produkcijski build frontenda pomoću komande `npm.cmd run build` iz direktorijuma `Client`.
