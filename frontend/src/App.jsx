import "./App.css";
function App() {
  return (
    <div className="container">

      {/* Website header */}
      <header>
        <p className="subtitle">YOUR AI MOVIE ASSISTANT</p>
        <h1>CineMatch</h1>
        <p>Discover your next favorite movie through conversation.</p>
      </header>

      {/* Chatbot window */}
      <div className="chat-container">

        <div className="chat-box">
          <div className="welcome">
            <div className="popcorn">🍿</div>
            <h2>What are you in the mood to watch?</h2>
            <p>Describe the kind of movie you're looking for.</p>
          </div>
        </div>

        {/* User input */}
        <div className="input-area">
          <textarea placeholder="Ask CineMatch anything about movies..." />
          <button>Send ↑</button>
        </div>

      </div>

    </div>
  );
}

export default App;
