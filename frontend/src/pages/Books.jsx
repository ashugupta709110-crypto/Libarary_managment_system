import { useEffect, useState } from "react";
import api from "../api";

const empty = { title: "", author: "", category: "", price: "", copies: 1 };

export default function Books() {
  const [books, setBooks] = useState([]);
  const [cats, setCats] = useState([]);
  const [search, setSearch] = useState("");
  const [form, setForm] = useState(empty);

  const load = () => api.get("/books", { params: { search } }).then((r) => setBooks(r.data));
  const loadCats = () => api.get("/categories").then((r) => setCats(r.data));

  useEffect(() => { loadCats(); }, []);
  useEffect(() => { load(); }, [search]);

  const set = (k) => (e) => setForm({ ...form, [k]: e.target.value });

  const add = async (e) => {
    e.preventDefault();
    try {
      await api.post("/books", form);
      setForm(empty);
      load();
      loadCats();
    } catch (err) {
      alert(err.response?.data?.error || "Could not add the book");
    }
  };

  const remove = async (id) => {
    if (!confirm("Delete this book?")) return;
    try {
      await api.delete(`/books/${id}`);
      load();
    } catch (err) {
      alert(err.response?.data?.error || "Could not delete the book");
    }
  };

  return (
    <>
      <h2>Books</h2>
      <form onSubmit={add}>
        <label>Book name<input required value={form.title} onChange={set("title")} /></label>
        <label>Author<input required value={form.author} onChange={set("author")} /></label>
        <label>Category
          <input list="category-list" placeholder="Type or pick" value={form.category} onChange={set("category")} />
          <datalist id="category-list">
            {cats.map((c) => <option key={c.category_id} value={c.name} />)}
          </datalist>
        </label>
        <label>Price (₹)<input type="number" min="0" value={form.price} onChange={set("price")} /></label>
        <label>Copies<input type="number" min="1" required value={form.copies} onChange={set("copies")} /></label>
        <button className="btn">Add book</button>
      </form>

      <input className="search" placeholder="Search by name, author or category"
        value={search} onChange={(e) => setSearch(e.target.value)} />

      <table>
        <thead>
          <tr><th>ID</th><th>Book name</th><th>Author</th><th>Category</th><th>Price</th><th>Available</th><th></th></tr>
        </thead>
        <tbody>
          {books.map((b) => (
            <tr key={b.book_id}>
              <td>{b.book_id}</td>
              <td>{b.title}</td>
              <td>{b.author}</td>
              <td>{b.category}</td>
              <td>{b.price != null ? `₹${b.price}` : "-"}</td>
              <td><span className={"tag " + (b.copies_available ? "" : "bad")}>{b.copies_available} / {b.total_copies}</span></td>
              <td><button className="btn ghost" onClick={() => remove(b.book_id)}>Delete</button></td>
            </tr>
          ))}
        </tbody>
      </table>
    </>
  );
}