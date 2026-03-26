# Mistrz Anagramów - Serwer

Serwer gry w anagramy napisany w C++ z wykorzystaniem BSD sockets i `poll()`.

## Wymagania

- **Kompilator:** g++ z obsługą C++17
- **System:** Linux / macOS
- **Python 3.7+** (do testów)

## Start

```bash
# Kompilacja
make

# Uruchomienie serwera
./anagram_server

# Serwer nasłuchuje na porcie 12345
```

## Struktura projektu

```
server/
├── include/
│   ├── game_state.hpp      # Logika gry
│   ├── protocol.hpp        # Protokół JSON
│   ├── server_handlers.hpp # Obsługa połączeń
│   ├── json.hpp            # nlohmann/json
│   └── slowa.txt           # Słownik
├── src/
│   ├── server.cpp          # Main loop serwera
│   ├── game_state.cpp      # Implementacja logiki
│   └── server_handlers.cpp # Handlery wiadomości
├── tests/                   # Testy Python
└── Makefile
```

### Wiadomości klienta

| Typ | Przykład |
|-----|----------|
| `nick_request` | `{"type": "nick_request", "nick": "Gracz1"}` |
| `game_request` | `{"type": "game_request"}` |
| `new_word` | `{"type": "new_word", "word": "KOT"}` |

### Odpowiedzi serwera

| Typ | Opis |
|-----|------|
| `nick_response` | `{"type": "nick_response", "response": "free" \| "taken"}` |
| `allow_join` | Potwierdzenie dołączenia |
| `game_state` | Litery, czas, ranking |
| `new_word_response` | `correct_word`, `wrong_word`, `word_taken` |
| `ranking_update` | Broadcast po poprawnym słowie |
| `player_left` | Gracz opuścił grę |
| `new_round` | Nowa runda |

## Testy

```bash
# Uruchom serwer
./anagram_server

# Uruchom testy
cd tests
python3 run_all_tests.py

# Lub szybki test
python3 demo.py --quick

# Demo
python3 demo.py
```

### Kategorie testów

| Plik | Opis |
|------|------|
| `test_protocol.py` | Testy protokołu (7 testów) |
| `test_game_logic.py` | Logika gry (5 testów) |
| `test_multiplayer.py` | Wielu graczy (5 testów) |
| `test_stress.py` | Obciążeniowe (5 testów) |
| `test_edge_cases.py` | Edge cases (9 testów) |

## Konfiguracja

Wszystkie parametry serwera są konfigurowane w pliku **`config.json`**:

```json
{
  "server": {
    "port": 12345,
    "buffer_size": 4096,
    "poll_timeout_ms": 1000
  },
  "game": {
    "round_duration": 180,
    "dictionary_path": "include/slowa.txt",
    "disconnected_player_timeout_seconds": 3600,
    "letter_generation": {
      "min_words_sample": 8,
      "max_words_sample": 12,
      "min_letters_count": 9,
      "max_letters_count": 10
    }
  }
}
```

## Zasady gry

1. Gracze dołączają z unikalnym nickiem
2. Serwer generuje 9-10 liter
3. Gracze tworzą słowa z dostępnych liter
4. Punkty = długość słowa
5. Runda trwa 180 sekund
6. Top 10 graczy w rankingu

## Makefile

```bash
make              # Kompilacja
make clean        # Czyszczenie
make rebuild      # Przebudowa
```

## Autorzy

