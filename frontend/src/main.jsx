import React, { useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

async function api(path, options = {}) {
  const res = await fetch('/api/' + path, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...options.headers },
  });
  if (!res.ok) {
    throw new Error('Не удалось выполнить запрос (' + res.status + ').');
  }
  return res.status === 204 ? null : res.json();
}

function App() {
  const [tasks, setTasks] = useState([]);
  const [version, setVersion] = useState('');
  const [value, setValue] = useState('');
  const [filter, setFilter] = useState('all');
  const [search, setSearch] = useState('');
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [connected, setConnected] = useState(false);

  async function load() {
    setLoading(true);
    setError('');
    try {
      const [list, info] = await Promise.all([api('tasks'), api('info')]);
      setTasks(list);
      setVersion(info.version);
      setConnected(true);
    } catch (e) {
      setConnected(false);
      setError(e.message);
    } finally { setLoading(false); }
  }
  useEffect(() => { load(); }, []);

  async function mutate(action) {
    setBusy(true);
    setError('');
    try { await action(); setConnected(true); }
    catch (e) { setError(e.message); }
    finally { setBusy(false); }
  }
  function create(e) {
    e.preventDefault();
    const title = value.trim();
    if (!title || busy) return;
    mutate(async () => {
      const task = await api('tasks', { method: 'POST', body: JSON.stringify({title}) });
      setTasks(old => [task, ...old]);
      setValue('');
      setFilter('all');
      setSearch('');
    });
  }
  function toggle(id) {
    mutate(async () => {
      const updated = await api('tasks/' + id, { method: 'PATCH' });
      setTasks(old => old.map(t => t.id === id ? updated : t));
    });
  }
  function remove(id) {
    mutate(async () => {
      await api('tasks/' + id, { method: 'DELETE' });
      setTasks(old => old.filter(t => t.id !== id));
    });
  }

  const done = tasks.filter(t => t.completed).length;
  const percent = tasks.length ? Math.round(done / tasks.length * 100) : 0;
  const visible = tasks.filter(task => {
    const matchesFilter =
      filter === 'all' ||
      (filter === 'done' ? task.completed : !task.completed);

    const matchesSearch = task.title
      .toLowerCase()
      .includes(search.trim().toLowerCase());

    return matchesFilter && matchesSearch;
  });

  return (
    <main className="shell">
      <header className="top">
        <div className="brand"><div className="mark">✓</div><span>Task Manager</span></div>
        <div className="connection"><span className={connected ? 'dot online' : 'dot'} />
          {loading ? 'Подключение' : connected ? 'Backend подключён' : 'Нет подключения'}
          {version && <span className="version">v{version}</span>}
        </div>
      </header>
      <section className="heading">
        <div><h1>Мои задачи</h1><p>Организуйте свои дела и отслеживайте прогресс.</p></div>
        <div className="meter">
          <div className="meter-label"><span>Выполнено</span><strong>{percent}%</strong></div>
          <div className="track"><div style={{width: percent + '%'}} /></div>
          <span className="meter-detail">{done} из {tasks.length} задач</span>
        </div>
      </section>
      <section className="stats" aria-label="Статистика задач">
        <div><span>Всего задач</span><strong>{tasks.length}</strong></div>
        <div><span>В работе</span><strong>{tasks.length - done}</strong></div>
        <div><span>Выполнено</span><strong className="green">{done}</strong></div>
      </section>
      <section className="panel">
        <form className="add" onSubmit={create}>
          <label className="sr-only" htmlFor="title">Новая задача</label>
          <input id="title" value={value} maxLength={255} onChange={e => setValue(e.target.value)}
            placeholder="Что нужно сделать?" disabled={loading || !connected || busy} />
          <button type="submit" className="primary" disabled={!value.trim() || busy || loading || !connected}>+ Добавить</button>
        </form>
        {error && <div role="alert" className="error">{error} <button type="button" onClick={load} disabled={loading || busy}>Повторить</button></div>}
        <div className="list-head">
          <h2>Список задач</h2>
          <div className="filters" aria-label="Фильтр задач">
            {[['all','Все'],['active','В работе'],['done','Готово']].map(([key,label]) =>
              <button type="button" aria-pressed={key === filter} key={key} className={key === filter ? 'selected' : ''} onClick={() => setFilter(key)}>{label}</button>)}
          </div>
        </div>
        <div className="search">
          <input
            type="search"
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="Поиск по названию задачи..."
            aria-label="Поиск задач"
          />
        </div>
        {loading ? <div className="empty">Загрузка задач…</div> : !visible.length ?
          <div className="empty">
            <span className="empty-mark">✓</span>
            <strong>
              {search.trim()
                ? 'Ничего не найдено'
                : filter === 'all'
                  ? 'Пока нет задач'
                  : 'Нет задач в этой категории'}
            </strong>
            <span>{filter === 'all' && connected ? 'Добавьте первую задачу выше.' : 'Выберите другой фильтр или добавьте задачу.'}</span></div> :
          <ul className="tasks">{visible.map(t => (
            <li key={t.id} className={t.completed ? 'completed' : ''}>
              <label className="task-name">
                <input type="checkbox" checked={t.completed} onChange={() => toggle(t.id)} disabled={busy}/>
                <span>{t.title}</span>
              </label>
              <button className="delete" type="button" aria-label={'Удалить задачу: ' + t.title} disabled={busy} onClick={() => remove(t.id)}>Удалить</button>
            </li>
          ))}</ul>}
      </section>
      <footer>Task Manager · React / FastAPI / PostgreSQL</footer>
    </main>
  );
}

createRoot(document.getElementById('root')).render(<App />);
