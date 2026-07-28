Exchange Simulator

Overview

This project is an educational backend exchange simulator built from scratch to learn the core concepts behind modern backend systems and exchange architecture.

The goal was to understand how each component works internally rather than relying on frameworks or third-party libraries that hide implementation details behind abstractions.

The project focuses on the following topics:

- Object-oriented design
- Matching algorithms for limit and market orders
- State management for users, orders, trades, and the exchange
- Event-driven architecture
- Networking concepts including TCP servers, sockets, client connections, and a custom binary protocol
- Concurrency concepts including critical sections, race conditions, locks, thread safety, and shared vs. thread-local data
- Database design using PostgreSQL and the PostgreSQL command line tools
- Performance engineering through throughput, latency, and profiling benchmarks
- Automated testing using pytest to verify each layer before building the next one
- Implementing a multi-threaded system using python's threading module

The project intentionally avoids backend frameworks in order to understand how these systems work from the ground up.

---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

Architecture

The exchange is organized into several layers, each with a specific responsibility.

Models

The core domain objects used throughout the application.

- User
- Order
- Trade

These objects represent the state of the exchange and are shared across the different components.

Order Book

Each trading symbol owns an independent order book.

The order book stores all currently active buy and sell orders for a single symbol and maintains the data structures required by the matching engine.

Matching Engine

The matching engine is responsible for matching incoming orders against the order book.

Responsibilities include:

- Processing limit orders
- Processing market orders
- Enforcing price-time priority
- Creating trades when compatible orders are found

Exchange Manager

The Exchange Manager coordinates the rest of the system.

Responsibilities include:

- Receiving new orders
- Updating exchange state
- Coordinating the matching engine
- Synchronizing users and orders
- Managing persistence
- Maintaining consistency across the exchange
- Application Layer (app.py)

app.py acts as the entry point of the server.

Responsibilities include:

- Accepting TCP connections
- Managing client sessions
- Receiving and decoding requests
- Dispatching commands
- Returning responses to clients

---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

Performance Analysis

To evaluate the system, three benchmarking tools were implemented.

Throughput

Measures how much useful work the exchange can perform over time.

Metrics include:

- Orders processed per second
- Trades executed per second
- Database writes per second

Latency

Measures how long the server takes to process a request.

Metrics include:

- Average latency
- Median (P50)
- P95
- P99
- Maximum latency

Profiling

Measures where the server spends its processing time during each request.

The profiler records time spent in:

- Exchange Manager (Submitting orders)
- Matching Engine
- Persistence
- Lock waiting

---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

Findings

Profiling showed that the matching engine and exchange logic account for only a small portion of each request.

Workload: 20 bots, 5000 orders per bot (random)

Approximately:

- Persistence: ~61% of request execution time
- Lock waiting: ~39% of request execution time
- Exchange logic and matching: Less than 1%

Because persistence occurs inside the critical section protected by the matching engine lock, reducing persistence time is expected to also reduce lock contention and improve overall system performance.

---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

Testing

Each layer of the application was tested with pytest before moving on to the next stage of development.

This helped verify the correctness of individual components before integrating them into the complete system.

test performed: 

- Intergration tests
- Unit tests
