# Detailed Design: Backend Service - API Gateway

## 1. Overview

The API Gateway acts as the single entry point for all client requests (both GUI and AI Agent) into the Backend Service. It is responsible for routing requests, handling authentication/authorization, and potentially basic rate limiting or request transformation. For our initial Python-based POC, the Flask application itself will serve as a monolithic API Gateway and core service.

## 2. Core Responsibilities

-   **Request Routing:** Direct incoming HTTP requests (`/v1/session/*`, `/render/*`) to the appropriate internal handlers.
-   **Authentication & Authorization:** Secure API endpoints, ensuring only legitimate and authorized users/agents can perform actions.
-   **Input Validation:** Validate request payloads against expected schemas to prevent malformed data from reaching core logic.
-   **Rate Limiting (Future):** Protect against abuse by limiting the number of requests clients can make within a given timeframe.
-   **Response Formatting:** Ensure consistent JSON responses for API calls.

## 3. Technologies (Current POC & Future Considerations)

### 3.1. Current POC Implementation (Flask as Monolith)

-   **Framework:** Flask (Python web microframework)
-   **Routing:** Flask's `@app.route()` decorators handle mapping URLs to Python functions.
-   **Authentication:** Not implemented in the POC (authentication would typically involve Flask-Login, JWTs, or similar).
-   **Validation:** Basic manual validation within endpoint functions.

### 3.2. Future Scalable Implementation

For a production-grade system, separating the API Gateway from the core logic offers significant benefits:

-   **Nginx/Envoy Proxy:** Can serve as a robust, high-performance edge proxy for:
    -   Load balancing across multiple backend instances.
    -   SSL/TLS termination.
    -   Advanced routing rules.
    -   Static file serving.
-   **Dedicated API Gateway Service (e.g., Kong, AWS API Gateway, Azure API Management):** These specialized services provide out-of-the-box features for:
    -   Centralized API management.
    -   Advanced traffic management (throttling, caching).
    -   Integrated developer portals.
    -   Security policies (OAuth2, API Keys).
    -   Monitoring and analytics.
-   **Authentication Service:** A separate microservice for issuing and validating JWTs or API keys.

## 4. API Endpoints Managed

The API Gateway (currently the Flask app) manages the following key endpoints:

-   `POST /v1/session/create`
    -   **Description:** Uploads a base image and initializes a new editing session.
    -   **Authentication:** Required.
    -   **Input:** `multipart/form-data` containing the image file.
    -   **Output:** `Session State` JSON.
-   `GET /v1/session/{session_id}`
    -   **Description:** Retrieves the current state of a specified editing session.
    -   **Authentication:** Required.
    -   **Input:** `session_id` (UUID) in the URL path.
    -   **Output:** `Session State` JSON.
-   `POST /v1/session/{session_id}/execute`
    -   **Description:** Applies one or more image manipulation operations to the session's history.
    -   **Authentication:** Required.
    -   **Input:** `session_id` (UUID) in the URL path; JSON body containing an array of operation objects.
    -   **Output:** Updated `Session State` JSON.
-   `GET /render/{session_id}/latest.png`
    -   **Description:** Serves the latest rendered image for a session.
    -   **Authentication:** Optionally required (e.g., for private sessions).
    -   **Input:** `session_id` (UUID) in the URL path.
    -   **Output:** Image file (PNG).

## 5. Security Considerations

-   **Authentication:** Implement robust user/agent authentication (e.g., JWT, API keys).
-   **Authorization:** Ensure that session operations can only be performed by the session owner or authorized collaborators.
-   **Input Validation:** Strict validation of all incoming data to prevent injection attacks or unexpected behavior.
-   **Rate Limiting:** Protect against DoS attacks and resource exhaustion.
-   **HTTPS:** All API communication must use HTTPS to encrypt data in transit.
