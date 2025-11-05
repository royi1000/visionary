# Initial Specification for "Photoshop Copilot"

This document outlines the initial specification for the "Photoshop Copilot" application, a collaborative, agent-centric image editing tool.

## 1. High-Level Goal: The "Copilot" Model

The core concept is a "Copilot" where a human user (via a GUI) and an AI agent (via an API) can seamlessly and concurrently modify a shared image session in real-time. The AI acts as a multimodal partner that can "see" the image, understand user requests, and perform complex edits programmatically.

## 2. Core Architectural Principles

- **Single Source of Truth:** The backend-managed `Session State` (a JSON object) is the definitive source of truth for any given editing session.
- **Non-Destructive History:** The session state maintains a JSON list of operations (an "edit stack"). The final image is rendered on demand from this history, enabling undo functionality and collaboration.
- **Real-Time Synchronization:** A WebSocket will be used to push state changes from the backend to the GUI instantly, ensuring the user sees agent-made changes in real-time.

## 3. Key Components

- **Backend Service:** A Python-based service (using Flask) that manages session state, handles image processing, and exposes the API.
- **API:** A RESTful API that allows the AI agent to interact with the editing session.
- **GUI:** (Future development) A graphical user interface for the human user.

## 4. Core API Endpoints

- `POST /v1/session/create`: Upload a new image and create a new session.
- `GET /v1/session/{session_id}`: Retrieve the current session state.
- `POST /v1/session/{session_id}/execute`: Apply a list of operations to the session history.
- `GET /render/{session_id}/latest.png`: Render the final image based on the current history.

## 5. Next Steps: Expanding the Toolset

The next phase of development will focus on expanding the set of available image manipulation tools. The following tools will be implemented:

- **`rotate`**: Rotate the image by a specified number of degrees.
- **`adjust_filter`**: Apply adjustments to the image, such as:
    - `brightness`
    - `contrast`
    - `saturation`
- **`apply_effect`**: Apply effects to the image, such as:
    - `grayscale`
    - `blur`
    - `sharpen`
