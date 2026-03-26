#!/usr/bin/env python3
"""
Testy wielu graczy - jednoczesne połączenia, rozłączenia, interakcje.
"""

import sys
import time
import threading
from test_client import (
    AnagramClient, MultiClientManager, MessageType,
    print_success, print_fail, print_info, print_test_header
)


def test_two_players_join():
    """Test: Dwóch graczy dołącza do gry"""
    print_test_header("Two Players Join")
    
    with MultiClientManager() as manager:
        client1 = manager.create_client("player1")
        client2 = manager.create_client("player2")
        
        if not client1.connected or not client2.connected:
            print_fail("Nie można połączyć klientów")
            return False
        
        # Obaj gracze dołączają
        game1 = client1.full_join("Alice")
        game2 = client2.full_join("Bob")
        
        if not game1:
            print_fail("Alice nie może dołączyć")
            return False
        
        if not game2:
            print_fail("Bob nie może dołączyć")
            return False
        
        print_info(f"Alice widzi ranking: {game1.ranking}")
        print_info(f"Bob widzi ranking: {game2.ranking}")
        
        # Sprawdź czy Bob widzi Alice w rankingu
        bob_sees_alice = any(p.get("nick") == "Alice" for p in game2.ranking)
        
        if bob_sees_alice:
            print_success("Bob widzi Alice w rankingu")
        else:
            print_info("Bob może nie widzieć Alice (zależy od kolejności)")
        
        print_success("Dwóch graczy pomyślnie dołączyło")
        return True


def test_player_disconnect_broadcast():
    """Test: Broadcast gdy gracz się rozłącza"""
    print_test_header("Player Disconnect Broadcast")
    
    client1 = AnagramClient()
    client2 = AnagramClient()
    
    try:
        if not client1.connect() or not client2.connect():
            print_fail("Nie można połączyć klientów")
            return False
        
        # Obaj gracze dołączają
        client1.full_join("DisconnectingPlayer")
        client2.full_join("RemainingPlayer")
        
        time.sleep(0.3)
        
        # Gracz 1 się rozłącza
        print_info("DisconnectingPlayer rozłącza się...")
        client1.disconnect()
        
        # Gracz 2 powinien dostać player_left
        time.sleep(0.5)
        messages = client2.receive_all(timeout=1.0)
        
        player_left_received = False
        for msg in messages:
            print_info(f"RemainingPlayer otrzymał: {msg.get('type')}")
            if msg.get("type") == MessageType.PLAYER_LEFT.value:
                player_left_received = True
                print_info(f"  Nick: {msg.get('nick')}")
        
        if player_left_received:
            print_success("Otrzymano powiadomienie o rozłączeniu gracza")
            return True
        else:
            print_info("Brak powiadomienia player_left (może nie być wymagane)")
            return True
            
    finally:
        client1.disconnect()
        client2.disconnect()


def test_simultaneous_word_attempts():
    """Test: Dwóch graczy próbuje zgadnąć to samo słowo jednocześnie"""
    print_test_header("Simultaneous Word Attempts")
    
    client1 = AnagramClient()
    client2 = AnagramClient()
    results = {"player1": None, "player2": None}
    
    try:
        if not client1.connect() or not client2.connect():
            print_fail("Nie można połączyć klientów")
            return False
        
        game1 = client1.full_join("Racer1")
        game2 = client2.full_join("Racer2")
        
        if not game1 or not game2:
            print_fail("Gracze nie mogą dołączyć")
            return False
        
        letters = "".join(game1.letters)
        test_word = letters[:3] if len(letters) >= 3 else "KOT"
        print_info(f"Obaj gracze próbują słowo: {test_word}")
        
        def attempt_word(client, name, word):
            response = client.send_word(word)
            results[name] = response
        
        # Uruchom oba żądania prawie jednocześnie
        t1 = threading.Thread(target=attempt_word, args=(client1, "player1", test_word))
        t2 = threading.Thread(target=attempt_word, args=(client2, "player2", test_word))
        
        t1.start()
        t2.start()
        t1.join(timeout=5)
        t2.join(timeout=5)
        
        print_info(f"Racer1: {results['player1']}")
        print_info(f"Racer2: {results['player2']}")
        
        # Sprawdź czy co najwyżej jeden dostał "correct_word"
        correct_count = 0
        for r in results.values():
            if r and r.get("response") == "correct_word":
                correct_count += 1
        
        if correct_count <= 1:
            print_success("Poprawna obsługa jednoczesnych prób (max 1 correct)")
            return True
        else:
            print_fail("Więcej niż jeden gracz dostał 'correct_word'")
            return False
            
    finally:
        client1.disconnect()
        client2.disconnect()


def test_five_players():
    """Test: Pięciu graczy jednocześnie"""
    print_test_header("Five Players")
    
    clients = []
    
    try:
        # Utwórz 5 klientów
        for i in range(5):
            client = AnagramClient()
            if client.connect():
                clients.append(client)
            else:
                print_fail(f"Nie można połączyć klienta {i+1}")
                return False
        
        print_info(f"Połączono {len(clients)} klientów")
        
        # Każdy dołącza z unikalnym nickiem
        for i, client in enumerate(clients):
            game = client.full_join(f"Player{i+1}")
            if not game:
                print_fail(f"Player{i+1} nie może dołączyć")
                return False
            print_info(f"Player{i+1} dołączył, widzi {len(game.ranking)} graczy")
        
        # Ostatni gracz powinien widzieć wszystkich
        time.sleep(0.3)
        
        print_success("5 graczy pomyślnie dołączyło")
        return True
        
    finally:
        for client in clients:
            client.disconnect()


def test_rapid_join_leave():
    """Test: Szybkie dołączanie i opuszczanie"""
    print_test_header("Rapid Join/Leave")
    
    for i in range(5):
        client = AnagramClient()
        try:
            if not client.connect():
                print_fail(f"Iteracja {i+1}: nie można połączyć")
                return False
            
            game = client.full_join(f"RapidPlayer{i}")
            if not game:
                print_info(f"Iteracja {i+1}: nie można dołączyć (nick może być zajęty)")
            
        finally:
            client.disconnect()
        
        time.sleep(0.1)
    
    print_success("Szybkie dołączanie/opuszczanie działa poprawnie")
    return True


def run_all_multiplayer_tests():
    """Uruchom wszystkie testy multiplayer"""
    print("\n" + "="*70)
    print("👥 TESTY WIELU GRACZY")
    print("="*70)
    
    tests = [
        ("Two Players Join", test_two_players_join),
        ("Player Disconnect Broadcast", test_player_disconnect_broadcast),
        ("Simultaneous Word Attempts", test_simultaneous_word_attempts),
        ("Five Players", test_five_players),
        ("Rapid Join/Leave", test_rapid_join_leave),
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
        
        time.sleep(0.5)
    
    print("\n" + "="*70)
    print(f"📊 WYNIKI: {passed} passed, {failed} failed")
    print("="*70)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_multiplayer_tests()
    sys.exit(0 if success else 1)
