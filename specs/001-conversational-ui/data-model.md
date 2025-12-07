# Data Model for Conversational Order Assistant Frontend UI

## UI State
Represents the current state of the user interface.
-   `activePage`: String (e.g., "home", "customerChat", "adminChat") - The currently displayed page.
-   `loadingIndicators`: Boolean - True if a loading state should be displayed.
-   `errorMessage`: String (nullable) - Current error message to display.
-   `userRole`: String (e.g., "customer", "admin", "unselected") - The role selected by the user.

## Chat Message
Represents an individual message in the chat interface.
-   `id`: String - Unique identifier for the message.
-   `sender`: String (e.g., "User", "Agent") - Who sent the message.
-   `content`: String - The text content of the message.
-   `timestamp`: Date/String (ISO 8601) - When the message was sent.

## Conversation History
A collection of Chat Messages for a particular user or admin session.
-   `conversationId`: String - Unique identifier for the conversation.
-   `messages`: Array<ChatMessage> - Ordered list of messages in the conversation.
-   `userId` (nullable): String - ID of the associated user if authenticated.
-   `lastAccessed`: Date/String (ISO 8601) - Timestamp of last access, for resuming conversations.

## Product Display Data
Structured data representing product information received from the agent, formatted for UI presentation.
-   `productId`: String - Unique identifier for the product.
-   `name`: String - Product name.
-   `availability`: String (e.g., "In Stock", "Out of Stock", "Low Stock") - Current stock status.
-   `location`: String (e.g., "Aisle 5", "Dairy Section", "Warehouse 3") - Where the product is found.
-   `details`: Object (e.g., `{ price: "$5.99", size: "1 Gallon", brand: "SuperMilk" }`) - Additional product attributes.
