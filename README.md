# BookMatcher

BookMatcher to aplikacja webowa do wymiany książek z mechaniką dopasowań (swipe), czatem i systemem zgłoszeń. Projekt oparty o Django.

## Funkcje

- Rejestracja i logowanie użytkowników.
- Dodawanie własnych książek i zarządzanie nimi.
- Dopasowania na podstawie wzajemnych polubień książek (swipe).
- Czat po uzyskaniu dopasowania.
- System zgłoszeń i moderacji.
- Profile użytkowników, znajomi i blokowanie.

## Stos technologiczny

- Python / Django
- PostgreSQL
- HTML/CSS/JS
- Docker (opcjonalnie)

## Wymagania

- Python 3.10+
- pip
- PostgreSQL (jeśli uruchamiasz bez Dockera)

## Zmienne środowiskowe

Projekt korzysta z PostgreSQL i wymaga ustawienia poniższych zmiennych:

- `POSTGRES_DB`
- `POSTGRES_USER`
- `POSTGRES_PASSWORD`
- `POSTGRES_HOST`
- `POSTGRES_PORT` (opcjonalnie, domyślnie 5432)

## Szybki start (lokalnie)

1. Ustaw zmienne środowiskowe PostgreSQL w systemie.
2. Zainstaluj zależności:
	- `pip install -r requirements.txt`
3. Wykonaj migracje:
	- `python manage.py migrate`
4. (Opcjonalnie) utwórz admina:
	- `python manage.py createsuperuser`
5. Uruchom serwer:
	- `python manage.py runserver`

Aplikacja będzie dostępna pod adresem: http://127.0.0.1:8000/

## Szybki start (Docker)

1. Uzupełnij plik `.env` (wartości dla PostgreSQL).
2. Uruchom:
	- `docker-compose up --build`
3. Aplikacja będzie dostępna pod: http://127.0.0.1:8000/

## Struktura projektu

- `books/` – logika książek i ofert.
- `users/` – logika użytkowników, czat, zgłoszenia.
- `core/` – strony główne i layout.
- `config/` – konfiguracja projektu Django.
- `book_covers/` – miniatury/okładki.

## Konfiguracja

Połączenie z PostgreSQL jest konfigurowane przez zmienne środowiskowe w `config/settings.py`.

## Licencja

MIT. Zobacz plik LICENSE.
