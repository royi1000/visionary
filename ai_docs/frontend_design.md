# Detailed Design: Frontend (GUI)

## 1. Overview

The Frontend GUI serves as the primary interface for the human user to interact with the "Photoshop Copilot" system. It provides a visual representation of the image editing session, allows users to initiate operations, and displays real-time updates from both human and AI agent actions.

## 2. Core Responsibilities

-   **Image Display:** Render the current state of the image editing session, reflecting all applied operations.
-   **User Input & Controls:** Provide intuitive UI elements for users to select tools, adjust parameters, and initiate actions.
-   **Real-time Feedback:** Visually represent changes to the image and session state as they occur, driven by WebSocket updates.
-   **AI Interaction:** Display AI-generated selections, suggestions, or completed tasks.
-   **Session Management:** Allow users to create new sessions, load existing ones, and potentially manage session history (undo/redo).

## 3. Key Modules/Components

### 3.1. Image Canvas/Viewer

-   **Purpose:** The central area for displaying the image.
-   **Details:**
    -   Receives `preview_url` from the backend via WebSocket updates.
    -   Efficiently loads and displays the image.
    -   Handles zooming, panning, and basic navigation.
    -   Potentially overlays UI elements like selection boundaries.

### 3.2. Tool Palette/Toolbar

-   **Purpose:** Provides access to various image editing tools.
-   **Details:**
    -   Buttons/icons for tools like crop, rotate, filters, brushes, selection tools.
    -   When a tool is selected, relevant parameter controls appear.

### 3.3. Parameter Panels/Sliders

-   **Purpose:** Allows users to adjust parameters for selected tools (e.g., brightness amount, rotation degrees).
-   **Details:**
    -   Dynamically updates based on the active tool.
    -   Sends parameter changes to the backend as part of an operation.

### 3.4. History Panel

-   **Purpose:** Displays the non-destructive history of operations applied to the image.
-   **Details:**
    -   Lists operations in chronological order.
    -   Indicates whether an operation was applied by a "human" or "agent".
    -   Supports clicking on history items to revert to a previous state (triggers backend API call).

### 3.5. AI Interaction Panel

-   **Purpose:** Facilitates communication and collaboration with the AI agent.
-   **Details:**
    -   Text input field for natural language commands to the AI.
    -   Display area for AI responses, suggestions, or confirmations.
    -   Buttons to accept/reject AI suggestions.

### 3.6. WebSocket Client

-   **Purpose:** Maintains a real-time connection to the Backend WebSocket Server.
-   **Details:**
    -   Listens for `session_updated` events.
    -   Parses incoming `Session State` JSON.
    -   Triggers updates to the Image Canvas, History Panel, and other relevant UI components.

## 4. Interaction Flows

### 4.1. User Applies a Filter

1.  User selects "Adjust Filter" tool from palette.
2.  Parameter panel for filters appears (e.g., brightness slider).
3.  User adjusts slider.
4.  GUI constructs an operation object: `{"tool": "adjust_filter", "params": {"filter": "brightness", "amount": 1.2}}`.
5.  GUI sends `POST /v1/session/{session_id}/execute` with the operation.
6.  Backend processes, updates `Session State`, renders new preview, and broadcasts via WebSocket.
7.  GUI receives WebSocket update, refreshes image, and updates history panel.

### 4.2. AI Agent Makes a Selection

1.  AI Agent (via its own API call) sends `POST /v1/session/{session_id}/execute` with `{"tool": "create_selection", "params": {"region": ...}}`.
2.  Backend processes, updates `Session State`, and broadcasts via WebSocket.
3.  GUI receives WebSocket update.
4.  GUI updates the visual representation of the active selection on the image canvas.
5.  AI Interaction Panel might display a message like "AI created a selection for the main building."

## 5. Technologies (Suggested)

-   **Framework:** React, Vue.js, or Angular for component-based UI development.
-   **State Management:** Redux, Vuex, or Context API for managing complex UI state.
-   **Styling:** Tailwind CSS, Material-UI, or Bootstrap for responsive and modern design.
-   **Communication:** Native WebSocket API or a library like Socket.IO for real-time updates.

## 6. Future Enhancements

-   **Advanced Selection Tools:** Magic wand, lasso, intelligent object selection.
-   **Layer Support:** Introduce concept of layers for more complex editing.
-   **Collaborative Cursors:** Show other users'/agents' active areas of interest.
-   **Performance Optimization:** WebGL for canvas rendering, image tiling for large images.
