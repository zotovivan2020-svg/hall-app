import { useCallback, useEffect, useState } from "react";
import { api, login } from "./api";

const emptyAuthor = { full_name: "", country: "", birth_year: "" };
const emptyExhibit = {
  title: "",
  creation_year: "",
  category: "",
  hall: "",
  author_id: "",
};
const emptyVisitor = { full_name: "", phone: "", is_discount: false };
const emptyVisit = {
  visit_date: "",
  entry_time: "",
  exit_time: "",
  hall: "",
  visitor_id: "",
};

function Login({ onSuccess }) {
  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("admin");
  const [error, setError] = useState("");

  async function submit(event) {
    event.preventDefault();
    try {
      const result = await login(username, password);
      localStorage.setItem("token", result.access_token);
      onSuccess();
    } catch (err) {
      setError(err.message);
    }
  }

  return (
    <main className="login-page">
      <form className="card login-card" onSubmit={submit}>
        <h1>Выставочный зал</h1>
        <p>Вход администратора</p>
        <input value={username} onChange={(e) => setUsername(e.target.value)} />
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />
        {error && <p className="error">{error}</p>}
        <button>Войти</button>
      </form>
    </main>
  );
}

function Search({ value, onChange }) {
  return (
    <input
      className="search"
      placeholder="Поиск"
      value={value}
      onChange={(event) => onChange(event.target.value)}
    />
  );
}

function Authors({ refreshKey }) {
  const [items, setItems] = useState([]);
  const [form, setForm] = useState(emptyAuthor);
  const [search, setSearch] = useState("");

  const load = useCallback(async () => {
    setItems(await api(`/authors?search=${encodeURIComponent(search)}`));
  }, [search]);

  useEffect(() => void load(), [load, refreshKey]);

  async function submit(event) {
    event.preventDefault();
    await api("/authors", {
      method: "POST",
      body: JSON.stringify({
        ...form,
        country: form.country || null,
        birth_year: form.birth_year ? Number(form.birth_year) : null,
      }),
    });
    setForm(emptyAuthor);
    await load();
  }

  async function remove(id) {
    if (confirm("Удалить автора и связанные экспонаты?")) {
      await api(`/authors/${id}`, { method: "DELETE" });
      await load();
    }
  }

  return (
    <Section title="Авторы" search={<Search value={search} onChange={setSearch} />}>
      <form className="form-grid" onSubmit={submit}>
        <input placeholder="ФИО" required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
        <input placeholder="Страна" value={form.country} onChange={(e) => setForm({ ...form, country: e.target.value })} />
        <input type="number" placeholder="Год рождения" value={form.birth_year} onChange={(e) => setForm({ ...form, birth_year: e.target.value })} />
        <button>Добавить</button>
      </form>
      <Table headers={["ID", "ФИО", "Страна", "Год", ""]}>
        {items.map((item) => (
          <tr key={item.id}>
            <td>{item.id}</td><td>{item.full_name}</td><td>{item.country || "—"}</td>
            <td>{item.birth_year || "—"}</td>
            <td><button className="danger" onClick={() => remove(item.id)}>Удалить</button></td>
          </tr>
        ))}
      </Table>
    </Section>
  );
}

function Exhibits({ authors, refreshAuthors }) {
  const [items, setItems] = useState([]);
  const [form, setForm] = useState(emptyExhibit);
  const [search, setSearch] = useState("");

  const load = useCallback(async () => {
    setItems(await api(`/exhibits?search=${encodeURIComponent(search)}`));
  }, [search]);
  useEffect(() => void load(), [load]);

  async function submit(event) {
    event.preventDefault();
    await api("/exhibits", {
      method: "POST",
      body: JSON.stringify({
        ...form,
        creation_year: form.creation_year ? Number(form.creation_year) : null,
        author_id: Number(form.author_id),
      }),
    });
    setForm(emptyExhibit);
    await load();
    refreshAuthors();
  }

  async function remove(id) {
    await api(`/exhibits/${id}`, { method: "DELETE" });
    await load();
  }

  return (
    <Section title="Экспонаты" search={<Search value={search} onChange={setSearch} />}>
      <form className="form-grid" onSubmit={submit}>
        <input placeholder="Название" required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} />
        <input type="number" placeholder="Год" value={form.creation_year} onChange={(e) => setForm({ ...form, creation_year: e.target.value })} />
        <input placeholder="Категория" required value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} />
        <input placeholder="Зал" required value={form.hall} onChange={(e) => setForm({ ...form, hall: e.target.value })} />
        <select required value={form.author_id} onChange={(e) => setForm({ ...form, author_id: e.target.value })}>
          <option value="">Выберите автора</option>
          {authors.map((author) => <option key={author.id} value={author.id}>{author.full_name}</option>)}
        </select>
        <button>Добавить</button>
      </form>
      <Table headers={["ID", "Название", "Год", "Категория", "Зал", "Автор", ""]}>
        {items.map((item) => (
          <tr key={item.id}>
            <td>{item.id}</td><td>{item.title}</td><td>{item.creation_year || "—"}</td>
            <td>{item.category}</td><td>{item.hall}</td><td>{item.author.full_name}</td>
            <td><button className="danger" onClick={() => remove(item.id)}>Удалить</button></td>
          </tr>
        ))}
      </Table>
    </Section>
  );
}

function Visitors({ onChanged }) {
  const [items, setItems] = useState([]);
  const [form, setForm] = useState(emptyVisitor);
  const [search, setSearch] = useState("");

  const load = useCallback(async () => {
    const data = await api(`/visitors?search=${encodeURIComponent(search)}`);
    setItems(data);
    onChanged(data);
  }, [search, onChanged]);
  useEffect(() => void load(), [load]);

  async function submit(event) {
    event.preventDefault();
    await api("/visitors", { method: "POST", body: JSON.stringify(form) });
    setForm(emptyVisitor);
    await load();
  }

  async function remove(id) {
    if (confirm("Удалить посетителя и его визиты?")) {
      await api(`/visitors/${id}`, { method: "DELETE" });
      await load();
    }
  }

  return (
    <Section title="Посетители" search={<Search value={search} onChange={setSearch} />}>
      <form className="form-grid" onSubmit={submit}>
        <input placeholder="ФИО" required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} />
        <input placeholder="Телефон" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })} />
        <label className="check"><input type="checkbox" checked={form.is_discount} onChange={(e) => setForm({ ...form, is_discount: e.target.checked })} /> Льготный</label>
        <button>Добавить</button>
      </form>
      <Table headers={["ID", "ФИО", "Телефон", "Льгота", ""]}>
        {items.map((item) => (
          <tr key={item.id}>
            <td>{item.id}</td><td>{item.full_name}</td><td>{item.phone || "—"}</td>
            <td>{item.is_discount ? "Да" : "Нет"}</td>
            <td><button className="danger" onClick={() => remove(item.id)}>Удалить</button></td>
          </tr>
        ))}
      </Table>
    </Section>
  );
}

function Visits({ visitors }) {
  const [items, setItems] = useState([]);
  const [form, setForm] = useState(emptyVisit);
  const [search, setSearch] = useState("");

  const load = useCallback(async () => {
    setItems(await api(`/visits?search=${encodeURIComponent(search)}`));
  }, [search]);
  useEffect(() => void load(), [load]);

  async function submit(event) {
    event.preventDefault();
    await api("/visits", {
      method: "POST",
      body: JSON.stringify({ ...form, visitor_id: Number(form.visitor_id) }),
    });
    setForm(emptyVisit);
    await load();
  }

  async function remove(id) {
    await api(`/visits/${id}`, { method: "DELETE" });
    await load();
  }

  return (
    <Section title="Визиты" search={<Search value={search} onChange={setSearch} />}>
      <form className="form-grid" onSubmit={submit}>
        <input type="date" required value={form.visit_date} onChange={(e) => setForm({ ...form, visit_date: e.target.value })} />
        <input type="time" required value={form.entry_time} onChange={(e) => setForm({ ...form, entry_time: e.target.value })} />
        <input type="time" value={form.exit_time} onChange={(e) => setForm({ ...form, exit_time: e.target.value })} />
        <input placeholder="Зал" required value={form.hall} onChange={(e) => setForm({ ...form, hall: e.target.value })} />
        <select required value={form.visitor_id} onChange={(e) => setForm({ ...form, visitor_id: e.target.value })}>
          <option value="">Выберите посетителя</option>
          {visitors.map((visitor) => <option key={visitor.id} value={visitor.id}>{visitor.full_name}</option>)}
        </select>
        <button>Добавить</button>
      </form>
      <Table headers={["ID", "Дата", "Вход", "Выход", "Зал", "Посетитель", ""]}>
        {items.map((item) => (
          <tr key={item.id}>
            <td>{item.id}</td><td>{item.visit_date}</td><td>{item.entry_time}</td>
            <td>{item.exit_time || "—"}</td><td>{item.hall}</td><td>{item.visitor.full_name}</td>
            <td><button className="danger" onClick={() => remove(item.id)}>Удалить</button></td>
          </tr>
        ))}
      </Table>
    </Section>
  );
}

function Reports() {
  const [halls, setHalls] = useState([]);
  const [categories, setCategories] = useState([]);
  useEffect(() => {
    void Promise.all([
      api("/reports/visits-by-hall"),
      api("/reports/exhibits-by-category"),
    ]).then(([hallData, categoryData]) => {
      setHalls(hallData);
      setCategories(categoryData);
    });
  }, []);
  return (
    <Section title="Отчёты">
      <div className="reports">
        <Table headers={["Зал", "Визитов"]}>{halls.map((row) => <tr key={row.hall}><td>{row.hall}</td><td>{row.visits_count}</td></tr>)}</Table>
        <Table headers={["Категория", "Экспонатов"]}>{categories.map((row) => <tr key={row.category}><td>{row.category}</td><td>{row.exhibits_count}</td></tr>)}</Table>
      </div>
    </Section>
  );
}

function Section({ title, search, children }) {
  return <section className="card"><div className="section-head"><h2>{title}</h2>{search}</div>{children}</section>;
}

function Table({ headers, children }) {
  return <div className="table-wrap"><table><thead><tr>{headers.map((h) => <th key={h}>{h}</th>)}</tr></thead><tbody>{children}</tbody></table></div>;
}

export default function App() {
  const [authorized, setAuthorized] = useState(Boolean(localStorage.getItem("token")));
  const [tab, setTab] = useState("authors");
  const [authors, setAuthors] = useState([]);
  const [visitors, setVisitors] = useState([]);
  const [refreshKey, setRefreshKey] = useState(0);

  const loadAuthors = useCallback(async () => setAuthors(await api("/authors")), []);
  const loadVisitors = useCallback(async () => setVisitors(await api("/visitors")), []);
  useEffect(() => {
    if (authorized) {
      void loadAuthors();
      void loadVisitors();
    }
  }, [authorized, loadAuthors, loadVisitors, refreshKey]);

  if (!authorized) return <Login onSuccess={() => setAuthorized(true)} />;

  const tabs = {
    authors: "Авторы",
    exhibits: "Экспонаты",
    visitors: "Посетители",
    visits: "Визиты",
    reports: "Отчёты",
  };
  return (
    <>
      <header>
        <div><h1>Выставочный зал</h1><p>Информационная система</p></div>
        <button className="outline" onClick={() => { localStorage.removeItem("token"); setAuthorized(false); }}>Выйти</button>
      </header>
      <nav>{Object.entries(tabs).map(([key, label]) => <button className={tab === key ? "active" : ""} onClick={() => setTab(key)} key={key}>{label}</button>)}</nav>
      <main>
        {tab === "authors" && <Authors refreshKey={refreshKey} />}
        {tab === "exhibits" && <Exhibits authors={authors} refreshAuthors={() => setRefreshKey((x) => x + 1)} />}
        {tab === "visitors" && <Visitors onChanged={setVisitors} />}
        {tab === "visits" && <Visits visitors={visitors} />}
        {tab === "reports" && <Reports />}
      </main>
    </>
  );
}
