import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { debatesAPI } from '../services/api';
import { Play, TrendingUp, Users } from 'lucide-react';
import './Home.css';

function Home() {
  const [recentDebates, setRecentDebates] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchRecentDebates();
  }, []);

  const fetchRecentDebates = async () => {
    try {
      const response = await debatesAPI.getAll({ limit: 3, status: 'completed' });
      setRecentDebates(response.data);
    } catch (error) {
      console.error('Error fetching debates:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="home">
      <section className="hero">
        <div className="container">
          <div className="hero-content">
            <h1 className="hero-title">
              Watch AI Agents Debate
              <span className="gradient-text"> In Real-Time</span>
            </h1>
            <p className="hero-subtitle">
              Two AI personalities with opposing viewpoints engage in structured debates
              on topics you choose. Vote for the winner!
            </p>
            <div className="hero-actions">
              <Link to="/topics" className="btn btn-primary btn-large">
                <Play size={20} />
                Start a Debate
              </Link>
              <Link to="/archive" className="btn btn-secondary btn-large">
                View Archive
              </Link>
            </div>
          </div>
        </div>
      </section>

      <section className="features">
        <div className="container">
          <h2 className="section-title">How It Works</h2>
          <div className="features-grid">
            <div className="feature-card">
              <div className="feature-icon">
                <TrendingUp size={32} />
              </div>
              <h3>Choose a Topic</h3>
              <p>Select from trending topics or submit your own debate question</p>
            </div>
            <div className="feature-card">
              <div className="feature-icon">
                <Users size={32} />
              </div>
              <h3>Watch the Debate</h3>
              <p>Two AI agents with distinct personalities argue opposing viewpoints in real-time</p>
            </div>
            <div className="feature-card">
              <div className="feature-icon">
                <Play size={32} />
              </div>
              <h3>Vote & Engage</h3>
              <p>Cast your vote for the most persuasive argument and see the results</p>
            </div>
          </div>
        </div>
      </section>

      {!loading && recentDebates.length > 0 && (
        <section className="recent-debates">
          <div className="container">
            <h2 className="section-title">Recent Debates</h2>
            <div className="debates-grid">
              {recentDebates.map((debate) => (
                <Link
                  key={debate.id}
                  to={`/debate/${debate.id}`}
                  className="debate-card"
                >
                  <h3>{debate.topic.title}</h3>
                  <div className="debate-meta">
                    <span className="badge">{debate.topic.category || 'General'}</span>
                    <span className="status">Completed</span>
                  </div>
                </Link>
              ))}
            </div>
          </div>
        </section>
      )}
    </div>
  );
}

export default Home;
