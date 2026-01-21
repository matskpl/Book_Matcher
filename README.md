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
- SQLite (domyślnie w repo)
- HTML/CSS/JS
- Docker (opcjonalnie)

## Wymagania

- Python 3.10+
- pip

## Szybki start (lokalnie)

1. Zainstaluj zależności:
	- `pip install -r requirements.txt`
2. Wykonaj migracje:
	- `python manage.py migrate`
3. (Opcjonalnie) utwórz admina:
	- `python manage.py createsuperuser`
4. Uruchom serwer:
	- `python manage.py runserver`

Aplikacja będzie dostępna pod adresem: http://127.0.0.1:8000/

## Szybki start (Docker)

1. Uruchom:
	- `docker-compose up --build`
2. Aplikacja będzie dostępna pod: http://127.0.0.1:8000/

## Struktura projektu

- `books/` – logika książek i ofert.
- `users/` – logika użytkowników, czat, zgłoszenia.
- `core/` – strony główne i layout.
- `config/` – konfiguracja projektu Django.
- `book_covers/` – miniatury/okładki.

## Konfiguracja

Domyślnie używana jest baza SQLite (`db.sqlite3`). Jeśli chcesz użyć innej bazy, zaktualizuj ustawienia w `config/settings.py`.

## Licencja

Brak zdefiniowanej licencji. Dodaj odpowiednią licencję przed publikacją publiczną.
