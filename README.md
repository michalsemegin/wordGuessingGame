# Mistrz Anagramów

Multiplayer word guessing game (anagram game) with a **C++ TCP server** and a **Python/Tkinter client**.

Players connect to a shared server, receive a set of 9–10 letters, and race to form as many valid Polish words as possible within a 180-second round. Points equal the length of the guessed word.

---

## Architecture

```
wordGuessingGame/
├── server/          # C++ game server (BSD sockets, poll())
│   ├── include/     # Headers: game logic, protocol, JSON, dictionary
│   ├── src/         # Source: server loop, game state, message handlers, config
│   ├── tests/       # Python integration tests
│   ├── config.json  # Server configuration
│   └── Makefile
└── client/          # Python/Tkinter GUI client
    ├── frames/      # UI frames: connection, nick, game
    ├── app.py       # Main application
    ├── network.py   # TCP client / JSON protocol
    └── main.py      # Entry point
```

---

## Requirements

| Component | Requirement |
|-----------|-------------|
| Server    | g++ (C++17), Linux / macOS |
| Client    | Python 3.7+, tkinter |
| Tests     | Python 3.7+ |

---

## Quick Start

### 1. Build & run the server

```bash
cd server
make
./anagram_server
# Listening on port 12345
```

### 2. Run the client

```bash
cd client
python3 main.py
```

Enter the server IP and port `12345`, choose a unique nickname, and start playing.

---

## Gameplay

1. Connect to the server and pick a unique nickname.
2. You receive 9–10 letters shared with all players.
3. Type words that can be formed from those letters and press Enter.
4. **Points = length of the word** (each word can only be claimed once).
5. A round lasts **180 seconds**. Top 10 players are shown in a live ranking.
6. A new round starts automatically after each round ends.

---

## Protocol (JSON over TCP)

### Client → Server

| Type | Payload |
|------|---------|
| `nick_request` | `{"type": "nick_request", "nick": "Gracz1"}` |
| `game_request`  | `{"type": "game_request"}` |
| `new_word`      | `{"type": "new_word", "word": "KOT"}` |

### Server → Client

| Type | Description |
|------|-------------|
| `nick_response` | `"free"` or `"taken"` |
| `allow_join` / `reject_join` | Join accepted or rejected (round ending) |
| `game_state` | Letters, time left, guessed words, ranking |
| `new_word_response` | `correct_word`, `wrong_word`, `word_taken`, `invalid_word`, `round_not_active` |
| `ranking_update` | Broadcast ranking after each correct word |
| `new_round` | New round started with fresh letters |
| `round_over` | Round ended |

---

## Configuration

Edit `server/config.json` to adjust server parameters:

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

---

## Running Tests

```bash
cd server
./anagram_server &   # server must be running

cd tests
python3 run_all_tests.py   # full test suite
python3 demo.py            # interactive demo
python3 demo.py --quick    # quick smoke test
```

| Test file | Coverage |
|-----------|----------|
| `test_protocol.py`   | Protocol messages (7 tests) |
| `test_game_logic.py` | Game logic (5 tests) |
| `test_multiplayer.py`| Multiple clients (5 tests) |
| `test_stress.py`     | Stress / load (5 tests) |
| `test_edge_cases.py` | Edge cases (9 tests) |

---

## Makefile (server)

```bash
make          # compile
make clean    # remove build artifacts
make rebuild  # clean + compile
```
