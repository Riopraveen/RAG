import React, { useState, useEffect } from "react";
import Sidebar from "./components/Sidebar";
import ChatPage from "./pages/ChatPage";
import { syncLocalFiles } from "./services/api";

const PAGES = {
  chat: ChatPage,
};

export default function App() {
  const [activePage, setActivePage] = useState("chat");
  const Page = PAGES[activePage];

  useEffect(() => {
    // Auto-sync files silently on app load
    syncLocalFiles().catch(e => console.error("Auto-sync background task failed:", e));
  }, []);

  return (
    <div className="app-layout">
      <Sidebar active={activePage} onNavigate={setActivePage} />
      <main className="main-content">
        <Page />
      </main>
    </div>
  );
}
