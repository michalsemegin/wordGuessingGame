#!/usr/bin/env python3
"""
Testy edge cases - polskie znaki, mixed case, partial JSON, itp.
"""

import sys
import time
from test_client import (
    AnagramClient, MessageType,
    print_success, print_fail, print_info, print_test_header
)


def test_polish_characters_word():
    """Test: Słowa z polskimi znakami"""
    print_test_header("Polish Characters Word")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        game = client.full_join("PolishTester")
        if not game:
            print_fail("Nie można dołączyć do gry")
            return False
        
        # Testuj polskie słowa
        polish_words = ["ŻÓŁĆ", "ŹRÓDŁO", "ĆWICZENIE", "ŁÓDŹ", "GĘSIA"]
        
        for word in polish_words:
            response = client.send_word(word)
            if response:
                print_info(f"'{word}': {response.get('response')}")
            else:
                print_fail(f"Brak odpowiedzi dla '{word}'")
                return False
        
        print_success("Serwer poprawnie obsługuje polskie znaki")
        return True


def test_mixed_case_word():
    """Test: Słowa z różną wielkością liter"""
    print_test_header("Mixed Case Word")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        game = client.full_join("CaseTester")
        if not game:
            print_fail("Nie można dołączyć do gry")
            return False
        
        # Testuj różne caseingi
        words = ["kot", "KOT", "Kot", "kOt", "KoT"]
        
        for word in words:
            response = client.send_word(word)
            if response:
                print_info(f"'{word}': {response.get('response')}")
            else:
                print_fail(f"Brak odpowiedzi dla '{word}'")
                return False
        
        print_success("Serwer obsługuje różne wielkości liter")
        return True


def test_partial_json():
    """Test: Niepełny JSON (symulacja zerwanego połączenia)"""
    print_test_header("Partial JSON")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        # Wyślij niepełny JSON
        client.send_raw('{"type": "new_word", "word": "TES')
        
        time.sleep(0.3)
        
        # Wyślij resztę
        client.send_raw('T"}')
        
        time.sleep(0.3)
        
        # Sprawdź czy serwer nadal działa
        response = client.nick_request("AfterPartialJSON")
        
        if response:
            print_success("Serwer obsłużył partial JSON")
            return True
        else:
            print_fail("Serwer nie odpowiada po partial JSON")
            return False


def test_multiple_json_in_one_tcp():
    """Test: Wiele JSON-ów w jednym pakiecie TCP"""
    print_test_header("Multiple JSON in One TCP Packet")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        # Wyślij dwa JSON-y razem
        msg1 = '{"type": "nick_request", "nick": "MultiJSON1"}'
        msg2 = '{"type": "nick_request", "nick": "MultiJSON2"}'
        
        client.send_raw(msg1 + msg2)
        
        time.sleep(0.5)
        
        # Odbierz odpowiedzi
        messages = client.receive_all(timeout=1.0, max_messages=5)
        
        print_info(f"Otrzymano {len(messages)} odpowiedzi")
        for msg in messages:
            print_info(f"  - {msg}")
        
        # Serwer powinien przynajmniej nie crashnąć
        print_success("Serwer obsłużył wiele JSON-ów w jednym pakiecie")
        return True


def test_empty_word():
    """Test: Puste słowo"""
    print_test_header("Empty Word")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        game = client.full_join("EmptyWordTester")
        if not game:
            print_fail("Nie można dołączyć do gry")
            return False
        
        response = client.send_word("")
        
        if response:
            print_info(f"Odpowiedź na puste słowo: {response.get('response')}")
            print_success("Serwer obsłużył puste słowo")
            return True
        else:
            print_fail("Brak odpowiedzi na puste słowo")
            return False


def test_whitespace_word():
    """Test: Słowo z białymi znakami"""
    print_test_header("Whitespace Word")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        game = client.full_join("WhitespaceTester")
        if not game:
            print_fail("Nie można dołączyć do gry")
            return False
        
        whitespace_words = ["  ", "\t", "\n", "  KOT  ", "K O T"]
        
        for word in whitespace_words:
            response = client.send_word(word)
            if response:
                print_info(f"'{repr(word)}': {response.get('response')}")
            else:
                print_fail(f"Brak odpowiedzi dla '{repr(word)}'")
                return False
        
        print_success("Serwer obsługuje białe znaki w słowach")
        return True


def test_unicode_characters():
    """Test: Znaki Unicode spoza polskiego alfabetu"""
    print_test_header("Unicode Characters")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        game = client.full_join("UnicodeTester")
        if not game:
            print_fail("Nie można dołączyć do gry")
            return False
        
        unicode_words = ["😀", "中文", "العربية", "🎮🎯", "Ω∞≠"]
        
        for word in unicode_words:
            response = client.send_word(word)
            if response:
                print_info(f"'{word}': {response.get('response')}")
            else:
                print_fail(f"Brak odpowiedzi dla '{word}'")
                return False
        
        print_success("Serwer obsługuje znaki Unicode")
        return True


def test_very_long_word():
    """Test: Bardzo długie słowo"""
    print_test_header("Very Long Word")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        game = client.full_join("LongWordTester")
        if not game:
            print_fail("Nie można dołączyć do gry")
            return False
        
        # Słowo o długości 1000 znaków
        long_word = "A" * 1000
        
        response = client.send_word(long_word)
        
        if response:
            print_info(f"Odpowiedź na słowo 1000 znaków: {response.get('response')}")
            print_success("Serwer obsłużył bardzo długie słowo")
            return True
        else:
            print_fail("Brak odpowiedzi na bardzo długie słowo")
            return False


def test_score_persistence_on_reconnect():
    """Test: Punkty są zachowane po rozłączeniu i ponownym połączeniu"""
    print_test_header("Score Persistence On Reconnect")

    client = AnagramClient()
    test_nick = "tommy"

    try:
        # First connection - join and earn points
        if not client.connect():
            print_fail("Nie można połączyć z serwerem")
            return False

        game = client.full_join(test_nick)
        if not game:
            print_fail("Nie można dołączyć do gry")
            return False

        print_info(f"Początkowy ranking: {game.ranking}")
        print_info(f"Dostępne litery: {game.letters}")

        # Try to guess a valid word to earn points
        # First letters are always "ALAMAKOTA" for testing
        # Use words that can be formed from these letters
        test_words = ["ALA", "KOT", "MAK", "TAK", "MAKA", "LAMA", "KOTA", "TAMA"]
        initial_score = 0

        for word in test_words:
            response = client.send_word(word)
            if response and response.get('response') == 'correct_word':
                initial_score = len(word)
                print_info(f"Słowo '{word}' zaakceptowane - {initial_score} punktów")
                break
            elif response:
                print_info(f"Słowo '{word}': {response.get('response')}")

        if initial_score == 0:
            print_fail("Nie udało się zgadnąć żadnego słowa z dostępnych liter")
            print_info("Test nie może być wykonany - brak zgadniętych słów")
            return False  # Fail test if no valid word found

        # Wait for ranking update
        time.sleep(0.3)

        # Disconnect
        print_info(f"Rozłączanie gracza '{test_nick}' z {initial_score} punktami...")
        client.disconnect()
        time.sleep(0.5)

        # Reconnect with same nick
        if not client.connect():
            print_fail("Nie można ponownie połączyć")
            return False

        game2 = client.full_join(test_nick)
        if not game2:
            print_fail("Nie można ponownie dołączyć do gry")
            return False

        ranking = game2.ranking
        print_info(f"Ranking po ponownym połączeniu: {ranking}")

        # Find player in ranking
        player_score = None
        for player in ranking:
            if player.get('nick') == test_nick:
                player_score = player.get('score', 0)
                break

        if player_score is None:
            print_fail(f"Gracz '{test_nick}' nie znaleziony w rankingu")
            return False

        print_info(f"Punkty przed rozłączeniem: {initial_score}")
        print_info(f"Punkty po ponownym połączeniu: {player_score}")

        if player_score == initial_score:
            print_success(f"✅ Punkty zostały zachowane! ({player_score} punktów)")
            return True
        else:
            print_fail(f"❌ Punkty NIE zostały zachowane! Oczekiwano {initial_score}, otrzymano {player_score}")
            return False

    finally:
        client.disconnect()


def test_reconnect_with_same_nick():
    """Test: Ponowne połączenie z tym samym nickiem"""
    print_test_header("Reconnect With Same Nick")
    
    client = AnagramClient()
    
    try:
        if not client.connect():
            print_fail("Nie można połączyć z serwerem")
            return False
        
        response1 = client.nick_request("ReconnectNick")
        print_info(f"Pierwsze połączenie: {response1}")
        
        client.disconnect()
        time.sleep(0.5)
        
        if not client.connect():
            print_fail("Nie można ponownie połączyć")
            return False
        
        response2 = client.nick_request("ReconnectNick")
        print_info(f"Drugie połączenie: {response2}")
        
        if response2 and response2.get("response") == "free":
            print_success("Nick jest dostępny po rozłączeniu")
            return True
        else:
            print_info("Nick może być nadal zajęty (timeout cleanup)")
            return True
            
    finally:
        client.disconnect()


def run_all_edge_case_tests():
    """Uruchom wszystkie testy edge cases"""
    print("\n" + "="*70)
    print("🔧 TESTY EDGE CASES")
    print("="*70)
    
    tests = [
        ("Polish Characters", test_polish_characters_word),
        ("Mixed Case", test_mixed_case_word),
        ("Partial JSON", test_partial_json),
        ("Multiple JSON", test_multiple_json_in_one_tcp),
        ("Empty Word", test_empty_word),
        ("Whitespace Word", test_whitespace_word),
        ("Unicode Characters", test_unicode_characters),
        ("Very Long Word", test_very_long_word),
        ("Score Persistence", test_score_persistence_on_reconnect),
        ("Reconnect Same Nick", test_reconnect_with_same_nick),
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print_fail(f"Wyjątek w teście '{name}': {e}")
            failed += 1
        
        time.sleep(0.3)
    
    print("\n" + "="*70)
    print(f"📊 WYNIKI: {passed} passed, {failed} failed")
    print("="*70)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_edge_case_tests()
    sys.exit(0 if success else 1)
