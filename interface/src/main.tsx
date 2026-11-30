import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import App from "./App";
import {WritePolicyProvider} from "./lib/write-policy";
import "./styles.css";
import "./assurance-layout.css";
import "./studio.css";

const studio = new URLSearchParams(window.location.search).get("ui") === "studio";
if (studio) document.querySelector<HTMLLinkElement>('link[rel="icon"]')?.setAttribute("href", "/governed-flow.svg");

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <WritePolicyProvider><App studio={studio} /></WritePolicyProvider>
  </StrictMode>,
);
