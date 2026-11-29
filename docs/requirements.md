# Apollo Engineering Coding Exercise — Requirements

## Problem Statement

Build a simple web service that provides CRUD-style API access to data stored in a database system. Any programming language or database system may be used.

## 1. Database: `Vehicle` Table

A vehicle is uniquely identified by its **VIN** (Vehicle Identification Number).

| Attribute | Type |
|---|---|
| VIN | string — **unique, case-insensitive** |
| manufacturer name | string |
| description | string |
| horse power | integer |
| model name | string |
| model year | integer |
| purchase price | decimal |
| fuel type | string |

## 2. API Endpoints

| Method | URI | Response Status | Request Entity | Response Entity | Side Effects |
|---|---|---|---|---|---|
| `GET` | `/vehicle` | `200 OK` | — | JSON representation of all records in the `Vehicle` table | — |
| `POST` | `/vehicle` | `201 Created` | JSON representation of a unique vehicle | JSON representation of the new vehicle, including its unique identifier | System assigns a unique identifier and inserts a record into the `Vehicle` table |
| `GET` | `/vehicle/{vin}` | `200 OK` | — | JSON representation of the identified vehicle | — |
| `PUT` | `/vehicle/{vin}` | `200 OK` | JSON representation of an existing vehicle | JSON representation of the updated vehicle | System updates the corresponding record in the `Vehicle` table |
| `DELETE` | `/vehicle/{vin}` | `204 No Content` | — | No response body | System deletes the corresponding record from the `Vehicle` table |

> Note: the original PDF lists "JSON-formatted representation of vehicles / of a unique vehicle" as the request entity for the two `GET` endpoints, and its `DELETE` row has columns shifted. The table above reflects the evident intent.

## 3. Error Handling

| Condition | Status | Response Body |
|---|---|---|
| Request entity **cannot be parsed** as a JSON representation of a Vehicle | `400 Bad Request` | JSON-formatted error representation |
| Request entity parses, but is **invalid** (null or malformed attributes, or other validation failures) | `422 Unprocessable Entity` | JSON-formatted representation of the encountered errors |

## 4. Build

- Project must be buildable from the **Unix command line**.
- Must not depend on Eclipse or any other IDE to build.

## 5. Testing

- Implement whatever **unit and component tests** are useful to ensure quality.
- Tests must run via a command-line tool (Maven, SBT, Gradle, PyTest, or similar) easily installable with Homebrew or a similar package manager.
- **Do not** use GUI-based testing tools.

## 6. Documentation

- Provide a **README** and/or other documentation for teammates who may maintain or extend the service.

## Time Expectation

- Generally 3–4 hours; more time is allowed.
- If unfinished after a few hours, submit what's done.

## Submission

1. Push the code to a **public GitHub repository**. Email attachments and file-sharing links are not accepted.
2. The application must be **runnable on localhost**. Deploying to a public cloud (AWS, Heroku, etc.) is optional.

> "Please follow all of the above instructions and send code that you are proud to show us!"
