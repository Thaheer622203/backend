app.get("/get-registrations", (req, res) => {
    db.query("SELECT * FROM registrations", (err, result) => {
        if (err) return res.send({status:"error"});
        res.send(result);
    });
});
