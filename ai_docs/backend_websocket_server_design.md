# Detailed Design: Backend Service - WebSocket Server

## 1. Overview

The WebSocket Server is a critical component for enabling real-time collaboration and synchronization between the Backend Service and connected Frontend GUIs. Its primary role is to push `Session State` updates to clients as soon as changes occur, ensuring that the human user always has an up-to-date view of the editing session, regardless of whether the changes were initiated by themselves or the AI agent.

## 2. Core Responsibilities

-   **Connection Management:** Handle WebSocket handshake, maintain active connections with multiple clients (GUIs).
-   **Session Subscription:** Allow clients to subscribe to updates for specific `session_id`s.
-   **Message Broadcasting:** Efficiently broadcast `Session State` updates to all clients subscribed to a particular session.
-   **Heartbeat/Keep-alive:** Implement mechanisms to detect and close stale or broken connections.
-   **Scalability:** Support a large number of concurrent WebSocket connections.

## 3. Technologies (Current POC & Future Considerations)

### 3.1. Current POC Implementation (Flask-SocketIO/Flask-WebSockets)

For a Python/Flask-based backend, a library like Flask-SocketIO or Flask-WebSockets would be integrated with the main Flask application.

-   **Integration:** The WebSocket server would run alongside the Flask HTTP server, sharing the same application context.
-   **Session Tracking:** A dictionary or similar in-memory structure would map `session_id`s to lists of connected WebSocket clients.
-   **Broadcasting:** When the `Session Manager` updates a session, it would notify the WebSocket server, which then iterates through subscribed clients and sends the updated `Session State`.

### 3.2. Future Scalable Implementation

For a production environment requiring high concurrency and reliability, a dedicated WebSocket solution is preferable.

-   **Dedicated WebSocket Server (e.g., uWSGI with websockets, Gunicorn with eventlet/gevent, or a separate service like Node.js with Socket.IO):**
    -   **Asynchronous Frameworks:** Leverage asynchronous Python frameworks (e.g., FastAPI with websockets, or a dedicated `aiohttp` server) for efficient handling of many concurrent connections.
    -   **Pub/Sub Messaging (e.g., Redis Pub/Sub, Kafka):** The `Session Manager` would publish `session_updated` events to a message broker. The WebSocket server(s) would subscribe to these events and broadcast them to their connected clients. This decouples the Session Manager from the WebSocket server and allows for horizontal scaling of WebSocket instances.
    -   **Load Balancing:** Use a load balancer (e.g., Nginx, HAProxy) capable of handling WebSocket connections (e.g., sticky sessions).

## 4. Message Format

WebSocket messages will primarily be JSON objects, indicating the type of event and carrying the relevant data.

-   **`session_updated` Event:**
    ```json
    {
      "type": "session_updated",
      "payload": {
        // Full updated Session State object
        "session_id": "string",
        "base_image_url": "string",
        "current_metadata": { ... },
        "preview_url": "string",
        "selection": { ... },
        "history": [ ... ]
      }
    }
    ```

## 5. Security Considerations

-   **Authentication:** Clients must authenticate before establishing a WebSocket connection or subscribing to a session. This can be done via JWTs passed during the handshake or through an initial HTTP upgrade request.
-   **Authorization:** Ensure clients can only subscribe to sessions they are authorized to view or modify.
-   **Data Encryption:** All WebSocket communication must be encrypted using WSS (WebSocket Secure) over TLS/SSL.
-   **Input Validation:** While primarily for broadcasting, any incoming messages from clients (e.g., for subscription requests) must be validated.
-   **DoS Protection:** Implement measures to prevent malicious clients from opening too many connections or sending excessive messages.
