const express = require("express");
const cors = require("cors");

const app = express();
app.use(cors());
app.use(express.json());

app.post("/chat", async (req, res) => {
  const userMessage = req.body.message;

  // 🔴 TEMP fake AI response
  const reply = "AI says: " + userMessage;

  res.json({ reply });
});

app.listen(5000, () => {
  console.log("Server running on http://localhost:5000");
});