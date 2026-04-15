import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { authAPI, taskAPI, adminAPI } from '../api';

export default function Dashboard() {
  const [user, setUser] = useState(null);
  const [tasks, setTasks] = useState([]);
  const [users, setUsers] = useState([]);
  const [form, setForm] = useState({ title: '', description: '', assignee_id: '' });
  const [message, setMessage] = useState('');
  const [loading, setLoading] = useState(true);
  const navigate = useNavigate();

  useEffect(() => {
    fetchData();
  }, []);

  const fetchData = async () => {
    try {
      setLoading(true);
      const { data: userData } = await authAPI.getMe();
      setUser(userData);
      
      if (userData.role === 'admin') {
        loadAdminTasks();
      } else {
        loadTasks();
      }
    } catch (err) {
      navigate('/login');
    } finally {
      setLoading(false);
    }
  };

  const loadTasks = async () => {
    try {
      const { data } = await taskAPI.list();
      setTasks(data);
    } catch (err) {
      showError(err);
    }
  };

  const loadAdminTasks = async () => {
    try {
      const [tasksRes, usersRes] = await Promise.all([
        adminAPI.listTasks(),
        adminAPI.listUsers()
      ]);
      setTasks(tasksRes.data);
      setUsers(usersRes.data);
    } catch (err) {
      showError(err);
    }
  };

  const showError = (err) => {
    const msg = err.response?.data?.detail || err.message || 'An error occurred';
    setMessage(msg);
    setTimeout(() => setMessage(''), 4000);
  };

  const handleCreateTask = async (e) => {
    e.preventDefault();
    try {
      const taskData = {
        title: form.title,
        description: form.description,
        assignee_id: form.assignee_id ? parseInt(form.assignee_id) : null
      };
      await adminAPI.createTask(taskData);
      setMessage('Task created successfully!');
      setForm({ title: '', description: '', assignee_id: '' });
      loadAdminTasks();
    } catch (err) {
      showError(err);
    }
    setTimeout(() => setMessage(''), 4000);
  };

  const handleComplete = async (id) => {
    try {
      await taskAPI.complete(id);
      setMessage('Task completed!');
      user?.role === 'admin' ? loadAdminTasks() : fetchData();
    } catch (err) {
      showError(err);
    }
    setTimeout(() => setMessage(''), 4000);
  };

  const handleLogout = () => {
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
    navigate('/login');
  };

  if (loading) {
    return <div className="loading">Loading...</div>;
  }

  const isAdmin = user?.role === 'admin';

  return (
    <div className="app">
      <nav className="navbar">
        <div className="nav-brand">PrimeTrade Tasks</div>
        <div className="nav-user">
          <span>{user?.username}</span>
          <span className="badge">{user?.role}</span>
          <button onClick={handleLogout} className="btn-logout">Logout</button>
        </div>
      </nav>

      <div className="container">
        {message && (
          <div className={`alert ${message.includes('error') || message.includes('Error') || message.includes('failed') ? 'alert-error' : 'alert-success'}`}>
            {message}
          </div>
        )}

        {isAdmin && users.length > 0 && (
          <div className="card">
            <h3>Create Task for User</h3>
            <form onSubmit={handleCreateTask} className="task-form">
              <input
                type="text"
                placeholder="Task title"
                value={form.title}
                onChange={(e) => setForm({ ...form, title: e.target.value })}
                required
              />
              <input
                type="text"
                placeholder="Description (optional)"
                value={form.description}
                onChange={(e) => setForm({ ...form, description: e.target.value })}
              />
              <select 
                value={form.assignee_id} 
                onChange={(e) => setForm({ ...form, assignee_id: e.target.value })}
              >
                <option value="">Select user (optional)</option>
                {users.filter(u => u.role === 'user').map(u => (
                  <option key={u.id} value={u.id}>{u.username}</option>
                ))}
              </select>
              <button type="submit">Create Task</button>
            </form>
          </div>
        )}

        <div className="card">
          <h3>{isAdmin ? 'All Tasks' : 'My Tasks'}</h3>
          <p className="hint">
            {isAdmin ? 'You can complete any task' : 'Click complete when done'}
          </p>
          
          {tasks.length === 0 ? (
            <p className="empty">No tasks yet. {isAdmin && 'Create one above!'}</p>
          ) : (
            <ul className="task-list">
              {tasks.map(task => (
                <li key={task.id} className={`task-item ${task.completed ? 'completed' : ''}`}>
                  <div className="task-content">
                    <strong>{task.title}</strong>
                    {task.description && <p>{task.description}</p>}
                    {isAdmin && <small>User #{task.user_id}</small>}
                  </div>
                  {!task.completed && (
                    <button onClick={() => handleComplete(task.id)} className="btn-complete">
                      Complete
                    </button>
                  )}
                  {task.completed && <span className="done">Done</span>}
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="help-card">
          <h4>What you can do:</h4>
          <ul>
            {isAdmin ? (
              <>
                <li>Create tasks for users</li>
                <li>Complete any task</li>
              </>
            ) : (
              <>
                <li>View your tasks</li>
                <li>Mark tasks as complete when done</li>
              </>
            )}
          </ul>
        </div>
      </div>
    </div>
  );
}