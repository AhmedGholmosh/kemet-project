# 🌐 Frontend Integration Guide

This guide helps frontend developers connect clients (HTML5, React, Vue, mobile apps) to the **Journey Planner** backend services. 

Permissive CORS headers are automatically attached to all API JSON responses (`Access-Control-Allow-Origin: *`), supporting simple development integrations.

---

## 🔌 Connecting via JavaScript `Fetch API`

Here are clean, robust implementations for the two core engines using modern `async/await` syntax.

### 1. Generating a Travel Itinerary

```javascript
/**
 * Assemble a new travel itinerary.
 * @param {Object} journeyParams 
 */
async function assembleJourney(journeyParams) {
  const url = "http://127.0.0.1:8000/api/v1/journey/assemble/";
  
  try {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(journeyParams)
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      console.error("Assembly failed:", data.error, data.details);
      showValidationErrors(data.details);
      return null;
    }
    
    console.log("Itinerary generated successfully:", data);
    return data;
  } catch (error) {
    console.error("Network or parsing error occurred:", error);
    showNotification("Server connection failure. Please try again.");
    return null;
  }
}

// Example usage:
const sampleParams = {
  budget_journey: 1200.50,
  start_date: "2026-07-01",
  end_date: "2026-07-04",
  governorate_id: 1,
  interest_category_ids: [1, 2],
  places_per_day: 3
};

assembleJourney(sampleParams);
```

---

### 2. Loading Sorted Place Recommendations

```javascript
/**
 * Retrieve personalized place recommendations.
 * @param {number} userId 
 * @param {number} governorateId 
 */
async function fetchRecommendations(userId, governorateId) {
  const url = "http://127.0.0.1:8000/api/v1/recommendations/";
  
  try {
    const response = await fetch(url, {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({
        user_id: userId,
        governorate_id: governorateId
      })
    });
    
    const data = await response.json();
    
    if (!response.ok) {
      console.error("Recommendation retrieval failed:", data.error, data.details);
      return null;
    }
    
    console.log("Recommendations:", data.recommendations);
    return data.recommendations;
  } catch (error) {
    console.error("Connection failure:", error);
    return null;
  }
}

// Example usage:
fetchRecommendations(4, 1);
```

---

## 🎨 Interactive Client Tester (`ui_test.html`)

A complete, single-file interactive testing interface is located at the root of the project: [ui_test.html](file:///m:/kemett/journey-planner/ui_test.html).

This client dashboard allows you to:
1.  **Select Governorates and Interest Categories** dynamically retrieved from lookup endpoints.
2.  **Input budget constraints, travel dates, and daily slots**.
3.  **Submit parameters** to visually render the multi-day route roadmap.
4.  **Display warnings** (shortages, time conflicts) directly on the screen.
5.  **Examine raw API payloads** inside a dedicated JSON inspector card.

### How to use `ui_test.html`:
1.  Launch your backend server (e.g. `python manage.py runserver 8000`).
2.  Open [ui_test.html](file:///m:/kemett/journey-planner/ui_test.html) directly in any web browser.
3.  Fill in the form fields, configure your parameters, and press **"Assemble Journey"** or **"Get Recommendations"** to see live calculations.

---

## 🛡️ Best Practices & Error Handling

*   **Handle 400 Bad Request Errors**: When validation fails, the API returns a `details` object mapping input fields to lists of errors. Highlight corresponding form fields on the frontend with these error messages.
*   **Show Warnings**: Check the root `warnings` list in the `ItineraryResponse`. If warnings are present, display a subtle notification warning the user of potential time overlaps or place shortages.
*   **Loading State**: Itinerary assembly runs intensive route-compilation and geo-calculations. Provide a visual loading spinner while awaiting the POST response to ensure a smooth user experience.
