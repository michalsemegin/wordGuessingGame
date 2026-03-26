#!/usr/bin/env python3
"""
Runner wszystkich testów - uruchamia wszystkie kategorie testów po kolei.
"""

import sys
import time

# Import wszystkich testów
from test_protocol import run_all_protocol_tests
from test_game_logic import run_all_game_logic_tests
from test_multiplayer import run_all_multiplayer_tests
from test_stress import run_all_stress_tests
from test_edge_cases import run_all_edge_case_tests


def print_banner():
    print("""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║   🎮  MISTRZ ANAGRAMÓW - TESTY SERWERA  🎮                       ║
║                                                                  ║
║   Upewnij się, że serwer działa na porcie 12345                  ║
║   Uruchom: ./anagram_server                                      ║
║                                                                  ║
╚══════════════════════════════════════════════════════════════════╝
""")


def run_all_tests(skip_stress=False):
    """Uruchom wszystkie testy i zwróć podsumowanie"""
    
    print_banner()
    
    results = {}
    
    # Protokół
    print("\n" + "🔄 Uruchamiam testy protokołu...")
    time.sleep(0.5)
    results["Protokół"] = run_all_protocol_tests()
    
    # Logika gry
    print("\n" + "🔄 Uruchamiam testy logiki gry...")
    time.sleep(0.5)
    results["Logika gry"] = run_all_game_logic_tests()
    
    # Multiplayer
    print("\n" + "🔄 Uruchamiam testy multiplayer...")
    time.sleep(0.5)
    results["Multiplayer"] = run_all_multiplayer_tests()
    
    # Stress (opcjonalne)
    if not skip_stress:
        print("\n" + "🔄 Uruchamiam testy obciążeniowe...")
        time.sleep(0.5)
        results["Obciążenie"] = run_all_stress_tests()
    else:
        print("\n⏭️  Pomijam testy obciążeniowe (--skip-stress)")
        results["Obciążenie"] = None
    
    # Edge cases
    print("\n" + "🔄 Uruchamiam testy edge cases...")
    time.sleep(0.5)
    results["Edge cases"] = run_all_edge_case_tests()
    
    # Podsumowanie
    print("\n")
    print("╔══════════════════════════════════════════════════════════════════╗")
    print("║                    📊 PODSUMOWANIE TESTÓW                        ║")
    print("╠══════════════════════════════════════════════════════════════════╣")
    
    all_passed = True
    for category, passed in results.items():
        if passed is None:
            status = "⏭️  POMINIĘTO"
        elif passed:
            status = "✅ PASSED"
        else:
            status = "❌ FAILED"
            all_passed = False
        
        print(f"║  {category:20} {status:>40} ║")
    
    print("╠══════════════════════════════════════════════════════════════════╣")
    
    if all_passed:
        print("║                  🎉 WSZYSTKIE TESTY PRZESZŁY! 🎉                ║")
    else:
        print("║                  ⚠️  NIEKTÓRE TESTY NIE PRZESZŁY                ║")
    
    print("╚══════════════════════════════════════════════════════════════════╝")
    
    return all_passed


if __name__ == "__main__":
    skip_stress = "--skip-stress" in sys.argv or "-s" in sys.argv
    
    if "--help" in sys.argv or "-h" in sys.argv:
        print("""
Użycie: python run_all_tests.py [opcje]

Opcje:
  --skip-stress, -s    Pomiń testy obciążeniowe
  --help, -h           Wyświetl tę pomoc

Przykłady:
  python run_all_tests.py              # Wszystkie testy
  python run_all_tests.py --skip-stress  # Bez testów obciążeniowych
""")
        sys.exit(0)
    
    success = run_all_tests(skip_stress=skip_stress)
    sys.exit(0 if success else 1)
