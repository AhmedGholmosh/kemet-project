# 📘 API Reference

This reference documents the 4 endpoints exposed by the **Journey Planner** web service API under the base path `/api/v1/`.

All requests and responses use the `application/json` content type. Permissive CORS headers are automatically appended to support frontend web integrations (`Access-Control-Allow-Origin: *`).

---

## 🧭 Endpoint Summary

| Endpoint | Method | Authentication | Description |
| :--- | :--- | :--- | :--- |
| [`/api/v1/journey/assemble/`](#1-post-apiv1journeyassemble) | `POST` | None | Generate a multi-day itinerary. |
| [`/api/v1/recommendations/`](#2-post-apiv1recommendations) | `POST` | None | Get sorted interest-based place recommendations. |
| [`/api/v1/governorates/`](#3-get-apiv1governorates) | `GET` | None | Retrieve a list of all Governorates. |
| [`/api/v1/categories/`](#4-get-apiv1categories) | `GET` | None | Retrieve a list of all interest categories. |

---

## 1. `POST /api/v1/journey/assemble/`

Generates a customized, multi-day, cost-optimized, and time-bound travel itinerary for a target Governorate based on user constraints.

### Request Payload

| Field | Type | Required | Description / Constraints |
| :--- | :--- | :--- | :--- |
| `budget_journey` | `number` / `string` | **Yes** | Total travel budget. Must be greater than zero. |
| `start_date` | `string` | **Yes** | Start date of the journey in `YYYY-MM-DD` ISO format. |
| `end_date` | `string` | **Yes** | End date of the journey in `YYYY-MM-DD` ISO format. Must be $\ge$ `start_date`. Total days must be between 1 and 7 days. |
| `governorate_id` | `integer` | **Yes** | ID of the target Governorate. Must exist in the database. |
| `interest_category_ids` | `array[integer]` | **Yes** | List of between 1 and 3 Category IDs representing user interests. Must exist in the database. |
| `places_per_day` | `integer` | **Yes** | Maximum number of locations to visit each day. Must be $> 0$. |

#### Example Request
```json
{
  "budget_journey": 1500.00,
  "start_date": "2026-06-01",
  "end_date": "2026-06-03",
  "governorate_id": 1,
  "interest_category_ids": [2, 3],
  "places_per_day": 3
}
```

### Success Response (`200 OK`)

Returns a detailed compiled itinerary, broken down into sequential days.

#### Example Response
```json
{
  "request": {
    "budget_journey": "1500.00",
    "start_date": "2026-06-01",
    "end_date": "2026-06-03",
    "governorate_id": 1,
    "interest_category_ids": [2, 3],
    "places_per_day": 3
  },
  "total_days": 3,
  "total_places_visited": 5,
  "total_ticket_cost": "240.00",
  "remaining_budget": "1260.00",
  "days": [
    {
      "day_number": 1,
      "date": "2026-06-01",
      "places": [
        {
          "place_id": 12,
          "name": "Karnak Temple",
          "latitude": "25.7188",
          "longitude": "32.6573",
          "ticket_price": "100.00",
          "visit_duration_hours": "2.00",
          "arrival_time": "09:00:00",
          "departure_time": "11:00:00"
        },
        {
          "place_id": 14,
          "name": "Luxor Temple",
          "latitude": "25.6994",
          "longitude": "32.6392",
          "ticket_price": "80.00",
          "visit_duration_hours": "1.50",
          "arrival_time": "11:30:00",
          "departure_time": "13:00:00"
        }
      ],
      "daily_cost": "180.00",
      "daily_distance_km": "3.25"
    },
    {
      "day_number": 2,
      "date": "2026-06-02",
      "places": [
        {
          "place_id": 15,
          "name": "Valley of the Kings",
          "latitude": "25.7402",
          "longitude": "32.6014",
          "ticket_price": "60.00",
          "visit_duration_hours": "3.00",
          "arrival_time": "09:00:00",
          "departure_time": "12:00:00"
        }
      ],
      "daily_cost": "60.00",
      "daily_distance_km": "0.00"
    },
    {
      "day_number": 3,
      "date": "2026-06-03",
      "places": [],
      "daily_cost": "0.00",
      "daily_distance_km": "0.00"
    }
  ]
}
```

---

## 2. `POST /api/v1/recommendations/`

Renders a ranked list of recommended places within a given governorate for a specific user. Places are scored against the user's stored categories and budget preferences.

### Request Payload

| Field | Type | Required | Description / Constraints |
| :--- | :--- | :--- | :--- |
| `user_id` | `integer` | **Yes** | ID of the User. Must be a positive integer and exist in the database. User must have stored interests. |
| `governorate_id` | `integer` | **Yes** | ID of the Governorate. Must be a positive integer and exist in the database. |

#### Example Request
```json
{
  "user_id": 4,
  "governorate_id": 1
}
```

### Success Response (`200 OK`)

#### Example Response
```json
{
  "user_id": 4,
  "governorate_id": 1,
  "recommendations": [
    {
      "place_id": 12,
      "name": "Karnak Temple",
      "category_name": "Pharaonic",
      "ticket_price": "100.00",
      "score": "0.93",
      "explanation": {
        "category_match": true,
        "budget_match": true,
        "score_breakdown": {
          "category_score": "0.50",
          "budget_score": "0.25",
          "hours_score": "0.10",
          "duration_score": "0.08"
        }
      }
    },
    {
      "place_id": 18,
      "name": "Mummification Museum",
      "category_name": "Museums",
      "ticket_price": "40.00",
      "score": "0.68",
      "explanation": {
        "category_match": false,
        "budget_match": true,
        "score_breakdown": {
          "category_score": "0.20",
          "budget_score": "0.25",
          "hours_score": "0.15",
          "duration_score": "0.08"
        }
      }
    }
  ]
}
```

---

## 3. `GET /api/v1/governorates/`

Retrieves all available Governorates in Egypt, ordered alphabetically by name.

### Request Parameters
This endpoint does not accept query parameters or request body payloads.

### Success Response (`200 OK`)

#### Example Response
```json
{
  "governorates": [
    {
      "governorate_id": 3,
      "name": "Aswan"
    },
    {
      "governorate_id": 2,
      "name": "Cairo"
    },
    {
      "governorate_id": 1,
      "name": "Luxor"
    }
  ]
}
```

---

## 4. `GET /api/v1/categories/`

Retrieves all available interest/place categories ordered alphabetically by name.

### Request Parameters
This endpoint does not accept query parameters or request body payloads.

### Success Response (`200 OK`)

#### Example Response
```json
{
  "categories": [
    {
      "category_id": 4,
      "name": "Coptic"
    },
    {
      "category_id": 3,
      "name": "Islamic"
    },
    {
      "category_id": 1,
      "name": "Museums"
    },
    {
      "category_id": 2,
      "name": "Pharaonic"
    }
  ]
}
```

---

## ❌ Common Error Responses

If a request fails validation or contains incorrect inputs, the API responds with a structured error JSON detailing the problem.

### 400 Bad Request (Validation Failure)
Returned when request parameters fail validation logic, such as a missing field, invalid data type, or database existence failure.

```json
{
  "error": "Journey request validation failed",
  "details": {
    "budget_journey": [
      "Must be greater than zero."
    ],
    "governorate_id": [
      "Governorate with id 999 does not exist."
    ]
  }
}
```

### 400 Bad Request (Malformed JSON)
Returned when the server is unable to parse the JSON request body.

```json
{
  "error": "Malformed JSON payload"
}
```

### 405 Method Not Allowed
Returned when accessing an endpoint with an unsupported HTTP method (e.g. `GET` on `/api/v1/journey/assemble/`).

```json
{
  "error": "Method Not Allowed"
}
```
