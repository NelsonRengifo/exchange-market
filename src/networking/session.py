# A session represents one connected client.

# Binary Protocol:
    #1 expected bytes 
    #2 message bytes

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
    def receive_request(self) -> dict | None:
        if self.communication_socket is not None:
            header = self.communication_socket.recv(4) # expected response size
            if not header:
                return
            expected_bytes: int = int.from_bytes(header, "big", signed=False) # 4 bytes used here for unsigned int
            received_bytes: int = 0
            buffer: bytearray = bytearray() # store chunks of the message here
            while received_bytes < expected_bytes:
                chunk = self.communication_socket.recv(self.BUFFER_LIMIT)
                received_bytes += len(chunk) # remember: bytes is a byte object represented as b"..." -> [104, 108, 101, ...] ASCII
                buffer.extend(chunk)

            if not buffer:
                print("---BUFFER IS EMPTY---")
                print(f"Header: {header}")
                print(f"Expected bytes: {expected_bytes}")
                print(f"Received bytes: {received_bytes}")
                print(f"Buffer: {buffer!r}")
                
            return json.loads(buffer)

    # The response comes from app.py (Business Logic) and sent to client
    def send_response(self, response: dict) -> bytes:
        if self.communication_socket is not None:
            response = json.dumps(response)
            header = len(response)
            self.communication_socket.sendall(header.to_bytes(4, "big", signed=False)) # let client know size of payload
            self.communication_socket.sendall(response.encode("utf-8"))

    def close_client(self) -> None:
        self.communication_socket.close()

    def close_server(self) -> None:
        self.listening_socket.close()