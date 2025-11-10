const { Pool } = require("pg");
const fs = require("fs");
const path = require("path");

const logDir = path.join(__dirname, "..", "logs");
if (!fs.existsSync(logDir)) {
  fs.mkdirSync(logDir, { recursive: true });
}
const logFilePath = path.join(logDir, "monitoring.log");

function logMessage(message, error = null) {
  const entry = `[${new Date().toISOString()}] ${message}${error ? ` | ${error}` : ""}\n`;
  fs.appendFile(logFilePath, entry, (err) => {
    if (err) {
      console.error("Failed to write log:", err);
    }
  });
  if (error) {
    console.error(message, error);
  } else {
    console.log(message);
  }
}

const pool = new Pool({
  host: "localhost",
  user: "postgres",
  password: "stali",
  database: "remote_monitoring",
  port: 5432,
});

pool
  .connect()
  .then((client) => {
    client.release();
    logMessage("Login screen connected to PostgreSQL");
  })
  .catch((err) => {
    logMessage("Login screen PostgreSQL connection error", err.message);
  });

function getLogin() {
  var emailValue = document.getElementById("e_email").value;

  var pwdValue = document.getElementById("e_password").value;

  if (emailValue && pwdValue) {
    logMessage(`Login attempt for ${emailValue}`);
    pool
      .query(
        "SELECT id, e_name, o_id_id FROM employee WHERE e_email = $1 AND e_password = $2",
        [emailValue, pwdValue]
      )
      .then((result) => {
        if (result.rows.length > 0) {
          const user = result.rows[0];
          logMessage(`Login success for employee ${user.e_name} (${user.id})`);
          sessionStorage.setItem("e_name", user.e_name);
          sessionStorage.setItem("e_id", user.id);
          sessionStorage.setItem("o_id", user.o_id_id);
          window.location.href = "app.html";
        } else {
          logMessage(`Login failed: invalid credentials for ${emailValue}`);
          Swal.fire({
            icon: "error",
            title: "Error",
            text: "Invalid Login",
          });
        }
      })
      .catch((err) => {
        logMessage("Login query failed", err.message);
        Swal.fire({
          icon: "error",
          title: "Error",
          text: "Unable to process login. Please check the connection.",
        });
      });
  }
  else
  {
    Swal.fire({
      icon: "error",
      title: "Error",
      text: "Enter Email and Password!",
    });
  }
}
