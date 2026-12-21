# Platforma za razmenu planinarskih staza i uspona

Projekat iz Distribuiranih računarskih sistema, tim 1.

Za kontrolnu tačku su urađene registracija, prijava i odjava. Svaki novi korisnik dobija ulogu planinara. Posle prijave se prikazuju ime, imejl i uloga.

Implementiran je i backend za upravljanje planinarskim stazama. Omogućeno je kreiranje staza, dobavljanje svih staza i dobavljanje pojedinačne staze. Samo korisnici sa ulogom autora mogu kreirati nove staze. Podaci se validiraju na serverskoj strani i čuvaju u MySQL bazi.

Implementiran je dnevnik prelazaka planinarskih staza. Planinarima i autorima omogućeno je evidentiranje prelazaka, pregled sopstvenog dnevnika i pregled svih evidentiranih prelazaka određene staze. Podaci se validiraju na klijentskoj i serverskoj strani i čuvaju u MySQL bazi.

Implementiran je servis za prikaz trenutnih vremenskih uslova na planinarskim stazama. Vremenski podaci se dobavljaju preko Open-Meteo API-ja na osnovu geografskih koordinata vrha staze i privremeno se čuvaju u Redis-u. Na stranici pojedinačne staze prikazuju se temperatura, brzina vetra, padavine i vidljivost.

## Prvo pokretanje

Potrebni su Python 3.14, Node.js 22 i Docker Desktop. MySQL i Redis se pokreću kroz Docker.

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
docker compose -f compose.local.yaml up -d --wait mysql redis
Set-Location Engine
.\.venv\Scripts\python.exe -m flask --app app db upgrade
.\.venv\Scripts\python.exe -m flask --app app run --host 127.0.0.1 --port 5000
```

U drugom terminalu iz glavnog foldera pokreni React.

```powershell
Set-Location Client
npm.cmd run dev
```

Otvori [http://127.0.0.1:5173](http://127.0.0.1:5173). Flask radi na portu 5000, MySQL na 13306, a Redis na 6379.

Za zaustavljanje pritisni `Ctrl+C` u oba terminala. Iz glavnog foldera pokreni `docker compose -f compose.local.yaml stop mysql redis`. Podaci u MySQL bazi ostaju sačuvani.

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
- Dnevnik prelazaka: 21 test.
- Vremenski servis i Redis keširanje: 8 testova.

Testovi planinarskih staza obuhvataju kreiranje, čuvanje podataka u bazi, proveru korisničkih dozvola, validaciju podataka i dobavljanje staza.

Testovi dnevnika prelazaka obuhvataju evidentiranje prelazaka, čuvanje podataka u bazi, proveru korisničkih dozvola, validaciju podataka, pregled sopstvenih prelazaka i pregled prelazaka određene staze.

Testovi vremenskog servisa obuhvataju obradu odgovora Open-Meteo API-ja, čitanje i upis podataka u Redis, postavljanje TTL-a, rad aplikacije bez Redis-a, dobavljanje vremenskih uslova za postojeću stazu i obradu grešaka.
Za pokretanje samo testova vremenskog servisa, uz pokrenutu
testnu MySQL bazu, iz direktorijuma `Engine` izvršiti:

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_weather.py -v
```

Rezultat: 8/8 uspešno izvršenih testova.


Komunikacija sa Redis-om i Open-Meteo API-jem simulirana
je pomoću unittest.mock biblioteke.

Trenutni rezultat: 76/76 uspešno izvršenih testova.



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

## Dnevnik prelazaka

Planinarima i autorima omogućeno je evidentiranje prelazaka planinarskih staza.

Za svaki prelazak čuvaju se:

- ID korisnika
- ID planinarske staze
- Datum prelaska
- Trajanje prelaska (min)
- Pređena distanca (km)
- Vremenski uslovi (sunny, cloudy, rain, snow, fog)

Tabela `crossings` povezana je sa tabelama `users` i `trails`
pomoću stranih ključeva.

Identitet korisnika koji evidentira prelazak određuje se na osnovu
JWT tokena prijavljenog korisnika.

### API endpointi

| Metoda | Endpoint | Opis | Pristup |
| --- | --- | --- | --- |
| POST | `/api/crossings` | Evidentiranje prelaska | Planinar i autor |
| GET | `/api/crossings/me` | Dobavljanje sopstvenih prelazaka | Planinar i autor |
| GET | `/api/crossings/trail/{id}` | Dobavljanje svih prelazaka određene staze | Javni |

Prelasci su sortirani prema datumu prelaska, od najnovijeg ka najstarijem.

## Frontend – dnevnik prelazaka

Implementirane su sledeće funkcionalnosti:

- Stranica ličnog dnevnika prelazaka.
- Forma za evidentiranje prelaska na stranici staze.
- Unos trajanja prelaska u satima i minutima.
- Prikaz svih evidentiranih prelazaka određene staze.
- Automatsko osvežavanje liste nakon uspešnog evidentiranja.
- Ograničavanje pristupa prema korisničkoj ulozi.
- Prikaz poruka o uspešnom evidentiranju i greškama validacije.

### Rute

| Ruta | Opis | Pristup |
| --- | --- | --- |
| `/dnevnik` | Pregled ličnog dnevnika prelazaka | Planinar i autor |
| `/staze/:id` | Pregled prelazaka staze | Javni |

Forma za evidentiranje prelaska dostupna je prijavljenim planinarima
i autorima na stranici pojedinačne staze.

### Provera frontenda

Ručno su testirani evidentiranje prelazaka sa različitih korisničkih
naloga, pregled sopstvenog dnevnika, prikaz svih prelazaka određene
staze i automatsko osvežavanje liste prelazaka.

Uspešno je izvršen produkcijski build frontenda pomoću komande
`npm.cmd run build` iz direktorijuma `Client`.

## Vremenski uslovi i Redis infrastruktura

Implementiran je servis za dobavljanje trenutnih vremenskih uslova na osnovu geografskih koordinata vrha planinarske staze.

Za dobavljanje vremenskih podataka koristi se eksterni Open-Meteo API.

Dobavljaju se sledeći podaci:

- Temperatura vazduha (°C)
- Brzina vetra (km/h)
- Padavine (mm)
- Vidljivost (m)

### Redis keširanje

Redis se koristi za privremeno čuvanje vremenskih podataka i smanjenje broja zahteva prema eksternom API-ju.

Ključ za keširanje formira se na osnovu geografske širine i dužine vrha staze, zaokruženih na dve decimale.

Primer ključa: `weather:45.15:19.71`

Podaci se čuvaju u JSON formatu sa podrazumevanim vremenom isteka (TTL) od 1800 sekundi, odnosno 30 minuta.

Prilikom zahteva za vremenskim podacima prvo se proverava Redis. Ukoliko podaci postoje, vraćaju se iz keša. U suprotnom se dobavljaju preko Open-Meteo API-ja i upisuju u Redis.

### Konfiguracija

| Promenljiva | Podrazumevana vrednost |
| --- | --- |
| `REDIS_URL` | `redis://127.0.0.1:6379/0` |
| `WEATHER_CACHE_TTL` | `1800` |

Redis se pokreće kao poseban Docker kontejner korišćenjem slike `redis:7-alpine`.

### API endpointi

| Metoda | Endpoint | Opis | Pristup |
| --- | --- | --- | --- |
| GET | `/api/trails/{id}/weather` | Dobavljanje trenutnih vremenskih uslova | Javni |

Primer uspešnog odgovora servera (HTTP 200):

```json
{
    "temperature": 12.5,
    "wind_speed": 15.0,
    "precipitation": 0.2,
    "visibility": 10000.0
}
```

### Obrada grešaka

U slučaju nedostupnosti Redis servera aplikacija nastavlja da dobavlja vremenske podatke direktno preko Open-Meteo API-ja.

Ukoliko vremenski podaci nisu dostupni u kešu, a eksterni vremenski servis nije dostupan, server vraća HTTP status 503.

Ukoliko tražena planinarska staza ne postoji, server vraća HTTP status 404.

## Frontend – vremenski uslovi

Na stranici pojedinačne planinarske staze implementirana je komponenta za prikaz trenutnih vremenskih uslova.

Komponenta prikazuje:

- Temperaturu vazduha
- Brzinu vetra
- Padavine
- Vidljivost izraženu u kilometrima
- Izvor vremenskih podataka

Implementirana je obrada učitavanja podataka i nedostupnosti vremenskog servisa.

### Provera funkcionalnosti

Ručno su testirani komunikacija sa Open-Meteo API-jem, čitanje i upis podataka u Redis, isticanje vremena važenja keša, rad aplikacije bez Redis servera i prikaz vremenskih podataka na stranici staze.

Implementirano je osam automatizovanih testova vremenskog servisa. Svi testovi su uspešno izvršeni.

Uspešno je izvršen i produkcijski build frontenda pomoću komande `npm.cmd run build` iz direktorijuma `Client`.