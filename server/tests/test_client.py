"""
Anagram Game Test Client Library
Biblioteka do testowania serwera gry w anagramy
"""

import socket
import json
import time
from typing import Optional, List, Dict, Any
from dataclasses import dataclass
from enum import Enum


class MessageType(Enum):
    """Typy wiadomości protokołu"""
    # Client -> Server
    NICK_REQUEST = "nick_request"
    GAME_REQUEST = "game_request"
    NEW_WORD = "new_word"
    PING = "ping"
    
    # Server -> Client
    NICK_RESPONSE = "nick_response"
    REJECT_JOIN = "reject_join"
    ALLOW_JOIN = "allow_join"
    GAME_STATE = "game_state"
    NEW_WORD_RESPONSE = "new_word_response"
    RANKING_UPDATE = "ranking_update"
    GUESSED_WORDS = "guessed_words"
    PLAYER_LEFT = "player_left"
    NEW_ROUND = "new_round"
    ROUND_OVER = "round_over"


@dataclass
class GameState:
    """Stan gry otrzymany z serwera"""
    letters: List[str]
    time_left: int
    guessed_words: List[str]
    ranking: List[Dict[str, Any]]


class AnagramClient:
    """
    Klient do testowania serwera gry w anagramy.
    
    Przykład użycia:
        client = AnagramClient()
        client.connect()
        response = client.nick_request("Gracz1")
        if response.get("response") == "free":
            client.game_request()
            client.send_word("KOT")
        client.disconnect()
    """
    
    def __init__(self, host: str = "localhost", port: int = 12345, timeout: float = 5.0):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.socket: Optional[socket.socket] = None
        self.buffer = ""
        self.nick: Optional[str] = None
        self.connected = False
        
    def connect(self) -> bool:
        """Połącz z serwerem"""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(self.timeout)
            self.socket.connect((self.host, self.port))
            self.connected = True
            return True
        except (socket.error, socket.timeout) as e:
            print(f"❌ Błąd połączenia: {e}")
            return False
    
    def disconnect(self):
        """Rozłącz z serwerem"""
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        self.socket = None
        self.connected = False
        self.nick = None
    
    def send_raw(self, data: str) -> bool:
        """Wyślij surowe dane (do testowania błędnych wiadomości)"""
        if not self.socket:
            return False
        try:
            self.socket.sendall(data.encode('utf-8'))
            return True
        except socket.error as e:
            print(f"❌ Błąd wysyłania: {e}")
            return False
    
    def send_json(self, message: Dict[str, Any]) -> bool:
        """Wyślij wiadomość JSON"""
        return self.send_raw(json.dumps(message))
    
    def receive(self, timeout: Optional[float] = None) -> Optional[Dict[str, Any]]:
        """Odbierz jedną wiadomość JSON z serwera"""
        if not self.socket:
            return None
            
        old_timeout = self.socket.gettimeout()
        if timeout is not None:
            self.socket.settimeout(timeout)
            
        try:
            data = self.socket.recv(4096)
            if not data:
                return None
            
            # Może być wiele JSON-ów w jednej wiadomości
            self.buffer += data.decode('utf-8')
            
            # Spróbuj sparsować pierwszy JSON
            try:
                result = json.loads(self.buffer)
                self.buffer = ""
                return result
            except json.JSONDecodeError:
                # Może być niekompletny, zwróć None
                return None
                
        except socket.timeout:
            return None
        except socket.error as e:
            print(f"❌ Błąd odbioru: {e}")
            return None
        finally:
            self.socket.settimeout(old_timeout)
    
    def receive_all(self, timeout: float = 0.5, max_messages: int = 10) -> List[Dict[str, Any]]:
        """Odbierz wszystkie dostępne wiadomości"""
        messages = []
        start = time.time()
        
        while len(messages) < max_messages and (time.time() - start) < timeout:
            msg = self.receive(timeout=0.1)
            if msg:
                messages.append(msg)
            else:
                time.sleep(0.05)
        
        return messages
    
    # ============ Wysokopoziomowe API ============
    
    def nick_request(self, nick: str) -> Optional[Dict[str, Any]]:
        """
        Wyślij żądanie nicku i odbierz odpowiedź.
        
        Returns:
            {"type": "nick_response", "response": "free"|"taken"}
        """
        message = {
            "type": MessageType.NICK_REQUEST.value,
            "nick": nick
        }
        if self.send_json(message):
            response = self.receive()
            if response and response.get("response") == "free":
                self.nick = nick
            return response
        return None
    
    def game_request(self) -> Optional[GameState]:
        """
        Wyślij żądanie dołączenia do gry.
        
        Returns:
            GameState z literami, czasem, zgadniętymi słowami i rankingiem
        """
        message = {"type": MessageType.GAME_REQUEST.value}
        if self.send_json(message):
            # Oczekujemy allow_join i game_state
            messages = self.receive_all(timeout=1.0, max_messages=2)
            
            for msg in messages:
                if msg.get("type") == MessageType.GAME_STATE.value:
                    return GameState(
                        letters=msg.get("letters", []),
                        time_left=msg.get("time_left", 0),
                        guessed_words=msg.get("guessed_words", []),
                        ranking=msg.get("ranking", [])
                    )
        return None
    
    def send_word(self, word: str) -> Optional[Dict[str, Any]]:
        """
        Wyślij próbę zgadnięcia słowa.
        
        Returns:
            {"type": "new_word_response", "response": "correct_word"|"wrong_word"|"word_taken"}
        """
        message = {
            "type": MessageType.NEW_WORD.value,
            "word": word
        }
        if self.send_json(message):
            return self.receive()
        return None
    
    def ping(self) -> bool:
        """Wyślij ping do serwera"""
        message = {"type": MessageType.PING.value}
        return self.send_json(message)
    
    # ============ Pomocnicze ============
    
    def full_join(self, nick: str) -> Optional[GameState]:
        """
        Kompletne dołączenie: nick_request + game_request
        
        Returns:
            GameState jeśli sukces, None jeśli błąd
        """
        nick_response = self.nick_request(nick)
        if not nick_response or nick_response.get("response") != "free":
            return None
        
        return self.game_request()
    
    def __enter__(self):
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
        return False


class MultiClientManager:
    """
    Menedżer do zarządzania wieloma klientami jednocześnie.
    Przydatny do testów multiplayer.
    """
    
    def __init__(self, host: str = "localhost", port: int = 12345):
        self.host = host
        self.port = port
        self.clients: Dict[str, AnagramClient] = {}
    
    def create_client(self, name: str) -> AnagramClient:
        """Utwórz i połącz nowego klienta"""
        client = AnagramClient(self.host, self.port)
        client.connect()
        self.clients[name] = client
        return client
    
    def get_client(self, name: str) -> Optional[AnagramClient]:
        """Pobierz klienta po nazwie"""
        return self.clients.get(name)
    
    def disconnect_all(self):
        """Rozłącz wszystkich klientów"""
        for client in self.clients.values():
            client.disconnect()
        self.clients.clear()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect_all()
        return False


# ============ Utility functions ============

def print_success(msg: str):
    print(f"✅ {msg}")

def print_fail(msg: str):
    print(f"❌ {msg}")

def print_info(msg: str):
    print(f"ℹ️  {msg}")

def print_test_header(test_name: str):
    print(f"\n{'='*60}")
    print(f"🧪 TEST: {test_name}")
    print(f"{'='*60}")
