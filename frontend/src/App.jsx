import { useState } from "react";
import "./App.css";
function App() {
  // Store what the user types
  const [input, setInput] = useState("");

  // Store the conversation
  const [messages, setMessages] = useState([]);

  const [loading, setLoading] = useState(false);

// Connect to the AI recommendation backend
async function getResponse(text) {
  try {
    const params = new URLSearchParams({
      query: text,
      top_n: "5"
    });

    const response = await fetch(
      `http://localhost:8000/recommendations/ai-search?${params}`
    );

    if (!response.ok) {
      throw new Error("Backend request failed");
    }

    const data = await response.json();

    // Get the recommended movies
    const recommendations = data.recommendations;

    // Create the chatbot response
    let result = "Based on your preferences, here are my recommendations:\n\n";

    recommendations.forEach((movie, index) => {
      result += `${index + 1}. ${movie.title}\n`;

      result += `Genres: ${movie.genres.replaceAll("|", ", ")}\n`;

      result += `Why I recommend it: ${movie.explanation}\n\n`;
    });

    return result;

  } catch (error) {
    console.error(error);
    return "Unable to connect to CineMatch. Please try again.";
  }
}
  /*// Movie recommendations
  function getResponse(text) {
    const question = text.toLowerCase();

    if (question.includes("interstellar")) {
      return "If you liked Interstellar, I recommend:\n\n" +
        "1. The Martian - A story about surviving on Mars.\n" +
        "2. Gravity - A thrilling space survival movie.";
    }

    if (question.includes("funny") || question.includes("comedy")) {
      return "Here are some fun, family-friendly movies:\n\n" +
        "1. Paddington 2\n" +
        "2. The LEGO Movie\n" +
        "3. The Mitchells vs. the Machines";
    }

    if (question.includes("mystery")) {
      return "Here are some mystery movies with surprising twists:\n\n" +
        "1. Knives Out\n" +
        "2. Shutter Island\n" +
        "3. The Prestige";
    }

    return "Tell me more about the kind of movie you're looking for!";
    
  }
  */

  // Send a message
  async function sendMessage() {

    // Prevent empty messages
    if (input.trim() === "" || loading) {
      return;
    }

    // Create the user's message
    const userMessage = {
      sender: "user",
      text: input
    };

    // Display the user's message
    setMessages(previous => [...previous, userMessage]);

    // Clear the input box
    const query = input;
    setInput("");
    setLoading(true);

    const botResponse = await getResponse(query);
    // Create the chatbot's response
    const botMessage = {
      sender: "bot",
      text: botResponse
    };

    // Add both messages to the conversation
    setMessages(previous => [...previous, botMessage]);
    setLoading(false);
  }
  // Clear the conversation and start a new chat
  function newChat() {
    setMessages([]);
    setInput("");
  }

  return (
    <div className="container">
      {/* Website header */}
      <header>
        <p className="subtitle">YOUR AI MOVIE ASSISTANT</p>
        <div className='header-row'>
          <h1> 🎬 CineMatch</h1>
          <button className="new-chat" onClick={newChat}>
            + New Chat
          </button>
        </div>
        <p>Discover your next favorite movie through conversation.</p>
      </header>

      {/* Chatbot window */}
      <div className="chat-container">

        <div className="chat-box">
          {messages.length === 0 ? (
          <div className="welcome">
            <div className="popcorn">🍿</div>
            <h2>What are you in the mood to watch?</h2>
            <p>Describe the kind of movie you're looking for.</p>
          </div>
          ) : (
  <>
            {messages.map((message, index) => (
            <div
              key={index}
              className={"message " + message.sender}
            >
              <strong>
                {message.sender === "user" ? "You" : "CineMatch"}
              </strong>

              <p>{message.text}</p>
            </div>
          ))}

    {loading && (
      <div className="message bot">
        <strong>CineMatch</strong>
        <p>Thinking of the perfect movies for you... 🍿</p>
      </div>
    )}
  </>
)}
        </div>

        {/* User input */}
        <div className="input-area">
          <textarea placeholder="Ask CineMatch anything about movies..." 
            value={input}
            onChange={(event) => setInput(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                sendMessage();
              }
            }}
          />

          <button onClick={sendMessage}>
          Send ↑</button>
        </div>

      </div>

    </div>
  );
}

export default App;
