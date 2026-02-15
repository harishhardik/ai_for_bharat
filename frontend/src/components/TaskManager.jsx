import { useState, useEffect } from 'react';
import './TaskManager.css';

function TaskManager({ token, userId }) {
  const [tasks, setTasks] = useState([]);
  const [showForm, setShowForm] = useState(false);
  const [newTask, setNewTask] = useState({
    description: '',
    due_date: '',
    priority: 'medium',
    concept: ''
  });
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    loadTasks();
  }, [userId]);

  const loadTasks = async () => {
    try {
      const response = await fetch(`http://localhost:5000/api/v1/tasks/${userId}`, {
        headers: { 'Authorization': `Bearer ${token}` }
      });
      const data = await response.json();
      if (response.ok) {
        setTasks(data.data.tasks || []);
      }
    } catch (err) {
      console.error('Failed to load tasks:', err);
    }
  };

  const handleCreateTask = async () => {
    if (!newTask.description.trim()) return;

    try {
      const response = await fetch('http://localhost:5000/api/v1/tasks', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ ...newTask, user_id: userId })
      });

      if (response.ok) {
        loadTasks();
        setShowForm(false);
        setNewTask({ description: '', due_date: '', priority: 'medium', concept: '' });
      }
    } catch (err) {
      console.error('Failed to create task:', err);
    }
  };

  const handleUpdateStatus = async (taskId, newStatus) => {
    try {
      await fetch(`http://localhost:5000/api/v1/tasks/${taskId}`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ status: newStatus })
      });
      loadTasks();
    } catch (err) {
      console.error('Failed to update task:', err);
    }
  };

  const handleDeleteTask = async (taskId) => {
    if (!confirm('Delete this task?')) return;

    try {
      await fetch(`http://localhost:5000/api/v1/tasks/${taskId}`, {
        method: 'DELETE',
        headers: { 'Authorization': `Bearer ${token}` }
      });
      loadTasks();
    } catch (err) {
      console.error('Failed to delete task:', err);
    }
  };

  const filteredTasks = tasks.filter(task => {
    if (filter === 'all') return true;
    if (filter === 'pending') return task.status === 'pending';
    if (filter === 'completed') return task.status === 'completed';
    return true;
  });

  const getPriorityClass = (priority) => {
    switch (priority) {
      case 'high': return 'priority-high';
      case 'medium': return 'priority-medium';
      case 'low': return 'priority-low';
      default: return '';
    }
  };

  return (
    <div className="task-manager">
      <div className="task-header">
        <h2>Task Manager</h2>
        <button onClick={() => setShowForm(!showForm)} className="btn-primary">
          {showForm ? 'Cancel' : 'New Task'}
        </button>
      </div>

      {showForm && (
        <div className="task-form">
          <input
            type="text"
            value={newTask.description}
            onChange={(e) => setNewTask({ ...newTask, description: e.target.value })}
            placeholder="Task description"
            className="form-input"
          />
          <input
            type="date"
            value={newTask.due_date}
            onChange={(e) => setNewTask({ ...newTask, due_date: e.target.value })}
            className="form-input"
          />
          <select
            value={newTask.priority}
            onChange={(e) => setNewTask({ ...newTask, priority: e.target.value })}
            className="form-select"
          >
            <option value="low">Low Priority</option>
            <option value="medium">Medium Priority</option>
            <option value="high">High Priority</option>
          </select>
          <input
            type="text"
            value={newTask.concept}
            onChange={(e) => setNewTask({ ...newTask, concept: e.target.value })}
            placeholder="Related concept (optional)"
            className="form-input"
          />
          <button onClick={handleCreateTask} className="btn-primary">
            Create Task
          </button>
        </div>
      )}

      <div className="filter-bar">
        <button 
          className={filter === 'all' ? 'active' : ''}
          onClick={() => setFilter('all')}
        >
          All
        </button>
        <button 
          className={filter === 'pending' ? 'active' : ''}
          onClick={() => setFilter('pending')}
        >
          Pending
        </button>
        <button 
          className={filter === 'completed' ? 'active' : ''}
          onClick={() => setFilter('completed')}
        >
          Completed
        </button>
      </div>

      <div className="tasks-list">
        {filteredTasks.map(task => (
          <div key={task.id} className={`task-item ${task.status}`}>
            <div className="task-content">
              <div className={`priority-badge ${getPriorityClass(task.priority)}`}>
                {task.priority}
              </div>
              <p className="task-description">{task.description}</p>
              {task.concept && <span className="task-concept">📚 {task.concept}</span>}
              {task.due_date && (
                <span className="task-due-date">
                  📅 {new Date(task.due_date).toLocaleDateString()}
                </span>
              )}
            </div>
            <div className="task-actions">
              {task.status === 'pending' && (
                <button 
                  onClick={() => handleUpdateStatus(task.id, 'completed')}
                  className="btn-complete"
                >
                  ✓
                </button>
              )}
              {task.status === 'completed' && (
                <button 
                  onClick={() => handleUpdateStatus(task.id, 'pending')}
                  className="btn-reopen"
                >
                  ↻
                </button>
              )}
              <button 
                onClick={() => handleDeleteTask(task.id)}
                className="btn-delete"
              >
                ✕
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

export default TaskManager;
