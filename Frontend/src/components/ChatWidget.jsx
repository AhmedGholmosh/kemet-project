import { useState, useRef, useEffect } from "react";
import { motion, AnimatePresence } from "framer-motion";
import "./chatWidget.css";
import bot from "../assets/bot.svg";
import chatIcon from "../assets/chat-icon.svg";
import assistant from "../assets/assistant.png";

const CHATBOT_API = "http://localhost:8002/api/chat";

function ChatWidget() {
  const [welcome, setWelcome] = useState(false);
  const [chat, setChat] = useState(false);
  const [loading, setLoading] = useState(false);

  const [messages, setMessages] = useState([
    {
      type: "bot",
      text: "Hello! I'm your Kemet AI Assistant. How can I help you explore today? 🐪",
    },
  ]);

  const [input, setInput] = useState("");
  const messagesEndRef = useRef(null);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages]);

  const sendMessage = async () => {
    const trimmed = input.trim();
    if (!trimmed || loading) return;

    // 1. Push user message immediately
    const userMsg = { type: "user", text: trimmed };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");
    setLoading(true);

    try {
      // 2. Call the chatbot API
      const res = await fetch(CHATBOT_API, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: trimmed }),
      });

      if (!res.ok) throw new Error(`HTTP ${res.status}`);

      const data = await res.json();

      // 3. Push bot response
      setMessages((prev) => [
        ...prev,
        { type: "bot", text: data.response || "Sorry, I couldn't understand that." },
      ]);
    } catch (err) {
      console.error("Chatbot API error:", err);
      setMessages((prev) => [
        ...prev,
        {
          type: "bot",
          text: "Sorry, I'm having trouble connecting right now. Please try again in a moment! 🐪",
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  // Allow Enter key to send
  const handleKeyDown = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  return (
    <div className="chat-widget">
      {/* floating button */}
      {!welcome && !chat && (
        <div className="chat-toggle" onClick={() => setWelcome(true)}>
          <img src={chatIcon} alt="Chat" />
          <span>Chat with us</span>
        </div>
      )}

      {/* welcome */}
      <AnimatePresence>
        {welcome && (
          <motion.div
            className="chat-welcome"
            initial={{ y: 40, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            exit={{ y: 40, opacity: 0 }}
            transition={{ duration: 0.35 }}
          >
            <div className="welcome-close" onClick={() => setWelcome(false)}>
              —
            </div>

            <h1>Hello!</h1>

            <p>
              I'm your Kemet AI assistant,
              <br />
              ready to help you explore Egypt!
            </p>

            <button
              onClick={() => {
                setWelcome(false);
                setChat(true);
              }}
            >
              Let's chat
            </button>

            <img src={assistant} className="welcome-bot" alt="Assistant" />
          </motion.div>
        )}
      </AnimatePresence>

      {/* chat */}
      <AnimatePresence>
        {chat && (
          <motion.div
            className="chat-box"
            initial={{ y: 40, opacity: 0 }}
            animate={{ y: 0, opacity: 1 }}
            exit={{ y: 40, opacity: 0 }}
            transition={{ duration: 0.35 }}
          >
            {/* header */}
            <div className="chat-header">
              <div className="chat-user">
                <img src={bot} alt="Bot" />
                <div>
                  <div className="chat-title">Kemet AI Guide</div>
                  <div className="chat-online">
                    <span></span>
                    Online
                  </div>
                </div>
              </div>

              <div className="chat-actions">
                <span onClick={() => setChat(false)}>×</span>
              </div>
            </div>

            {/* messages */}
            <div className="chat-messages">
              {messages.map((msg, i) => (
                <div
                  key={i}
                  className={msg.type === "bot" ? "bot-msg" : "user-msg"}
                >
                  {msg.text}
                </div>
              ))}

              {/* loading indicator */}
              {loading && (
                <div className="bot-msg typing-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              )}

              <div ref={messagesEndRef}></div>
            </div>

            {/* input */}
            <div className="chat-input">
              <input
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="Ask about places, events, prices..."
                disabled={loading}
              />
              <button onClick={sendMessage} disabled={loading}>
                ➤
              </button>
            </div>
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}

export default ChatWidget;