# A session represents one connected client.

from socket import socket
from src.models.user import User
import json

class Session:

    def __init__(self, communication_socket: socket, address: tuple[str, int]):
        self.communication_socket: socket.socket = communication_socket # used to send/receive data with client over network
        self.client_address: tuple[str, int] = address
        self.user: User | None = None
        self.BUFFER_LIMIT: int = 1024

    # The request comes from client.py and obtained in the socket
    def receive_request(self) -> dict:
        if self.communication_socket is not None:
            data_string = self.communication_socket.recv(self.BUFFER_LIMIT).decode("utf-8")
            return json.loads(data_string)

    # The response comes from app.py (Business Logic)
    def send_response(self, response: dict) -> bytes:
        if self.communication_socket is not None:
            response = json.dumps(response)
            self.communication_socket.sendall(response.encode("utf-8"))

    def close_client(self) -> None:
        self.communication_socket.close()

    def close_server(self) -> None:
        self.listening_socket.close()