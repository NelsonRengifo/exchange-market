from src.exceptions.configuration import ServerError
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

        self.listening_socket: socket.socket | None = None     # restaurant

    def start_server(self) -> None:
        # AF_INET = uses IPv4 address (address formatting)
        # SOCK_STREAM = uses TCP (connection type)

        self.listening_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.listening_socket.bind((self.HOST, int(self.PORT)))  # (host: str, port: int)
        self.listening_socket.listen()

    # return the data
    def accept_client(self) -> tuple[socket.socket, tuple]:
        communication_socket, client_address = self.listening_socket.accept()
        return (communication_socket, client_address)
