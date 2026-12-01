import { useState } from "react";
import Login from "./pages/Login";
import Dashboard from "./pages/Dashboard";
import Books from "./pages/Books";
import Members from "./pages/Members";
import Issues from "./pages/Issues";

const tabs = {
  dashboard: ["Dashboard", Dashboard],
  books: ["Books", Books],
  members: ["Members", Members],
  issues: ["Issue and return", Issues],
};

export default function App() {
  const [tab, setTab] = useState("dashboard");
  const [loggedIn, setLoggedIn] = useState(!!localStorage.getItem("token"));

  if (!loggedIn) return <Login onLogin={() => setLoggedIn(true)} />;

  const Page = tabs[tab][1];
  const logout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("name");
    setLoggedIn(false);
  };

  return (
    <>
      <header>
        <div className="top">
          <h1>Library Management System</h1>
          <div>
            <span>{localStorage.getItem("name")}</span>
            <button className="logout" onClick={logout}>Logout</button>
          </div>
        </div>
        <nav>
          {Object.entries(tabs).map(([key, [label]]) => (
            <button key={key} className={tab === key ? "on" : ""} onClick={() => setTab(key)}>
              {label}
            </button>
          ))}
        </nav>
      </header>
      <main>
        <Page />
      </main>
    </>
  );
}