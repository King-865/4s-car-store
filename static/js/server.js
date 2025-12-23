// server.js
const express = require("express");
const fs = require("fs");
const path = require("path");
const app = express();

app.use(express.json());
app.use(express.static("public")); // 静态文件目录

const MESSAGES_FILE = path.join(__dirname, "messages.json");

// 接收留言请求
app.post("/api/contact", (req, res) => {
    const newMessage = {
        name: req.body.name,
        email: req.body.email,
        message: req.body.message,
        date: new Date().toISOString()
    };

    // 读取旧数据
    fs.readFile(MESSAGES_FILE, "utf8", (err, data) => {
        let messages = [];
        if (!err && data) messages = JSON.parse(data);

        messages.push(newMessage);

        fs.writeFile(MESSAGES_FILE, JSON.stringify(messages, null, 2), err => {
            if (err) return res.status(500).json({ success: false, msg: "保存失败" });
            res.json({ success: true, msg: "留言已成功提交！" });
        });
    });
});

app.listen(3000, () => console.log("服务器运行在 http://localhost:3000"));
