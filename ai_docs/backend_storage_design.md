# Detailed Design: Backend Service - Storage

## 1. Overview

The Storage component is responsible for the persistent storage and retrieval of all data within the "Photoshop Copilot" system. This includes the original uploaded images (Base Image Storage) and the dynamic `Session State` objects (Session State Database). It provides a reliable and scalable foundation for the non-destructive editing workflow.

## 2. Core Responsibilities

-   **Base Image Persistence:** Store original uploaded images securely and efficiently.
-   **Session State Persistence:** Store and retrieve `Session State` objects, including their history of operations.
-   **Data Integrity:** Ensure the consistency and durability of stored data.
-   **Scalability:** Handle growing volumes of images and session data.
-   **Accessibility:** Provide efficient access mechanisms for other backend components.

## 3. Sub-Components

### 3.1. Base Image Storage

-   **Purpose:** Stores the raw, original image files uploaded by users.
-   **Details:**
    -   Images are stored as-is, without modification.
    -   Each image is associated with a `session_id` (or a unique identifier that can be mapped to a session).
    -   Provides methods for saving new images and retrieving existing ones.
-   **Technologies (Current POC & Future Considerations):**
    -   **Current POC:** Local filesystem (`uploads/` directory). Simple for development, but not scalable or robust for production.
    -   **Future Scalable:**
        -   **Cloud Object Storage (Recommended):** Amazon S3, Google Cloud Storage, Azure Blob Storage.
            -   **Benefits:** High durability, availability, scalability, cost-effectiveness, built-in security features, global distribution.
            -   **Access:** Accessed via SDKs or REST APIs.
        -   **Network Attached Storage (NAS)/Storage Area Network (SAN):** For on-premise deployments requiring shared file access.

### 3.2. Session State Database

-   **Purpose:** Stores the JSON representation of each `Session State` object, including its history of operations.
-   **Details:**
    -   Optimized for fast read/write access to JSON documents.
    -   Supports efficient querying by `session_id`.
    -   Crucial for maintaining the non-destructive history and enabling real-time updates.
-   **Technologies (Current POC & Future Considerations):**
    -   **Current POC:** In-memory Python dictionary (`sessions = {}`). Highly performant for a single instance but loses data on restart and does not scale.
    -   **Future Scalable:**
        -   **NoSQL Document Database (Recommended):** MongoDB, Couchbase, DynamoDB (AWS).
            -   **Benefits:** Excellent for storing flexible JSON-like documents, scales horizontally, high read/write throughput.
            -   **Schema:** The `Session State` JSON structure maps directly to a document.
        -   **Key-Value Store:** Redis, Memcached.
            -   **Benefits:** Extremely fast for `session_id` lookups. Can be used as a primary store or as a caching layer on top of a more persistent database.
            -   **Considerations:** May require serialization/deserialization of the JSON `Session State`.
        -   **Relational Database (e.g., PostgreSQL with JSONB):**
            -   **Benefits:** Strong consistency, ACID properties. JSONB support allows efficient storage and querying of JSON data within a relational context.
            -   **Considerations:** May require more complex schema design for the history array compared to a pure document database.

## 4. Interactions with Other Components

-   **Session Manager:** The primary consumer of the Storage component, calling its methods to:
    -   Save new base images.
    -   Load base images for processing.
    -   Save new `Session State` objects.
    -   Retrieve `Session State` objects.
    -   Update `Session State` objects (e.g., appending to history).
-   **Image Processor:** Reads base images and writes rendered images to the Base Image Storage (or a dedicated rendered image storage).

## 5. Security Considerations

-   **Access Control:** Implement strict access policies (IAM roles, API keys) to ensure only authorized backend services can access storage.
-   **Encryption:**
    -   **At Rest:** Encrypt stored images and database contents (e.g., S3 server-side encryption, database encryption).
    -   **In Transit:** Use SSL/TLS for all communication with storage services.
-   **Data Backup & Recovery:** Implement robust backup and disaster recovery strategies for all persistent data.
-   **Data Retention:** Define and enforce data retention policies for images and session histories.
