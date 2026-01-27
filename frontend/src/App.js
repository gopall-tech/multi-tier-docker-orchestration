import React, { useState, useEffect } from 'react';
import './App.css';

const API_URL = process.env.REACT_APP_API_URL || '/api';

function App() {
  const [items, setItems] = useState([]);
  const [newItem, setNewItem] = useState({ name: '', description: '' });
  const [health, setHealth] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  // Fetch items on component mount
  useEffect(() => {
    fetchItems();
    fetchHealth();
  }, []);

  const fetchHealth = async () => {
    try {
      const response = await fetch(`${API_URL}/health`);
      const data = await response.json();
      setHealth(data);
    } catch (err) {
      setHealth({ status: 'unreachable', error: err.message });
    }
  };

  const fetchItems = async () => {
    try {
      setLoading(true);
      const response = await fetch(`${API_URL}/items`);
      if (!response.ok) throw new Error('Failed to fetch items');
      const data = await response.json();
      setItems(data.items || []);
      setError(null);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    if (!newItem.name.trim()) return;

    try {
      const response = await fetch(`${API_URL}/items`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(newItem),
      });

      if (!response.ok) throw new Error('Failed to create item');

      setNewItem({ name: '', description: '' });
      fetchItems();
    } catch (err) {
      setError(err.message);
    }
  };

  const handleDelete = async (id) => {
    try {
      const response = await fetch(`${API_URL}/items/${id}`, {
        method: 'DELETE',
      });

      if (!response.ok) throw new Error('Failed to delete item');
      fetchItems();
    } catch (err) {
      setError(err.message);
    }
  };

  return (
    <div className="app">
      <header className="header">
        <h1>Multi-Tier Docker App</h1>
        <div className={`health-status ${health?.status || 'unknown'}`}>
          API: {health?.status || 'checking...'}
        </div>
      </header>

      <main className="main">
        <section className="add-item">
          <h2>Add New Item</h2>
          <form onSubmit={handleSubmit}>
            <input
              type="text"
              placeholder="Item name"
              value={newItem.name}
              onChange={(e) => setNewItem({ ...newItem, name: e.target.value })}
              required
            />
            <input
              type="text"
              placeholder="Description (optional)"
              value={newItem.description}
              onChange={(e) => setNewItem({ ...newItem, description: e.target.value })}
            />
            <button type="submit">Add Item</button>
          </form>
        </section>

        <section className="items-list">
          <h2>Items</h2>
          {error && <div className="error">{error}</div>}
          {loading ? (
            <div className="loading">Loading...</div>
          ) : items.length === 0 ? (
            <div className="empty">No items yet. Add one above!</div>
          ) : (
            <ul>
              {items.map((item) => (
                <li key={item.id} className="item">
                  <div className="item-content">
                    <strong>{item.name}</strong>
                    {item.description && <p>{item.description}</p>}
                    <small>Created: {new Date(item.created_at).toLocaleString()}</small>
                  </div>
                  <button
                    className="delete-btn"
                    onClick={() => handleDelete(item.id)}
                  >
                    Delete
                  </button>
                </li>
              ))}
            </ul>
          )}
        </section>

        {health && (
          <section className="health-details">
            <h2>System Health</h2>
            <div className="health-grid">
              <div className="health-item">
                <span>Database:</span>
                <span className={health.database === 'connected' ? 'good' : 'bad'}>
                  {health.database}
                </span>
              </div>
              <div className="health-item">
                <span>Cache:</span>
                <span className={health.cache === 'connected' ? 'good' : 'bad'}>
                  {health.cache}
                </span>
              </div>
            </div>
          </section>
        )}
      </main>

      <footer className="footer">
        <p>Multi-Tier Docker Orchestration Demo</p>
      </footer>
    </div>
  );
}

export default App;
