import socket
import json
import select

class NetworkClient:

    def __init__(self):
        self.socket = None
        self.connected = False
        self._buffer = ""

    def connect (self, host: str, port: int) -> tuple:
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

            self.socket.settimeout(5.0)

            self.socket.connect((host, port))

            self.socket.setblocking(False)

            self.connected = True
            return (True, "Connected to server")

        except socket.timeout:
            return (False, "Connection timeout")
        except ConnectionRefusedError:
            return (False, "Connection refused")
        except socket.error as e:
            return (False, f"Socket error: {e}")

    def disconnect(self):
        if self.socket:
            try:
                self.socket.close()
            except:
                pass
        self.socket = None
        self.connected = False
        self._buffer = ""

    def _send_json(self, data: dict) -> bool:
        if not self.socket or not self.connected:
            return False

        try:
            json_string = json.dumps(data, ensure_ascii=False)
            json_bytes = json_string.encode('utf-8')
            self.socket.sendall(json_bytes)
            return True

        except socket.error:
            self.connected = False
            return False

    def nick_request(self, nick: str) -> bool:
        return self._send_json({
            "type": "nick_request",
            "nick": nick
        })
    
    def game_request(self) -> bool:
        return self._send_json({
            "type": "game_request"
        })
    
    def send_word(self, word: str) -> bool:
        return self._send_json({
            "type": "new_word",
            "word": word
        })

    def poll(self) -> list:
        if not self.socket or not self.connected:
            return []
        
        messages = []

        try:
            readable, _, _ = select.select([self.socket], [], [], 0)
            if readable:
                data = self.socket.recv(4096)

                if not data:
                    self.connected = False
                    return [{"type": "disconnected"}]
                
                self._buffer += data.decode('utf-8')
                
                messages = self._parse_buffer_to_json()
        except (socket.error, OSError):
            self.connected = False
            return [{"type": "disconnected"}]
        
        return messages

    def _parse_buffer_to_json(self) -> list:
        messages = []
        
        while self._buffer:
            depth = 0
            in_string = False
            escape = False
            end_pos = -1

            for i, char in enumerate(self._buffer):
                if escape:
                    escape = False
                    continue
                if char == '\\' and in_string:
                    escape = True
                    continue

                if char == '"':
                    in_string = not in_string
                    continue

                if in_string: continue

                if char == '{':
                    depth += 1
                elif char == '}':
                    depth -= 1
                    if depth == 0:
                        end_pos = i + 1
                        break

            if end_pos > 0:
                json_string = self._buffer[:end_pos]
                self._buffer = self._buffer[end_pos:]

                try:
                    message = json.loads(json_string)
                    messages.append(message)
                except json.JSONDecodeError:
                    pass
            else:
                break
        
        return messages
                

            