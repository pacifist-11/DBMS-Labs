# Lab Experiment 4: REST Architecture & Constraints Analysis

This document verifies how the designed BookFlow Semantic Search API aligns with standard RESTful principles and architectural constraints.

---

## 1. Statelessness (Stateless Constraint)
Statelessness is a fundamental design constraint of the REST (Representational State Transfer) architecture:

* **Definition**: 
  In a stateless design, the server is prohibited from keeping or persisting session state from the client on the server-side. Every single request sent by a client to a server must be self-contained, including all necessary context, metadata, and data required to process that specific request.
  
* **Application in the Search Endpoint (`GET /v1/books/search`)**:
  - The client provides the search query (`q`) and limit parameters directly in the query string of each request.
  - The server does not remember previous search history, pagination offsets, or user context from previous requests.
  - If the same request is sent multiple times or sent across different instances of the server, the response remains identical.
  - Because no session token, cookie, or session database lookup is required to determine the state of the client's search session, this design conforms completely to the **Stateless** constraint.

---

## 2. Proper HTTP Verbs Usage
REST APIs utilize standard HTTP request methods to indicate the actions being performed on resources:

* **`GET` for Retrieval (Safe & Idempotent)**:
  - The search endpoint uses `GET`. In REST, `GET` requests are designed strictly to fetch or retrieve resource representations.
  - **Safe**: Reading resources does not modify the state of the database catalog.
  - **Idempotent**: Performing the search query multiple times results in the same outcome (excluding external data updates).
  
* **`POST` for Modification/Creation (Unsafe & Non-Idempotent)**:
  - Creating a resource, such as uploading book vectors or registering profiles, uses `POST`.
  - `POST` requests create child resources, modify the database state, and are not idempotent (submitting twice creates two entities).

* **Comparison Table of Verbs used in BookFlow System**:

| HTTP Method | CRUD Operation | Resource Target | Idempotent? | Safe? |
| :--- | :--- | :--- | :--- | :--- |
| **`GET`** | Read | `/v1/books/search` | **Yes** | **Yes** |
| **`POST`** | Create | `/v1/books` | No | No |
| **`PUT`** | Update | `/v1/books/{id}` | **Yes** | No |
| **`DELETE`** | Delete | `/v1/books/{id}` | **Yes** | No |

---

## 3. Benefits of Stateless RESTful Design
1. **Scalability**: Since the server does not store session context, any incoming request can be routed to any active server node dynamically.
2. **Reliability**: Individual request failures do not leave the server in an inconsistent state, making recovery easier.
3. **Caching**: Because requests are self-contained and safe (`GET`), responses can be cached by proxies or CDNs, reducing database load and latency.
