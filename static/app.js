// Grab the elements we need from the page
const messages = document.getElementById("messages");
const chatForm = document.getElementById("chat-form");
const messageInput = document.getElementById("message-input");
const newChatButton = document.getElementById("new-chat-button");

// Show a welcome text when the chat is empty
function showEmptyState() {
  messages.innerHTML = '<div class="empty-state">How can I help you today?</div>';
}

// Add one message bubble to the chat history
// sender is either "user" or "bot"
function addMessage(text, sender) {
  // Remove the welcome text the first time a message is added
  const emptyState = messages.querySelector(".empty-state");
  if (emptyState) {
    emptyState.remove();
  }

  const bubble = document.createElement("div");
  bubble.className = "message " + sender;
  bubble.textContent = text;
  messages.appendChild(bubble);

  // Scroll down so the newest message is visible
  messages.scrollTop = messages.scrollHeight;
}

// Send the message when the form is submitted (paper plane button)
chatForm.addEventListener("submit", function (event) {
  event.preventDefault(); // stop the page from reloading

  const text = messageInput.value.trim();
  if (text === "") {
    return;
  }

  addMessage(text, "user");
  messageInput.value = "";

  // There is no real bot yet, so we just echo the message back
  addMessage("You said: " + text, "bot");
});

// Pressing Enter sends the message, Shift + Enter adds a new line
messageInput.addEventListener("keydown", function (event) {
  if (event.key === "Enter" && !event.shiftKey) {
    event.preventDefault();
    chatForm.requestSubmit();
  }
});

// "New chat" clears the chat history
newChatButton.addEventListener("click", function () {
  showEmptyState();
  messageInput.focus();
});

// Start with an empty chat
showEmptyState();
