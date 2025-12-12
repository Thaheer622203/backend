app.post("/login", (req, res) => {
    const { email, password } = req.body;

    const sql = "SELECT * FROM users WHERE email = ? AND password = ?";
    db.query(sql, [email, password], (err, result) => {
        if (err) return res.send({status:"error"});
        if (result.length > 0) {
            res.send({ status:"success", message:"Login successful" });
        } else {
            res.send({ status:"fail", message:"Invalid email or password" });
        }
    });
});
