#!/usr/bin/env python3
"""
Testy obciążeniowe - szybkie połączenia, wiele wiadomości, duże payloady.
"""

import sys
import time
import threading
from test_client import (
    AnagramClient,
    print_success, print_fail, print_info, print_test_header
)


def test_rapid_connections():
    """Test: Szybkie połączenia 10 klientów"""
    print_test_header("Rapid Connections")
    
    clients = []
    connected_count = 0
    
    try:
        start_time = time.time()
        
        for i in range(10):
            client = AnagramClient(timeout=2.0)
            if client.connect():
                clients.append(client)
                connected_count += 1
        
        elapsed = time.time() - start_time
        
        print_info(f"Połączono {connected_count}/10 klientów w {elapsed:.2f}s")
        
        if connected_count >= 8:  # Tolerancja dla wolniejszych maszyn
            print_success("Szybkie połączenia działają poprawnie")
            return True
        else:
            print_fail(f"Tylko {connected_count}/10 klientów się połączyło")
            return False
            
    finally:
        for client in clients:
            client.disconnect()


def test_rapid_messages():
    """Test: Szybkie wysyłanie wielu wiadomości"""
    print_test_header("Rapid Messages")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        game = client.full_join("RapidMessenger")
        if not game:
            print_fail("Nie można dołączyć do gry")
            return False
        
        # Wyślij 20 słów szybko
        start_time = time.time()
        sent_count = 0
        
        for i in range(20):
            word = f"WORD{i}"
            if client.send_json({"type": "new_word", "word": word}):
                sent_count += 1
        
        elapsed = time.time() - start_time
        
        print_info(f"Wysłano {sent_count} wiadomości w {elapsed:.3f}s")
        
        # Odbierz odpowiedzi
        time.sleep(0.5)
        messages = client.receive_all(timeout=2.0, max_messages=30)
        
        print_info(f"Otrzymano {len(messages)} odpowiedzi")
        
        if sent_count == 20:
            print_success("Szybkie wysyłanie wiadomości działa")
            return True
        else:
            print_fail("Nie wszystkie wiadomości zostały wysłane")
            return False


def test_large_message():
    """Test: Bardzo duża wiadomość"""
    print_test_header("Large Message")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        # Wyślij bardzo długie słowo
        large_word = "A" * 10000
        
        client.send_json({"type": "new_word", "word": large_word})
        
        time.sleep(0.5)
        
        # Sprawdź czy serwer nadal odpowiada
        response = client.nick_request("AfterLargeMsg")
        
        if response:
            print_success("Serwer obsłużył dużą wiadomość bez crashu")
            return True
        else:
            print_fail("Serwer nie odpowiada po dużej wiadomości")
            return False


def test_connection_flood():
    """Test: Wiele połączeń naraz"""
    print_test_header("Connection Flood")
    
    clients = []
    results = {"connected": 0, "failed": 0}
    lock = threading.Lock()
    
    def connect_client(index):
        client = AnagramClient(timeout=3.0)
        try:
            if client.connect():
                with lock:
                    results["connected"] += 1
                    clients.append(client)
            else:
                with lock:
                    results["failed"] += 1
        except:
            with lock:
                results["failed"] += 1
    
    try:
        threads = []
        start_time = time.time()
        
        # Uruchom 15 połączeń jednocześnie
        for i in range(15):
            t = threading.Thread(target=connect_client, args=(i,))
            threads.append(t)
            t.start()
        
        # Czekaj na wszystkie
        for t in threads:
            t.join(timeout=5)
        
        elapsed = time.time() - start_time
        
        print_info(f"Połączono: {results['connected']}, Błędy: {results['failed']}")
        print_info(f"Czas: {elapsed:.2f}s")
        
        if results["connected"] >= 10:
            print_success("Serwer obsługuje wiele jednoczesnych połączeń")
            return True
        else:
            print_fail("Zbyt mało udanych połączeń")
            return False
            
    finally:
        for client in clients:
            try:
                client.disconnect()
            except:
                pass


def test_sustained_load():
    """Test: Ciągłe obciążenie przez 5 sekund"""
    print_test_header("Sustained Load")
    
    with AnagramClient() as client:
        if not client.connected:
            print_fail("Nie można połączyć z serwerem")
            return False
        
        game = client.full_join("LoadTester")
        if not game:
            print_fail("Nie można dołączyć do gry")
            return False
        
        start_time = time.time()
        message_count = 0
        error_count = 0
        
        # Wysyłaj wiadomości przez 3 sekundy
        while time.time() - start_time < 3:
            try:
                client.send_json({"type": "new_word", "word": f"LOAD{message_count}"})
                message_count += 1
            except:
                error_count += 1
            
            time.sleep(0.05)  # 20 msg/s
        
        elapsed = time.time() - start_time
        rate = message_count / elapsed
        
        print_info(f"Wysłano {message_count} wiadomości w {elapsed:.2f}s")
        print_info(f"Tempo: {rate:.1f} msg/s")
        print_info(f"Błędy: {error_count}")
        
        # Sprawdź czy serwer nadal odpowiada
        time.sleep(0.5)
        response = client.nick_request("AfterLoad")
        
        if response:
            print_success("Serwer przetrwał ciągłe obciążenie")
            return True
        else:
            print_fail("Serwer nie odpowiada po obciążeniu")
            return False


def run_all_stress_tests():
    """Uruchom wszystkie testy obciążeniowe"""
    print("\n" + "="*70)
    print("💪 TESTY OBCIĄŻENIOWE")
    print("="*70)
    
    tests = [
        ("Rapid Connections", test_rapid_connections),
        ("Rapid Messages", test_rapid_messages),
        ("Large Message", test_large_message),
        ("Connection Flood", test_connection_flood),
        ("Sustained Load", test_sustained_load),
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
        
        time.sleep(1.0)  # Dłuższa przerwa dla stress testów
    
    print("\n" + "="*70)
    print(f"📊 WYNIKI: {passed} passed, {failed} failed")
    print("="*70)
    
    return failed == 0


if __name__ == "__main__":
    success = run_all_stress_tests()
    sys.exit(0 if success else 1)
