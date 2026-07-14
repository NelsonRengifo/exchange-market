from src.exceptions.configuration import ServerError
import json
import socket
import os


class Server:

    def __init__(self):
        self.HOST: str = os.getenv("HOST")
        if self.HOST is None:
            raise ServerError("Host address not found.")

        self.PORT: str = os.getenv("PORT")
        if self.PORT is None:
            raise ServerError("Port number not found.")

        self.BUFFER_LIMIT: int = 1024
        self.communication_socket: socket.socket | None = None  # cashier
        self.client_address:  tuple[str, int] | None = None
        self.listening_socket: socket.socket | None = None     # restaurant

    def start_server(self) -> None:
        # AF_INET = uses IPv4 address (address formatting)
        # SOCK_STREAM = uses TCP (connection type)

        self.listening_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.listening_socket.bind((self.HOST, int(self.PORT)))  # (host: str, port: int)
        self.listening_socket.listen()

    def accept_client(self) -> None:
        self.communication_socket, self.client_address = self.listening_socket.accept()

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
