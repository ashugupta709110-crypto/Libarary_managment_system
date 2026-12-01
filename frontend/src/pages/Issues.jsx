import { useEffect, useState } from "react";
import api, { fmt, daysLate, FINE_PER_DAY } from "../api";

// Match what the user typed against "ID - Name", the ID alone, or the name alone.
const findItem = (text, list, idKey, nameKey) => {
  const t = text.trim().toLowerCase();
  if (!t) return null;
  return (
    list.find(
      (x) =>
        `${x[idKey]} - ${x[nameKey]}`.toLowerCase() === t ||
        String(x[idKey]) === t ||
        String(x[nameKey]).toLowerCase() === t
    ) || null
  );
};

export default function Issues() {
  const [issues, setIssues] = useState([]);
  const [books, setBooks] = useState([]);
  const [members, setMembers] = useState([]);
  const [form, setForm] = useState({ member: "", book: "", days: 14 });

  const load = () => {
    api.get("/issues").then((r) => setIssues(r.data));
    api.get("/books").then((r) => setBooks(r.data.filter((b) => b.copies_available > 0)));
    api.get("/members").then((r) => setMembers(r.data));
  };
  useEffect(() => { load(); }, []);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const issue = async (e) => {
    e.preventDefault();
    const m = findItem(form.member, members, "member_id", "name");
    const b = findItem(form.book, books, "book_id", "title");
    if (!m) return alert("Member not found. Type a name or ID and pick from the suggestions.");
    if (!b) return alert("Book not found or no copies left. Type a title or ID and pick from the suggestions.");
    try {
      await api.post("/issue", { member_id: m.member_id, book_id: b.book_id, days: form.days });
      setForm({ member: "", book: "", days: 14 });
      load();
    } catch (err) {
      alert(err.response?.data?.error || "Could not issue the book");
    }
  };

  const giveBack = async (id) => {
    try {
      const r = await api.post(`/return/${id}`);
      alert(r.data.fine > 0 ? `Book returned. Fine: ₹${r.data.fine}` : "Book returned. No fine.");
      load();
    } catch (err) {
      alert(err.response?.data?.error || "Could not return the book");
    }
  };

  const status = (i) => {
    if (i.status === "returned")
      return <span className="tag">Returned {fmt(i.return_date)}{i.fine > 0 ? ` · fine ₹${i.fine}` : ""}</span>;
    const late = daysLate(i.due_date);
    return late > 0
      ? <span className="tag bad">Overdue · ₹{late * FINE_PER_DAY}</span>
      : <span className="tag">Issued</span>;
  };

  return (
    <>
      <h2>Issue a book</h2>
      <form onSubmit={issue}>
        <label>Member
          <input list="member-list" required placeholder="Type name or ID" value={form.member} onChange={set("member")} />
          <datalist id="member-list">
            {members.map((m) => <option key={m.member_id} value={`${m.member_id} - ${m.name}`} />)}
          </datalist>
        </label>
        <label>Book
          <input list="book-list" required placeholder="Type title or ID" value={form.book} onChange={set("book")} />
          <datalist id="book-list">
            {books.map((b) => <option key={b.book_id} value={`${b.book_id} - ${b.title}`} />)}
          </datalist>
        </label>
        <label>Days allowed<input type="number" min="1" required value={form.days} onChange={set("days")} /></label>
        <button className="btn">Issue book</button>
      </form>

      <h2>Issued books</h2>
      <p className="muted">Late fine is ₹{FINE_PER_DAY} per day.</p>
      <table>
        <thead>
          <tr><th>Book</th><th>Member</th><th>Issued</th><th>Due</th><th>Status</th><th></th></tr>
        </thead>
        <tbody>
          {issues.map((i) => (
            <tr key={i.issue_id}>
              <td>{i.title}</td>
              <td>{i.member_name}</td>
              <td>{fmt(i.issue_date)}</td>
              <td>{fmt(i.due_date)}</td>
              <td>{status(i)}</td>
              <td>{i.status === "issued" && <button className="btn sm" onClick={() => giveBack(i.issue_id)}>Return</button>}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}