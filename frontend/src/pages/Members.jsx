import { useEffect, useState } from "react";
import api, { fmt } from "../api";

const empty = { name: "", email: "", phone: "", address: "", member_type: "student", expiry_date: "" };

export default function Members() {
  const [members, setMembers] = useState([]);
  const [form, setForm] = useState(empty);

  const load = () => api.get("/members").then((r) => setMembers(r.data));
  useEffect(() => { load(); }, []);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const add = async (e) => {
    e.preventDefault();
    try {
      await api.post("/members", form);
      setForm(empty);
      load();
    } catch (err) {
      alert(err.response?.data?.error || "Could not add the member");
    }
  };

  const remove = async (id) => {
    if (!confirm("Delete this member?")) return;
    try {
      await api.delete(`/members/${id}`);
      load();
    } catch (err) {
      alert(err.response?.data?.error || "Could not delete the member");
    }
  };

  return (
    <>
      <h2>Members</h2>
      <form onSubmit={add}>
        <label>Name<input required value={form.name} onChange={set("name")} /></label>
        <label>Email<input type="email" value={form.email} onChange={set("email")} /></label>
        <label>Phone<input value={form.phone} onChange={set("phone")} /></label>
        <label>Address<input value={form.address} onChange={set("address")} /></label>
        <label>Type
          <select value={form.member_type} onChange={set("member_type")}>
            <option value="student">Student</option>
            <option value="teacher">Teacher</option>
            <option value="staff">Staff</option>
          </select>
        </label>
        <label>Membership expiry<input type="date" value={form.expiry_date} onChange={set("expiry_date")} /></label>
        <button className="btn">Add member</button>
      </form>

      <table>
        <thead>
          <tr><th>Name</th><th>Type</th><th>Email</th><th>Phone</th><th>Expiry</th><th>Status</th><th></th></tr>
        </thead>
        <tbody>
          {members.map((m) => (
            <tr key={m.member_id}>
              <td>{m.name}</td>
              <td>{m.member_type}</td>
              <td>{m.email}</td>
              <td>{m.phone}</td>
              <td>{fmt(m.expiry_date)}</td>
              <td><span className={"tag " + (m.status === "blocked" ? "bad" : "")}>{m.status}</span></td>
              <td><button className="btn ghost" onClick={() => remove(m.member_id)}>Delete</button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}