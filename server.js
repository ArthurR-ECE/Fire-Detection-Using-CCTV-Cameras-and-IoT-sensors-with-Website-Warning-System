const express = require("express");
const http = require("http");
const port = 8080;
const WebSocket = require("ws");
const server = http.createServer(express);
const mysql = require("mysql");

const db = mysql.createConnection({
  host: "localhost",
  user: "root",
  password: "",
  database: "fds",
});

db.connect((err) => {
  if (err) throw err;
  console.log("Connected to database");
});

const wss = new WebSocket.Server({ server });

wss.on("connection", function connection(ws) {
  ws.on("alert", function alert(data) {
    wss.clients.forEach(function each(client) {
      if (client !== ws && client.readyState === WebSocket.OPEN) {
        client.send(data);
      }
    });
  });

  setInterval(() => {
    db.query(
      "SELECT * FROM fdsvalues ORDER BY id DESC LIMIT 1",
      (err, results) => {
        if (err) throw err;

        ws.send(JSON.stringify(results[0]));
      }
    );
  }, 1000);
});

server.listen(port, function () {
  console.log(
    `Server is listening on ${port}, running on http://localhost:${port}`
  );
});
