System Mnemonic: "Photoshop Copilot" ArchitectureThis document outlines the high-level architecture for a collaborative, agent-centric image editing application. The system is designed to allow a human user (via a GUI) and an AI agent (via an API) to seamlessly and concurrently modify a shared image session.1. High-Level Goal: The "Copilot" ModelThe core concept is a "Copilot" where a human and an AI agent collaborate on the same "document" (an image) in real-time. The AI is not just a "blind" tool; it is a multimodal partner that can "see" the image, understand user requests, and perform complex edits by programmatically calling the same API the human's GUI uses.Use Cases:Agent as "Doer": The human asks the agent to perform a complex task.Human: "The sky in the top-left looks dull. Make it more vibrant."Agent (Vision): Analyzes the image, identifies the sky's coordinates as (0, 0, 400, 300).Agent (Action): Calls the API to apply a saturation filter to that specific region.Agent as "Helper": The human asks the agent for help with a selection.Human: "Can you select the main building for me?"Agent (Vision): Generates a complex polygon or mask for the building.Agent (Action): Calls the API to create a new selection in the session.Human: The selection appears in the GUI, and the human can now use their GUI tools (like "brightness") on the agent-provided selection.2. Core Architectural PrinciplesSingle Source of Truth: The Session State, managed by the backend, is the one and only source of truth. Both the GUI and the API modify this state.Non-Destructive History: The Session State is not the final pixel data. It is a JSON list of operations (an "edit stack" or "history"). The final image is rendered on demand from this history. This is essential for "undo" and collaboration.Real-Time Synchronization: A WebSocket is used to push state changes from the backend to the human's GUI instantly. When the agent makes a change, the human sees it immediately.3. Key Components & Data FlowWeb GUI (Human Interface):Holds the current session_id.Listens on a WebSocket for session_updated events.When the user clicks a button (e.g., "Brightness +10"), it calls the POST /v1/session/{id}/execute API.When the WebSocket fires, it re-fetches the session state and re-renders the image preview.AI Agent (LLM + Vision):Is given a user prompt, the current image URL (for vision), and a "Tool Manifest" (the API spec).Plans a series of actions based on its vision analysis.Calls the same POST /v1/session/{id}/execute API as the human.Backend (The "Core"):API Layer: Exposes the REST API for the GUI and Agent.Session Manager: Manages the Session State (likely in a Redis or in-memory DB).Rendering Engine: (e.g., using Pillow, OpenCV, or ImageMagick) Re-renders the image by re-applying the entire operation history to the base image whenever a change is made. (This can be optimized later with caching/snapshotting).WebSocket Server: Notifies the GUI of any changes to the session state.4. The Session State Data ModelThe Session State is a JSON object that represents the entire "document."Example Session State (session_id: "xyz-789"):{
  "session_id": "xyz-789",
  "base_image_url": "original_uploads/sunset.jpg",
  "current_metadata": {
    "width": 800,
    "height": 600
  },
  "preview_url": "/render/xyz-789/latest.png",
  "selection": {
    "type": "rectangle",
    "x": 0, "y": 0, "width": 800, "height": 600
  },
  "history": [
    {
      "op_id": "op-001",
      "tool": "resize",
      "params": { "width": 1000 },
      "applied_at": "2025-11-04T17:50:01Z"
    },
    {
      "op_id": "op-002",
      "tool": "crop",
      "params": { "x": 50, "y": 50, "width": 800, "height": 600 },
      "applied_at": "2025-11-04T17:50:05Z"
    },
    {
      "op_id": "op-003",
      "tool": "adjust_filter",
      "params": {
        "filter": "saturation",
        "amount": 25,
        "region": { "type": "rect", "x": 0, "y": 0, "width": 400, "height": 300 }
      },
      "applied_at": "2025-11-04T17:50:15Z",
      "applied_by": "agent"
    }
  ]
}
5. Core API Endpoints (High-Level)POST /v1/session/createAction: Upload a new image (multipart/form-data).Returns: The initial Session State object, including the new session_id.POST /v1/session/{session_id}/executeAction: This is the workhorse for both human and agent. It accepts a list of operations to be added to the history.Request Body:{
  "operations": [
    { "tool": "adjust_filter", "params": { "filter": "brightness", "amount": 10 } },
    { "tool": "rotate", "params": { "degrees": 90.0 } }
  ]
}
Returns: The new, updated Session State.Backend Action: Appends operations to history, re-renders the image, and broadcasts the session_updated event on the WebSocket.GET /v1/session/{session_id}Action: Gets the current session state object.GET /render/{session_id}/latest.pngAction: Gets the fully rendered image based on the current history. (This is the URL the agent uses for vision).6. Example "Vision-Enabled" Tool ManifestYour API must provide tools that are "smarter" than simple filters. They must accept coordinates, regions, or masks that the AI Agent will generate from "seeing" the image.Tool NameParametersDescriptionYoutube(none)Returns current image width, height, etc.adjust_filterfilter (string), amount (int), region (object, optional)Applies a filter (e.g., "brightness", "saturation", "contrast"). region can be {"type": "rect", "x":...} or {"type": "polygon", "points": [...]}.apply_effecteffect (string), region (object, optional)Applies an effect (e.g., "grayscale", "blur", "sharpen") to a specific region.draw_texttext, position, font_size, colorposition is provided by the agent (e.g., {"x": 100, "y": 250}).create_selectionregion (object)Sets the active selection for the session. The GUI will show this, and the human can then act on it.get_objectsprompt (string, optional)A read-only tool. e.g., {"prompt": "Find all faces"}. Returns a list of bounding boxes, which the agent can then use to apply filters.
