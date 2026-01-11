import { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { debatesAPI } from '../services/api';
import { Clock, Trophy, Eye } from 'lucide-react';
import './DebateArchive.css';

function DebateArchive() {
  const [debates, setDebates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    fetchDebates();
  }, [filter]);

  const fetchDebates = async () => {
    try {
      const params = filter !== 'all' ? { status: filter } : {};
      const response = await debatesAPI.getAll(params);
      setDebates(response.data);
    } catch (error) {
      console.error('Error fetching debates:', error);
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getStatusColor = (status) => {
    const colors = {
      completed: 'var(--accent-green)',
      in_progress: 'var(--accent-red)',
      pending: 'var(--text-secondary)',
      cancelled: 'var(--accent-red)'
    };
    return colors[status] || 'var(--text-secondary)';
  };

  return (
    <div className="debate-archive">
      <div className="container">
        <div className="page-header">
          <h1>Debate Archive</h1>
          <p>Browse past debates and their results</p>
        </div>

        <div className="filter-bar">
          <button
            className={`filter-btn ${filter === 'all' ? 'active' : ''}`}
            onClick={() => setFilter('all')}
          >
            All Debates
          </button>
          <button
            className={`filter-btn ${filter === 'completed' ? 'active' : ''}`}
            onClick={() => setFilter('completed')}
          >
            Completed
          </button>
          <button
            className={`filter-btn ${filter === 'in_progress' ? 'active' : ''}`}
            onClick={() => setFilter('in_progress')}
          >
            In Progress
          </button>
        </div>

        {loading ? (
          <div className="loading">Loading debates...</div>
        ) : debates.length === 0 ? (
          <div className="empty-state">
            <p>No debates found</p>
          </div>
        ) : (
          <div className="archive-list">
            {debates.map((debate) => (
              <Link
                key={debate.id}
                to={`/debate/${debate.id}`}
                className="archive-item"
              >
                <div className="archive-header">
                  <h3>{debate.topic.title}</h3>
                  <span
                    className="status-indicator"
                    style={{ backgroundColor: getStatusColor(debate.status) }}
                  >
                    {debate.status.replace('_', ' ')}
                  </span>
                </div>
                
                <div className="archive-meta">
                  <div className="meta-item">
                    <Clock size={16} />
                    <span>{formatDate(debate.started_at)}</span>
                  </div>
                  
                  {debate.winner && (
                    <div className="meta-item">
                      <Trophy size={16} />
                      <span>
                        Winner: {debate.winner === 'agent_a' ? 'The Rationalist' : 'The Humanist'}
                      </span>
                    </div>
                  )}
                </div>

                <div className="archive-positions">
                  <div className="position">
                    <span className="position-label">The Rationalist:</span>
                    <span className="position-value">{debate.agent_a_position}</span>
                  </div>
                  <div className="position">
                    <span className="position-label">The Humanist:</span>
                    <span className="position-value">{debate.agent_b_position}</span>
                  </div>
                </div>

                <div className="archive-footer">
                  <span className="view-link">
                    <Eye size={16} />
                    View Debate
                  </span>
                </div>
              </Link>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

export default DebateArchive;
