# Detailed Design: Backend Service - Session Manager

## 1. Overview

The Session Manager is the core component responsible for maintaining the `Session State` for each active image editing session. It acts as the single source of truth for all session-related data, including the base image reference, current metadata, selection info, and the non-destructive history of operations. It is central to ensuring consistency across the GUI and AI agent interactions.

## 2. Core Responsibilities

-   **Session Creation:** Initialize a new `Session State` object upon image upload, generate a unique `session_id`.
-   **Session Retrieval:** Provide methods to fetch the current `Session State` by its `session_id`.
-   **Operation Application:** Accept new operations, validate them, append them to the session's history, and trigger subsequent processes (rendering, WebSocket broadcast).
-   **Session Persistence:** Interface with the Storage component to load and save session states.
-   **History Management:** Manage the non-destructive history stack (e.g., provide internal mechanisms for undo/redo if exposed via API).
-   **State Consistency:** Ensure atomicity of state updates, especially in concurrent scenarios.

## 3. Data Structure: Session State (JSON)

```json
{
  "session_id": "string" (UUID, unique identifier for the session),
  "user_id": "string" (ID of the user who owns/created the session, for authorization),
  "base_image_path": "string" (Path to the original image in Storage),
  "current_metadata": {
    "width": "integer", (Current effective width of the image based on history)
    "height": "integer" (Current effective height of the image based on history)
  },
  "preview_image_path": "string" (Path to the latest rendered image in Storage),
  "selection": {
    "type": "string" (e.g., "rectangle", "polygon", "mask", "none"),
    "data": "object" (Coordinates, points, or reference to mask data depending on type)
  },
  "history": [
    {
      "op_id": "string" (UUID for this specific operation),
      "tool": "string" (e.g., "resize", "adjust_filter", "rotate"),
      "params": "object" (Tool-specific JSON parameters),
      "applied_at": "datetime string" (ISO 8601 format),
      "applied_by": "string" (e.g., "human", "agent", "system"),
      "status": "string" (e.g., "completed", "failed", "pending" - useful for async operations)
    }
  ],
  "created_at": "datetime string",
  "last_modified_at": "datetime string"
}
```

## 4. Key Methods/Functions

### 4.1. `create_session(user_id, image_file_data)`

-   **Input:** `user_id`, raw image file data.
-   **Process:**
    1.  Generate `session_id` (UUID).
    2.  Save `image_file_data` to Base Image Storage (via Storage component), get `base_image_path`.
    3.  Create initial `Session State` object.
    4.  Store `Session State` in Session State Database (via Storage component).
    5.  Trigger initial rendering (via Image Processor).
-   **Output:** Newly created `Session State` object.

### 4.2. `get_session(session_id, user_id)`

-   **Input:** `session_id`, `user_id` (for authorization).
-   **Process:**
    1.  Retrieve `Session State` from Session State Database.
    2.  Verify `user_id` authorization.
-   **Output:** `Session State` object.

### 4.3. `apply_operations(session_id, user_id, operations)`

-   **Input:** `session_id`, `user_id`, list of operation objects.
-   **Process:**
    1.  Retrieve `Session State` from Session State Database.
    2.  Verify `user_id` authorization.
    3.  For each operation:
        a.  Validate operation structure and parameters.
        b.  Assign `op_id`, `applied_at`, `applied_by` (from context).
        c.  Append operation to `history` list in `Session State`.
    4.  Update `Session State` in Session State Database.
    5.  Trigger `Image Processor` to re-render the image (asynchronously).
    6.  Notify `WebSocket Server` to broadcast `session_updated` event with the new `Session State`.
-   **Output:** Updated `Session State` object.

## 5. Interactions with Other Components

-   **API Gateway:** Receives incoming HTTP requests and forwards them to appropriate Session Manager methods.
-   **Image Processor:** Asynchronously called by Session Manager to re-render images after state changes.
-   **WebSocket Server:** Notified by Session Manager to broadcast `session_updated` events.
-   **Storage:** Accessed by Session Manager for reading/writing base images and `Session State` objects.

## 6. Technologies (Current POC & Future Considerations)

### 6.1. Current POC Implementation

-   **Storage:** In-memory dictionary for `Session State` and local filesystem for images.
-   **Concurrency:** Flask's built-in server (development only) handles requests sequentially for a single process. Not production-ready for concurrency.

### 6.2. Future Scalable Implementation

-   **Data Store:** Redis or a dedicated NoSQL database (like MongoDB, DynamoDB) for `Session State` persistence, providing fast read/write and scalability.
-   **Caching:** In-memory caches (e.g., Redis) for frequently accessed `Session State` data.
-   **Concurrency:** Asynchronous frameworks (e.g., FastAPI, `aiohttp`) with a production-grade WSGI server (Gunicorn, uWSGI) running with multiple workers/threads, or an event loop.
-   **Queueing:** For image rendering, integrate a message queue (e.g., RabbitMQ, Kafka, AWS SQS) to decouple rendering from API requests, preventing timeouts for complex operations. The Session Manager places a rendering job on the queue, and the Image Processor consumes from it.

## 7. Security Considerations

-   **Authorization:** All `get_session` and `apply_operations` calls must verify the `user_id` associated with the `session_id`.
-   **Input Validation:** Strict validation of operation parameters to prevent malicious inputs or unexpected behavior.
-   **Rate Limiting:** Implement rate limits on `apply_operations` to prevent abuse.
