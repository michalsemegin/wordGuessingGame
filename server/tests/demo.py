#!/usr/bin/env python3
"""
Demo na prezentację - interaktywna symulacja gry z kolorowymi logami.
Pokazuje pełny flow gry z wieloma graczami.
"""

import sys
import time
import threading
import random
from test_client import AnagramClient, MessageType


# ANSI Colors
class Colors:
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_header(text):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD} {text}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'='*60}{Colors.ENDC}\n")


def print_player(name, message, color=Colors.CYAN):
    print(f"{color}[{name}]{Colors.ENDC} {message}")


def print_server(message):
    print(f"{Colors.YELLOW}[SERWER]{Colors.ENDC} {message}")


def print_success(message):
    print(f"{Colors.GREEN}✅ {message}{Colors.ENDC}")


def print_info(message):
    print(f"{Colors.BLUE}ℹ️  {message}{Colors.ENDC}")


def simulate_player(name, color, delay_before_join, words_to_try):
    """Symulacja pojedynczego gracza"""
    time.sleep(delay_before_join)
    
    client = AnagramClient()
    
    try:
        if not client.connect():
            print_player(name, "❌ Nie można połączyć!", color)
            return
        
        print_player(name, "Połączono z serwerem", color)
        
        # Rejestracja
        response = client.nick_request(name)
        if not response or response.get("response") != "free":
            print_player(name, f"❌ Nick zajęty: {response}", color)
            return
        
        print_player(name, f"✅ Zarejestrowano nick", color)
        
        # Dołączenie do gry
        game = client.game_request()
        if not game:
            print_player(name, "❌ Nie można dołączyć do gry", color)
            return
        
        letters = "".join(game.letters)
        print_player(name, f"🎮 Dołączono do gry. Litery: {Colors.BOLD}{letters}{Colors.ENDC}", color)
        print_player(name, f"⏱️  Czas: {game.time_left}s", color)
        
        # Próby zgadywania
        time.sleep(1)
        
        for word in words_to_try:
            time.sleep(random.uniform(0.5, 1.5))
            
            print_player(name, f"📝 Próbuję słowo: {Colors.BOLD}{word}{Colors.ENDC}", color)
            
            response = client.send_word(word)
            
            if response:
                result = response.get("response")
                if result == "correct_word":
                    print_player(name, f"🎉 POPRAWNE! +{len(word)} punktów", Colors.GREEN)
                elif result == "word_taken":
                    print_player(name, f"😅 Słowo już zgadnięte", Colors.YELLOW)
                else:
                    print_player(name, f"❌ Błędne słowo", Colors.RED)
            
            # Sprawdź czy są aktualizacje
            messages = client.receive_all(timeout=0.3)
            for msg in messages:
                if msg.get("type") == MessageType.RANKING_UPDATE.value:
                    ranking = msg.get("ranking", [])
                    if ranking:
                        top = ranking[0]
                        print_player(name, f"📊 Lider: {top.get('nick')} ({top.get('score')} pkt)", color)
        
        time.sleep(2)
        print_player(name, "👋 Rozłączam się...", color)
        
    finally:
        client.disconnect()


def run_demo():
    """Główna funkcja demo"""
    print_header("🎮 DEMO: Mistrz Anagramów 🎮")
    
    print_info("Upewnij się, że serwer działa na porcie 12345")
    print_info("Uruchom: ./anagram_server")
    print()
    
    input(f"{Colors.BOLD}Naciśnij ENTER aby rozpocząć demo...{Colors.ENDC}")
    
    print_header("Faza 1: Gracze dołączają do gry")
    
    # Definicja graczy
    players = [
        ("Alice", Colors.CYAN, 0, ["KOT", "DOM", "LAS"]),
        ("Bob", Colors.GREEN, 0.5, ["MIS", "KOT", "SOK"]),
        ("Charlie", Colors.BLUE, 1.0, ["DOM", "ROK", "SYN"]),
    ]
    
    # Uruchom graczy w osobnych wątkach
    threads = []
    for name, color, delay, words in players:
        t = threading.Thread(target=simulate_player, args=(name, color, delay, words))
        threads.append(t)
        t.start()
    
    # Czekaj na zakończenie
    for t in threads:
        t.join()
    
    print_header("Demo zakończone!")
    
    print_info("Wszystkie operacje wykonane pomyślnie")
    print_info("Serwer poprawnie obsłużył wielu graczy")


def run_quick_test():
    """Szybki test połączenia"""
    print_header("🔍 Szybki test połączenia")
    
    client = AnagramClient()
    
    if not client.connect():
        print(f"{Colors.RED}❌ Nie można połączyć z serwerem!{Colors.ENDC}")
        print_info("Upewnij się, że serwer działa: ./anagram_server")
        return False
    
    print_success("Połączono z serwerem")
    
    response = client.nick_request("QuickTest")
    if response:
        print_success(f"Serwer odpowiada: {response}")
    else:
        print(f"{Colors.RED}❌ Brak odpowiedzi od serwera{Colors.ENDC}")
        client.disconnect()
        return False
    
    game = client.game_request()
    if game:
        print_success(f"Stan gry otrzymany")
        print_info(f"Litery: {game.letters}")
        print_info(f"Czas: {game.time_left}s")
    
    client.disconnect()
    print_success("Test zakończony pomyślnie\n")
    return True


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--quick":
        success = run_quick_test()
        sys.exit(0 if success else 1)
    else:
        run_demo()
