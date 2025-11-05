# High-Level Design: Photoshop Copilot System

## 1. Introduction

The "Photoshop Copilot" is envisioned as a collaborative image editing application where a human user, interacting via a Graphical User Interface (GUI), and an AI agent, interacting via a programmatic API, can seamlessly and concurrently modify a shared image session in real-time. The AI acts as an intelligent, multimodal partner capable of understanding visual context and executing complex editing tasks.

## 2. Core Architectural Principles

-   **Single Source of Truth (Session State):** The backend maintains a canonical `Session State` object for each active editing session. This state is the sole authority on the current image, its history, and metadata. Both the GUI and the AI agent interact exclusively with this state.
-   **Non-Destructive History:** The `Session State` does not store raw pixel data as its primary representation. Instead, it maintains an ordered JSON list of operations (an "edit stack" or "history"). The final image is rendered on demand by applying this history to a base image. This approach inherently supports unlimited undo/redo functionality and facilitates collaborative editing by tracking changes as discrete operations.
-   **Real-Time Synchronization:** A WebSocket connection is established between the backend and the human user's GUI. Any changes to the `Session State`, whether initiated by the human or the AI agent, are immediately broadcast via this WebSocket to all connected clients, ensuring real-time visual updates and a consistent view of the editing process.

## 3. System Components

### 3.1. Frontend (GUI)

-   **Purpose:** Provides the human user interface for image viewing, manipulation, and interaction with the AI agent.
-   **Key Responsibilities:**
    -   Display the current rendered image based on `preview_url` from the `Session State`.
    -   Allow users to initiate image operations (e.g., filters, selections) via UI controls.
    -   Send user-initiated operations to the Backend API.
    -   Receive real-time `Session State` updates via WebSocket and reflect changes in the UI.
    -   Display AI agent's actions (e.g., new selections, applied filters).

### 3.2. Backend Service

-   **Purpose:** The central orchestrator, managing session state, processing image operations, and facilitating communication between the GUI and AI agent.
-   **Key Sub-Components:**
    -   **API Gateway:** Exposes RESTful endpoints for session management and operation execution. Handles authentication and authorization.
    -   **WebSocket Server:** Manages real-time connections to GUIs, broadcasting `Session State` updates.
    -   **Session Manager:**
        -   Creates, retrieves, and updates `Session State` objects.
        -   Appends new operations to the session's history.
        -   Triggers image rendering upon state changes.
    -   **Image Processor:**
        -   Applies operations from the session history to the base image.
        -   Generates the `preview_url` (rendered image).
        -   Utilizes image manipulation libraries (e.g., Pillow in Python).
    -   **Storage:**
        -   **Base Image Storage:** Stores original uploaded images (e.g., S3, local filesystem).
        -   **Session State Database:** Persists `Session State` objects (e.g., NoSQL DB like MongoDB or Redis for speed).

### 3.3. AI Agent (External)

-   **Purpose:** An intelligent entity that collaborates with the human user by understanding requests, performing visual analysis, and executing programmatic image edits.
-   **Key Responsibilities:**
    -   **Vision Module:** Analyzes the current image (obtained via `GET /render/{session_id}/latest.png`) to understand content, identify objects, regions, or patterns.
    -   **Reasoning/Planning Module:** Interprets human language requests, formulates a plan of action, and translates it into a sequence of API calls.
    -   **Action Module:** Calls the Backend API's `execute` endpoint to apply operations to the session.

## 4. Data Flow

1.  **Session Creation:** GUI uploads image -> Backend API (`POST /v1/session/create`) -> Session State created -> Initial state returned to GUI.
2.  **Human-Initiated Edit:** GUI sends operation -> Backend API (`POST /v1/session/{session_id}/execute`) -> Session State updated -> Image Processor renders new preview -> WebSocket broadcasts updated state to GUI.
3.  **AI-Initiated Edit:** AI Agent (Vision) requests current image (`GET /render/{session_id}/latest.png`) -> AI Agent (Action) sends operation -> Backend API (`POST /v1/session/{session_id}/execute`) -> Session State updated -> Image Processor renders new preview -> WebSocket broadcasts updated state to GUI.
4.  **Real-time Updates:** Any change to `Session State` (human or AI) triggers a WebSocket broadcast, updating all connected GUIs.

## 5. Session State Structure

```json
{
  "session_id": "string",
  "base_image_url": "string" (URL to original uploaded image),
  "current_metadata": {
    "width": "integer",
    "height": "integer"
  },
  "preview_url": "string" (URL to the latest rendered image),
  "selection": {
    "type": "string" (e.g., "rectangle", "polygon", "mask"),
    "x": "integer", "y": "integer", "width": "integer", "height": "integer",
    "points": "array" (for polygon), "mask_url": "string" (for mask)
  },
  "history": [
    {
      "op_id": "string",
      "tool": "string" (e.g., "resize", "adjust_filter", "rotate"),
      "params": "object" (tool-specific parameters),
      "applied_at": "datetime string",
      "applied_by": "string" (e.g., "human", "agent")
    }
  ]
}
```

## 6. API Endpoints (Expanded)

-   `POST /v1/session/create`: Uploads a new image and initializes a session.
-   `GET /v1/session/{session_id}`: Retrieves the current `Session State` object.
-   `POST /v1/session/{session_id}/execute`: Accepts a list of operations to be applied to the session history. Returns the updated `Session State`.
    -   **Operations:**
        -   `resize`: `{"tool": "resize", "params": {"width": int, "height": int}}`
        -   `rotate`: `{"tool": "rotate", "params": {"degrees": float}}`
        -   `adjust_filter`: `{"tool": "adjust_filter", "params": {"filter": "brightness"|"contrast"|"saturation", "amount": float, "region": object (optional)}}`
        -   `apply_effect`: `{"tool": "apply_effect", "params": {"effect": "grayscale"|"blur"|"sharpen", "region": object (optional)}}`
        -   `draw_text`: `{"tool": "draw_text", "params": {"text": string, "position": object, "font_size": int, "color": string}}`
        -   `create_selection`: `{"tool": "create_selection", "params": {"region": object}}`
        -   `get_objects`: `{"tool": "get_objects", "params": {"prompt": string}}` (Read-only, returns bounding boxes)
-   `GET /render/{session_id}/latest.png`: Returns the fully rendered image based on the current history. This is the primary "vision" input for the AI agent.

## 7. Vision-Enabled Tools

Crucially, many API tools will be designed to accept `region` or `mask` parameters. This allows the AI Agent, after performing visual analysis, to precisely target operations to specific areas of the image. The `region` object can specify rectangles, polygons, or references to generated masks.

## 8. Future Considerations

-   **Scalability:** Implement a robust queuing system for image processing tasks to handle high load. Consider distributed storage for images and session states.
-   **Security:** Implement proper authentication and authorization for API access. Secure WebSocket connections.
-   **Extensibility:** Design the operation history and image processing pipeline to be easily extensible with new tools and filters.
-   **Error Handling & Resilience:** Comprehensive error logging, graceful degradation, and retry mechanisms.
-   **Performance:** Optimize image rendering and WebSocket communication for low latency.
-   **Agent Management/Orchestration (MCP):** As the system scales to include multiple AI agents or different types of agents, a dedicated management control plane (MCP) will be necessary. This component would handle:
    -   **Agent Registration & Discovery:** Onboarding and tracking available AI agents.
    -   **Task Assignment & Load Balancing:** Distributing tasks efficiently among agents.
    -   **Monitoring & Logging:** Tracking agent performance, status, and activity.
    -   **Configuration Management:** Centralized management of agent settings and capabilities.
