const electron = require("electron");
let { PythonShell } = require("python-shell");
const path = require("path");
const fs = require("fs");
const { desktopCapturer } = require("electron");
const powerMonitor = electron.remote.powerMonitor;
const { Pool } = require("pg");
const axios = require("axios");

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

let loop_is_stopped = true;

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
    logMessage("Connected to PostgreSQL Server!");
  })
  .catch((err) => {
    logMessage("PostgreSQL connection error", err.message);
  });

var e_id = sessionStorage.getItem("e_id");
var e_name = sessionStorage.getItem("e_name");
var o_id = sessionStorage.getItem("o_id");

logMessage(`Loaded session for employee ${e_name || "unknown"} (${e_id || "-"}), org ${o_id || "-"}`);

function getTimeStamp() {
  var today = new Date();
  var date =
    today.getFullYear() + "-" + (today.getMonth() + 1) + "-" + today.getDate();
  var time =
    today.getHours() + ":" + today.getMinutes() + ":" + today.getSeconds();
  var dateTime = date + " " + time;

  return dateTime;
}

function getDateOnly() {
  var today = new Date();
  var date =
    today.getFullYear() + "-" + (today.getMonth() + 1) + "-" + today.getDate();
  return date;
}

function pushPowerLogsToDB(pm_status, pm_log_ts, e_id_id, o_id_id) {
  var sql =
    'INSERT INTO "PowerMonitoring" (pm_status, pm_log_ts, e_id_id, o_id_id) VALUES ($1, $2, $3, $4)';
  pool
    .query(sql, [pm_status, pm_log_ts, e_id_id, o_id_id])
    .then((result) => {
      logMessage(`PowerMonitoring insert rows=${result.rowCount}`);
    })
    .catch((err) => {
      logMessage("Failed to insert PowerMonitoring record", err.message);
    });
}

function fullscreenScreenshot(callback, imageFormat) {
  var _this = this;
  this.callback = callback;
  imageFormat = imageFormat || "image/jpeg";

  this.handleStream = (stream) => {
    // Create hidden video tag
    var video = document.createElement("video");
    video.style.cssText = "position:absolute;top:-10000px;left:-10000px;";

    // Event connected to stream
    video.onloadedmetadata = function () {
      // Set video ORIGINAL height (screenshot)
      video.style.height = this.videoHeight + "px"; // videoHeight
      video.style.width = this.videoWidth + "px"; // videoWidth

      video.play();

      // Create canvas
      var canvas = document.createElement("canvas");
      canvas.width = this.videoWidth;
      canvas.height = this.videoHeight;
      var ctx = canvas.getContext("2d");
      // Draw video on canvas
      ctx.drawImage(video, 0, 0, canvas.width, canvas.height);

      if (_this.callback) {
        // Save screenshot to base64
        _this.callback(canvas.toDataURL(imageFormat));
      } else {
        logMessage("Screenshot callback is missing");
      }

      // Remove hidden video tag
      video.remove();
      try {
        // Destroy connect to stream
        stream.getTracks()[0].stop();
      } catch (e) {}
    };

    video.srcObject = stream;
    document.body.appendChild(video);
  };

  this.handleError = function (e) {
    logMessage("Screen capture error", e);
  };

  desktopCapturer.getSources(
    { types: ["window", "screen"] },
    (_ignore, sources) => {
      for (const source of sources) {
        // Filter: main screen
        if (
          source.name === "Entire screen" ||
          source.name === "Screen 1" ||
          source.name === "Screen 2"
        ) {
          navigator.mediaDevices
            .getUserMedia({
              audio: false,
              video: {
                mandatory: {
                  chromeMediaSource: "desktop",
                  chromeMediaSourceId: source.id,
                  minWidth: 1280,
                  maxWidth: 1280,
                  minHeight: 720,
                  maxHeight: 720,
                },
              },
            })
            .then((stream) => {
              handleStream(stream);
            })
            .catch((e) => {
              handleError(e);
            });
          return;
        }
      }
    }
  );
}

function pushStartAttendanceLogsToDB(
  a_ip_address,
  a_time_zone,
  a_lat,
  a_long,
  e_id_id,
  o_id_id
) {
  var current_ts = Math.round(new Date().getTime() / 1000);
  var sql =
    'INSERT INTO "AttendanceLogs" (a_date, a_time, a_status, a_ip_address, a_time_zone, a_lat, a_long, e_id_id, o_id_id) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)';
  pool
    .query(sql, [
      getDateOnly(),
      current_ts,
      "1",
      a_ip_address,
      a_time_zone,
      a_lat,
      a_long,
      e_id_id,
      o_id_id,
    ])
    .then((result) => {
      logMessage(`Attendance start recorded rows=${result.rowCount}`);
    })
    .catch((err) => {
      logMessage("Failed to insert attendance start record", err.message);
    });
}

function pushStopAttendanceLogsToDB(
  a_ip_address,
  a_time_zone,
  a_lat,
  a_long,
  e_id_id,
  o_id_id
) {
  var current_ts = Math.round(new Date().getTime() / 1000);
  var sql =
    'INSERT INTO "AttendanceLogs" (a_date, a_time, a_status, a_ip_address, a_time_zone, a_lat, a_long, e_id_id, o_id_id) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)';
  pool
    .query(sql, [
      getDateOnly(),
      current_ts,
      "0",
      a_ip_address,
      a_time_zone,
      a_lat,
      a_long,
      e_id_id,
      o_id_id,
    ])
    .then((result) => {
      logMessage(`Attendance stop recorded rows=${result.rowCount}`);
    })
    .catch((err) => {
      logMessage("Failed to insert attendance stop record", err.message);
    });
}

function loginMarkAttendance() {
  axios
    .get("http://ip-api.com/json/")
    .then(function (response) {
      logMessage("Login attendance IP lookup response", response.data);
      pushStartAttendanceLogsToDB(
        response.data.query,
        response.data.timezone,
        response.data.lat,
        response.data.lon,
        e_id,
        o_id
      );
    })
    .catch(function (error) {
      logMessage("Login attendance lookup failed", error.message || error);
    })
    .then(function () {
      // always executed
    });
}

function logoutMarkAttendance() {
  axios
    .get("http://ip-api.com/json/")
    .then(function (response) {
      logMessage("Logout attendance IP lookup response", response.data);
      pushStopAttendanceLogsToDB(
        response.data.query,
        response.data.timezone,
        response.data.lat,
        response.data.lon,
        e_id,
        o_id
      );
    })
    .catch(function (error) {
      logMessage("Logout attendance lookup failed", error.message || error);
    })
    .then(function () {
      // always executed
    });
}

function monitoringApp(flag) {
  var JSONObj = { e_id: e_id, o_id: o_id, flag: flag };
  const myJSON = JSON.stringify(JSONObj);
  var options = {
    scriptPath: path.join(__dirname, "/../engine/"),
    args: [myJSON],
  };

  logMessage(`Monitoring flag value ${flag}`);

  var python_process;

  if (flag === "1") {
    loop_is_stopped = true;
    logMessage("Monitoring started");

    document.getElementById("start").style.visibility = "hidden";
    document.getElementById("stop").style.visibility = "visible";
    document.getElementById("animationStart").style.visibility = "visible";


    loginMarkAttendance();

    global.pyshell = new PythonShell("initApp.py", options);

    const runAsync = () => {
      if (loop_is_stopped) {
        logMessage("Async loop scheduled for screenshots");
        fullscreenScreenshot(function (base64data) {
          var sql =
            'INSERT INTO "ScreenShotsMonitoring" (ssm_img, ssm_log_ts, e_id_id, o_id_id) VALUES ($1, $2, $3, $4)';
          pool
            .query(sql, [base64data, getTimeStamp(), e_id, o_id])
            .then((result) => {
              logMessage("Screenshot stored successfully");
              logMessage(`Number of ScreenshotMonitoring inserts: ${result.rowCount}`);
            })
            .catch((err) => {
              logMessage("Failed to insert ScreenShotsMonitoring record", err.message);
            });
        }, "image/png");

        setTimeout(() => {
          if (loop_is_stopped) {
            let v = runAsync();
            logMessage("Monitoring async loop return value", v);
          }
        }, 10000);

        return "async function return true";
      } else {
        logMessage("Monitoring async loop return value", "false");
        return "async function return false";
      }
    };

    logMessage("return: ", runAsync());

    powerMonitor.on("suspend", () => {
      logMessage("System suspend detected");
      pushPowerLogsToDB("0", getTimeStamp(), e_id, o_id);
    });

    powerMonitor.on("resume", () => {
      logMessage("System resume detected");
      pushPowerLogsToDB("1", getTimeStamp(), e_id, o_id);
    });

    powerMonitor.on("on-ac", () => {
      logMessage("System switched to AC power");
      pushPowerLogsToDB("2", getTimeStamp(), e_id, o_id);
    });

    powerMonitor.on("on-battery", () => {
      logMessage("System switched to battery power");
      pushPowerLogsToDB("3", getTimeStamp(), e_id, o_id);
    });

    powerMonitor.on("shutdown", () => {
      logMessage("System shutdown event detected");
      pushPowerLogsToDB("4", getTimeStamp(), e_id, o_id);
    });

    powerMonitor.on("lock-screen", () => {
      logMessage("System lock event detected");
      pushPowerLogsToDB("5", getTimeStamp(), e_id, o_id);
    });

    powerMonitor.on("unlock-screen", () => {
      logMessage("System unlock event detected");
      pushPowerLogsToDB("6", getTimeStamp(), e_id, o_id);
    });
  } else {
    logMessage("Monitoring stop requested");

    loop_is_stopped = false;

    document.getElementById("start").style.visibility = "visible";
    document.getElementById("stop").style.visibility = "hidden";
    document.getElementById("animationStart").style.visibility = "hidden";

    powerMonitor.removeAllListeners("suspend");
    powerMonitor.removeAllListeners("resume");
    powerMonitor.removeAllListeners("on-ac");
    powerMonitor.removeAllListeners("on-battery");
    powerMonitor.removeAllListeners("shutdown");
    powerMonitor.removeAllListeners("lock-screen");
    powerMonitor.removeAllListeners("unlock-screen");

    logoutMarkAttendance();

    pyshell.end(function (err) {
      if (err) {
        logMessage("Python shell ended with error", err.message || err);
      } else {
        logMessage("Python shell ended cleanly");
      }
    });

    python_process = pyshell.childProcess;
    python_process.kill("SIGINT");

    let destroyPyshell = new PythonShell("destroyApp.py", options);

    destroyPyshell.end(function (err) {
      if (err) {
        logMessage("Destroy python shell ended with error", err.message || err);
      } else {
        logMessage("Destroy python shell ended cleanly");
      }
    });
  }
}
