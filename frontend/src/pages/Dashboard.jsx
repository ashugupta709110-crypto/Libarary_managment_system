import { useEffect, useState } from "react";
import api, { fmt, daysLate, FINE_PER_DAY } from "../api";

const greeting = () => {
  const h = new Date().getHours();
  if (h < 12) return "Good morning";
  if (h < 17) return "Good afternoon";
  return "Good evening";
};

export default function Dashboard() {
  const [stats, setStats] = useState({});
  const [issues, setIssues] = useState([]);
  const [books, setBooks] = useState([]);

  useEffect(() => {
    api.get("/dashboard").then((r) => setStats(r.data));
    api.get("/issues").then((r) => setIssues(r.data));
    api.get("/books").then((r) => setBooks(r.data));
  }, []);

  const totalCopies = Number(stats.total_copies || 0);
  const issuedNow = Number(stats.issued_now || 0);
  const usage = totalCopies > 0 ? Math.round((issuedNow / totalCopies) * 100) : 0;

  const overdue = issues.filter((i) => i.status === "issued" && daysLate(i.due_date) > 0);
  const recent = issues.slice(0, 5);

  // Copies per category, largest first
  const byCategory = Object.entries(
    books.reduce((acc, b) => {
      const name = b.category || "Uncategorized";
      acc[name] = (acc[name] || 0) + Number(b.total_copies || 0);
      return acc;
    }, {})
  ).sort((a, b) => b[1] - a[1]);
  const maxCopies = byCategory.length ? byCategory[0][1] : 1;

  const cards = [
    ["Book titles", stats.total_books, "#0f766e"],
    ["Total copies", totalCopies, "#2563eb"],
    ["Members", stats.total_members, "#7c3aed"],
    ["Books issued", issuedNow, "#d97706"],
    ["Overdue", stats.overdue, "#b42318"],
  ];

  const today = new Date().toLocaleDateString("en-IN", {
    weekday: "long", day: "numeric", month: "long", year: "numeric",
  });

  return (
    <>
      <div className="dash-head">
        <h2>{greeting()}, {localStorage.getItem("name") || "Librarian"}</h2>
        <span className="dash-date">{today}</span>
      </div>

      <div className="dash-cards">
        {cards.map(([label, value, color]) => (
          <div className="dash-card" key={label} style={{ "--c": color }}>
            <b>{value ?? "-"}</b>
            <span>{label}</span>
          </div>
        ))}
      </div>

      <div className="dash-grid">
        <div className="dash-panel">
          <h3>Library usage</h3>
          <div className="progress">
            <div className="progress-fill" style={{ width: `${usage}%` }} />
          </div>
          <p className="dash-note">
            {issuedNow} of {totalCopies} copies are issued ({usage}%).{" "}
            {Math.max(totalCopies - issuedNow, 0)} are on the shelf.
          </p>

          <h3 style={{ marginTop: 22 }}>Books by category</h3>
          {byCategory.length === 0 ? (
            <p className="empty">Add books to see categories.</p>
          ) : (
            byCategory.map(([name, count]) => (
              <div className="bar-row" key={name}>
                <span className="bar-label">{name}</span>
                <div className="bar-track">
                  <div className="bar-fill" style={{ width: `${(count / maxCopies) * 100}%` }} />
                </div>
                <span className="bar-count">{count}</span>
              </div>
            ))
          )}
        </div>

        <div className="dash-panel">
          <h3>Recent activity</h3>
          {recent.length === 0 ? (
            <p className="empty">No books issued yet.</p>
          ) : (
            <ul className="activity">
              {recent.map((i) => (
                <li key={i.issue_id}>
                  <div>
                    <strong>{i.title}</strong>
                    <small>{i.member_name} · {fmt(i.issue_date)}</small>
                  </div>
                  {i.status === "returned" ? (
                    <span className="tag">Returned</span>
                  ) : daysLate(i.due_date) > 0 ? (
                    <span className="tag bad">Overdue</span>
                  ) : (
                    <span className="tag">Issued</span>
                  )}
                </li>
              ))}
            </ul>
          )}
        </div>
      </div>

      <div className="dash-panel">
        <h3>Overdue books</h3>
        {overdue.length === 0 ? (
          <p className="empty">No overdue books. Everything is on time.</p>
        ) : (
          <div className="wrap">
            <table>
              <thead>
                <tr><th>Book</th><th>Member</th><th>Due date</th><th>Days late</th><th>Fine so far</th></tr>
              </thead>
              <tbody>
                {overdue.map((i) => (
                  <tr key={i.issue_id}>
                    <td>{i.title}</td>
                    <td>{i.member_name}</td>
                    <td>{fmt(i.due_date)}</td>
                    <td>{daysLate(i.due_date)}</td>
                    <td><span className="tag bad">₹{daysLate(i.due_date) * FINE_PER_DAY}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </>
  );
}