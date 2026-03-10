# IT-Læringsplattform med Admin og Bruker

## Introduksjon

Dette prosjektet er en nettbasert læringsplattform utviklet for å publisere og organisere **IT-relatert læringsinnhold**. Plattformen gjør det mulig for en administrator å legge ut opplæringsmateriell innenfor ulike IT-temaer, mens brukere kan lese innhold, lære konsepter og løse oppgaver.

Prosjektet demonstrerer bruk av:

* Webutvikling
* Databaser
* Brukerautentisering
* Systemdesign
* Backend og frontend utvikling

Systemet er utviklet som et praktisk **IT-prosjekt for læring og demonstrasjon av moderne webteknologi**.

---

# Formål

Formålet med prosjektet er å utvikle en plattform hvor brukere kan lære **grunnleggende og videregående IT-kunnskap** gjennom strukturert innhold og oppgaver.

Plattformen organiserer læringsmateriale i seksjoner og subseksjoner slik at brukere enkelt kan navigere mellom ulike IT-temaer.

Eksempler på læringsområder:

* Nettverk
* Programmering
* Operativsystemer
* IT-sikkerhet
* Databaser
* Webutvikling

---

# Hovedfunksjoner

## Admin

Administrator har tilgang til full administrasjon av plattformen.

Admin kan:

* Opprette seksjoner
* Redigere seksjoner
* Slette seksjoner
* Opprette subseksjoner
* Legge til læringsinnhold
* Opprette oppgaver
* Administrere brukere

Dette gjøres via et administrasjonspanel.

---

## Bruker

Vanlige brukere kan:

* Logge inn
* Navigere mellom IT-temaer
* Lese læringsinnhold
* Se bilder og videoer
* Løse oppgaver
* Teste kunnskapen sin

---

# Eksempel på seksjonsstruktur

## Nettverk

* IP-adresser
* OSI-modellen
* TCP/IP
* Routing og switching

## Programmering

* Python grunnleggende
* Variabler og datastrukturer
* Funksjoner
* Enkle algoritmer

## Webutvikling

* HTML
* CSS
* JavaScript
* Backend med Flask

## IT-Sikkerhet

* Passord og autentisering
* Kryptering
* Nettverkssikkerhet
* Vanlige angrep (phishing, brute force)

## Databaser

* Relasjonsdatabaser
* SQL
* Database-design
* ORM med SQLAlchemy

---

# Oppgaver i plattformen

Brukere kan teste kunnskapen sin gjennom oppgaver som:

## Quiz

Flervalgsspørsmål om IT-konsepter.

## Praktiske oppgaver

Eksempler:

* Hva er forskjellen mellom **TCP og UDP**?
* Skriv en enkel **Python-funksjon**
* Forklar hva en **IP-adresse** brukes til
* Hva gjør følgende **SQL-spørring**?

## Interaktive øvelser

* Små kodeoppgaver
* Debugging-oppgaver
* Enkle programmeringsutfordringer

---

# Eksempel på læringsinnhold

## Tema: IP-adresser

En IP-adresse er en unik identifikator som brukes for å identifisere en enhet i et nettverk.

Eksempel:

IPv4

```
192.168.1.1
```

IPv6

```
2001:0db8:85a3:0000:0000:8a2e:0370:7334
```

Oppgave:

Hva brukes en IP-adresse til i et nettverk?

---

# Teknologier brukt

## Backend

* Python
* Flask
* Flask-Login
* SQLAlchemy

## Frontend

* HTML5
* CSS3
* JavaScript

## Database

* MariaDB
  eller
* SQLite

## Versjonskontroll

* Git
* GitHub

---

# Database Design

Plattformen bruker en relasjonsdatabase med følgende hovedtabeller.

## Users

| Felt          | Beskrivelse        |
| ------------- | ------------------ |
| id            | unik bruker-ID     |
| username      | brukernavn         |
| password_hash | kryptert passord   |
| role          | admin eller bruker |

---

## Sections

| Felt        | Beskrivelse |
| ----------- | ----------- |
| id          | seksjons-ID |
| title       | tittel      |
| description | beskrivelse |

---

## Subsections

| Felt        | Beskrivelse           |
| ----------- | --------------------- |
| id          | subseksjons-ID        |
| section_id  | referanse til seksjon |
| title       | tittel                |
| description | beskrivelse           |

---

## Content

| Felt          | Beskrivelse              |
| ------------- | ------------------------ |
| id            | innholds-ID              |
| subsection_id | referanse til subseksjon |
| content_type  | tekst / bilde / video    |
| content_data  | selve innholdet          |

---

## Tasks

| Felt             | Beskrivelse              |
| ---------------- | ------------------------ |
| id               | oppgave-ID               |
| subsection_id    | referanse til subseksjon |
| task_description | oppgavetekst             |
| answer_key       | fasit (valgfritt)        |

---

# Prosjektstruktur

Eksempel på prosjektstruktur:

```
project/
│
├── app.py
├── models.py
├── database.db
│
├── templates/
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── sections.html
│
├── static/
│   ├── css/
│   ├── js/
│   ├── images/
│
├── README.md
└── requirements.txt
```

---

# Installasjon

## 1 Installer Python

https://www.python.org/

---

## 2 Klon prosjektet

```
git clone https://github.com/dittbrukernavn/it-learning-platform.git
```

---

## 3 Installer avhengigheter

```
pip install flask flask-login flask-sqlalchemy
```

---

## 4 Start serveren

```
python app.py
```

---

## 5 Åpne nettleser

```
http://localhost:5000
```

---

# Universell utforming (UU)

Plattformen utvikles med fokus på tilgjengelighet:

* god kontrast
* navigasjon med tastatur
* ARIA-attributter
* tydelig struktur

Dette gjør systemet mer tilgjengelig for brukere med ulike behov.

---

# Dokumentasjon

Prosjektet dokumenteres med:

* README
* database-diagram
* systemdiagram
* brukerveiledning
* GitHub commit-logg
* GitHub Projects (Kanban)

---

# Milepæler

## Uke 1–2

Planlegging og database-design

## Uke 3

Flask server og autentisering

## Uke 4

CRUD-funksjoner for admin

## Uke 5

Frontend og navigasjon

## Uke 6

Oppgaver og interaktivitet

## Uke 7

Testing og feilretting

## Uke 8

Ferdig prosjekt og presentasjon

---

# Ferdigheter prosjektet demonstrerer

Dette prosjektet viser kompetanse innen:

* Backend utvikling
* Databasedesign
* SQL og ORM
* Autentisering og sikkerhet
* Frontend utvikling
* Webarkitektur
* Dokumentasjon
* Versjonskontroll

---

# Målgruppe

Plattformen er laget for:

* IT-studenter
* Yrkesfag IT
* Personer som ønsker å lære grunnleggende IT
* Demonstrasjon av et IT-prosjekt
