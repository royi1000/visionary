# Detailed Design: Backend Service - Image Processor

## 1. Overview

The Image Processor is responsible for applying the sequence of operations stored in a session's history to the base image, ultimately generating the latest rendered image (`preview_url`). It is a stateless component that receives instructions from the Session Manager and performs the actual pixel manipulation.

## 2. Core Responsibilities

-   **Operation Execution:** Interpret and apply individual image manipulation operations (e.g., resize, rotate, filters, effects) from the session history.
-   **Image Rendering:** Generate the final image by applying all historical operations to the base image.
-   **Output Management:** Save the rendered image to a designated storage location and provide its URL/path back to the Session Manager.
-   **Error Handling:** Gracefully handle invalid operations or image processing failures.

## 3. Key Methods/Functions

### 3.1. `render_image(session_id, base_image_path, history)`

-   **Input:** `session_id`, `base_image_path` (path to the original image), `history` (list of operation objects).
-   **Process:**
    1.  Load the base image from `base_image_path`.
    2.  Iterate through the `history` list:
        a.  For each operation, identify the `tool` and `params`.
        b.  Apply the corresponding image manipulation function using a library like Pillow.
        c.  Handle `region` parameters for operations that apply to specific areas (e.g., cropping, localized filters).
    3.  Save the final processed image to the `RENDER_FOLDER` (e.g., `renders/{session_id}_latest.png`).
    4.  Return the path/URL of the saved rendered image.
-   **Output:** `preview_image_path` (string).

## 4. Supported Operations (as per POC and `initial_spec.md`)

-   **`resize`:**
    -   `params`: `{"width": int, "height": int}`
    -   **Implementation:** `Image.resize((width, height))`
-   **`rotate`:**
    -   `params`: `{"degrees": float}`
    -   **Implementation:** `Image.rotate(degrees)`
-   **`adjust_filter`:**
    -   `params`: `{"filter": "brightness"|"contrast"|"saturation", "amount": float, "region": object (optional)}`
    -   **Implementation:**
        -   `ImageEnhance.Brightness(img).enhance(amount)`
        -   `ImageEnhance.Contrast(img).enhance(amount)`
        -   `ImageEnhance.Color(img).enhance(amount)`
        -   **Region Handling:** For operations with a `region` parameter, the image should be cropped to the region, the filter applied, and then pasted back onto the original image. This requires careful handling of coordinates and image modes.
-   **`apply_effect`:**
    -   `params`: `{"effect": "grayscale"|"blur"|"sharpen", "region": object (optional)}`
    -   **Implementation:**
        -   `img.convert('L')` (for grayscale)
        -   `img.filter(ImageFilter.BLUR)`
        -   `img.filter(ImageFilter.SHARPEN)`
        -   **Region Handling:** Similar to `adjust_filter`, apply effect only to the specified region.

## 5. Technologies

-   **Primary Library:** Pillow (PIL Fork) for Python image processing.
-   **Future Considerations:**
    -   **OpenCV:** For more advanced image analysis, computer vision tasks, and potentially GPU-accelerated processing.
    -   **ImageMagick/GraphicsMagick:** External command-line tools that can be invoked for complex transformations, especially if Python libraries become a bottleneck.
    -   **GPU Acceleration:** For very high-performance requirements, consider libraries that leverage GPUs (e.g., `cupy`, `tensorflow-graphics`).

## 6. Interactions with Other Components

-   **Session Manager:** Invokes the Image Processor to render images and receives the `preview_image_path`.
-   **Storage:** Reads base images and writes rendered images to the designated storage.

## 7. Performance & Scalability Considerations

-   **Asynchronous Execution:** Image rendering can be a time-consuming task. It should be executed asynchronously, ideally via a message queue (e.g., Celery with RabbitMQ/Redis) to avoid blocking the main API thread.
-   **Worker Pool:** Maintain a pool of Image Processor workers that can pick up rendering jobs from the queue.
-   **Resource Management:** Image processing is memory and CPU intensive. Ensure workers have adequate resources and implement safeguards against out-of-memory errors for very large images.
-   **Caching:** Cache rendered images to avoid re-processing if the history has not changed.
-   **Incremental Rendering:** For very long histories, explore techniques for incremental rendering or only re-rendering affected regions.
