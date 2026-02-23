/**
 * main.js — Entry point for the sample Electron app.
 *
 * This is a minimal Electron app used to demonstrate electron-automation-library.
 * It renders a simple HTML page in a BrowserWindow.
 *
 * The key requirement for automation to work is that the app is launched
 * with `--remote-debugging-port=<port>` which electron-automation handles
 * automatically. You should NOT hard-code it here.
 */

const { app, BrowserWindow } = require("electron");
const path = require("path");

let mainWindow;

function createWindow() {
  mainWindow = new BrowserWindow({
    width: 1024,
    height: 768,
    title: "Electron Demo App",
    webPreferences: {
      // In production apps you would use contextIsolation: true and
      // a preload script. For this demo we keep it simple.
      nodeIntegration: false,
      contextIsolation: true,
    },
  });

  mainWindow.loadFile(path.join(__dirname, "index.html"));

  mainWindow.on("closed", () => {
    mainWindow = null;
  });
}

app.whenReady().then(() => {
  createWindow();

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on("window-all-closed", () => {
  if (process.platform !== "darwin") {
    app.quit();
  }
});
