#!/usr/bin/env python3
"""
Testy protokołu komunikacji z serwerem.
Testuje poprawność komunikatów nick_request, game_request, obsługę błędów.
"""

import sys
import time
from test_client import (
    AnagramClient, MessageType,
    print_success, print_fail, print_info, print_test_header
)


def test_nick_request_free():
    """Test: Rejestracja z wolnym nickiem"""
    print_test_header("Nick Request - Free")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        response = client.nick_request("TestPlayer1")
        
        if response is None:
            print_fail("Brak odpowiedzi od serwera")
            return False
        
        if response.get("type") != MessageType.NICK_RESPONSE.value:
            print_fail(f"Zły typ odpowiedzi: {response.get('type')}")
            return False
        
        if response.get("response") == "free":
            print_success("Nick wolny - poprawna odpowiedź")
            return True
        else:
            print_fail(f"Oczekiwano 'free', otrzymano: {response.get('response')}")
            return False


def test_nick_request_taken():
    """Test: Rejestracja z zajętym nickiem"""
    print_test_header("Nick Request - Taken")
    
    client1 = AnagramClient()
    client2 = AnagramClient()
    
    try:
        if not client1.connect() or not client2.connect():
            print_fail("Nie można połączyć klientów")
            return False
        
        # Pierwszy klient rejestruje nick
        response1 = client1.nick_request("SharedNick")
        if not response1 or response1.get("response") != "free":
            print_fail("Pierwszy klient nie mógł zarejestrować nicku")
            return False
        
        print_info("Pierwszy klient zarejestrował nick 'SharedNick'")
        
        # Drugi klient próbuje ten sam nick
        response2 = client2.nick_request("SharedNick")
        
        if response2 is None:
            print_fail("Brak odpowiedzi od serwera dla drugiego klienta")
            return False
        
        if response2.get("response") == "taken":
            print_success("Nick zajęty - poprawna odpowiedź")
            return True
        else:
            print_fail(f"Oczekiwano 'taken', otrzymano: {response2.get('response')}")
            return False
            
    finally:
        client1.disconnect()
        client2.disconnect()


def test_game_request():
    """Test: Żądanie stanu gry"""
    print_test_header("Game Request")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        # Najpierw rejestracja
        nick_response = client.nick_request("GameTester")
        if not nick_response or nick_response.get("response") != "free":
            print_fail("Nie można zarejestrować nicku")
            return False
        
        # Żądanie gry
        game_state = client.game_request()
        
        if game_state is None:
            print_fail("Nie otrzymano stanu gry")
            return False
        
        print_info(f"Litery: {game_state.letters}")
        print_info(f"Czas: {game_state.time_left}s")
        print_info(f"Zgadnięte: {game_state.guessed_words}")
        print_info(f"Ranking: {game_state.ranking}")
        
        # Sprawdź czy mamy litery
        if len(game_state.letters) > 0:
            print_success("Otrzymano stan gry z literami")
            return True
        else:
            print_fail("Brak liter w stanie gry")
            return False


def test_invalid_json():
    """Test: Wysłanie niepoprawnego JSON"""
    print_test_header("Invalid JSON")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        # Wyślij niepoprawny JSON
        client.send_raw("{not valid json")
        
        time.sleep(0.5)
        
        # Sprawdź czy serwer nadal odpowiada
        response = client.nick_request("AfterInvalidJSON")
        
        if response and response.get("response") in ["free", "taken"]:
            print_success("Serwer nadal działa po niepoprawnym JSON")
            return True
        else:
            print_fail("Serwer nie odpowiada po niepoprawnym JSON")
            return False


def test_unknown_message_type():
    """Test: Nieznany typ wiadomości"""
    print_test_header("Unknown Message Type")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        # Wyślij nieznany typ
        client.send_json({"type": "unknown_type_xyz", "data": "test"})
        
        time.sleep(0.5)
        
        # Sprawdź czy serwer nadal odpowiada
        response = client.nick_request("AfterUnknownType")
        
        if response and response.get("response") in ["free", "taken"]:
            print_success("Serwer nadal działa po nieznanym typie wiadomości")
            return True
        else:
            print_fail("Serwer nie odpowiada po nieznanym typie")
            return False


def test_empty_nick():
    """Test: Pusty nick"""
    print_test_header("Empty Nick")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        response = client.nick_request("")
        
        if response is None:
            print_fail("Brak odpowiedzi od serwera")
            return False
        
        # Serwer powinien jakoś obsłużyć pusty nick
        print_info(f"Odpowiedź na pusty nick: {response}")
        print_success("Serwer obsłużył pusty nick bez crashu")
        return True


def test_special_characters_nick():
    """Test: Nick ze znakami specjalnymi"""
    print_test_header("Special Characters Nick")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        special_nicks = [
            "Gracz_123",
            "Użytkownik",  # Polish chars
            "Player<>\"",  # Special chars
            "A" * 100,     # Long nick
        ]
        
        for nick in special_nicks:
            response = client.nick_request(nick)
            if response:
                print_info(f"Nick '{nick[:20]}...': {response.get('response')}")
            else:
                print_fail(f"Brak odpowiedzi dla nicku: {nick[:20]}...")
                return False
        
        print_success("Serwer obsłużył wszystkie specjalne nicki")
        return True


def run_all_protocol_tests():
    """Uruchom wszystkie testy protokołu"""
    print("\n" + "="*70)
    print("📋 TESTY PROTOKOŁU")
    print("="*70)
    
    tests = [
        ("Nick Request Free", test_nick_request_free),
        ("Nick Request Taken", test_nick_request_taken),
        ("Game Request", test_game_request),
        ("Invalid JSON", test_invalid_json),
        ("Unknown Message Type", test_unknown_message_type),
        ("Empty Nick", test_empty_nick),
        ("Special Characters Nick", test_special_characters_nick),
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
        
        time.sleep(0.3)  # Krótka przerwa między testami
    
    print("\n" + "="*70)
    print(f"📊 WYNIKI: {passed} passed, {failed} failed")
    print("="*70)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_protocol_tests()
    sys.exit(0 if success else 1)
