import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { topicsAPI, debatesAPI } from '../services/api';
import { Plus, Search, Sparkles } from 'lucide-react';
import './TopicSelection.css';

function TopicSelection() {
  const [topics, setTopics] = useState([]);
  const [loading, setLoading] = useState(true);
  const [showCreateForm, setShowCreateForm] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [newTopic, setNewTopic] = useState({
    title: '',
    description: '',
    category: 'Technology & Ethics'
  });
  const navigate = useNavigate();

  const categories = [
    'Technology & Ethics',
    'Politics & Society',
    'Science & Philosophy',
    'Business & Economics',
    'Culture & Entertainment'
  ];

  useEffect(() => {
    fetchTopics();
  }, []);

  const fetchTopics = async () => {
    try {
      const response = await topicsAPI.getAll();
      setTopics(response.data);
    } catch (error) {
      console.error('Error fetching topics:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTopic = async (e) => {
    e.preventDefault();
    try {
      await topicsAPI.create(newTopic);
      setNewTopic({ title: '', description: '', category: 'Technology & Ethics' });
      setShowCreateForm(false);
      fetchTopics();
    } catch (error) {
      console.error('Error creating topic:', error);
      alert('Error creating topic. Please try again.');
    }
  };

  const handleStartDebate = async (topicId) => {
    try {
      const response = await debatesAPI.create({ topic_id: topicId });
      const debateId = response.data.id;
      await debatesAPI.start(debateId);
      navigate(`/debate/${debateId}`);
    } catch (error) {
      console.error('Error starting debate:', error);
      alert('Error starting debate. Please try again.');
    }
  };

  const filteredTopics = topics.filter(topic =>
    topic.title.toLowerCase().includes(searchQuery.toLowerCase()) ||
    topic.description?.toLowerCase().includes(searchQuery.toLowerCase())
  );

  return (
    <div className="topic-selection">
      <div className="container">
        <div className="page-header">
          <h1>Choose a Debate Topic</h1>
          <p>Select from existing topics or create your own</p>
        </div>

        <div className="actions-bar">
          <div className="search-box">
            <Search size={20} />
            <input
              type="text"
              placeholder="Search topics..."
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
            />
          </div>
          <button
            className="btn btn-primary"
            onClick={() => setShowCreateForm(!showCreateForm)}
          >
            <Plus size={20} />
            Create Topic
          </button>
        </div>

        {showCreateForm && (
          <div className="create-form-container">
            <form onSubmit={handleCreateTopic} className="create-form">
              <h3>Create New Topic</h3>
              <div className="form-group">
                <label>Topic Title *</label>
                <input
                  type="text"
                  value={newTopic.title}
                  onChange={(e) => setNewTopic({ ...newTopic, title: e.target.value })}
                  placeholder="e.g., Should AI replace human judges in courts?"
                  required
                  minLength={10}
                />
              </div>
              <div className="form-group">
                <label>Description</label>
                <textarea
                  value={newTopic.description}
                  onChange={(e) => setNewTopic({ ...newTopic, description: e.target.value })}
                  placeholder="Provide additional context (optional)"
                  rows={3}
                />
              </div>
              <div className="form-group">
                <label>Category</label>
                <select
                  value={newTopic.category}
                  onChange={(e) => setNewTopic({ ...newTopic, category: e.target.value })}
                >
                  {categories.map(cat => (
                    <option key={cat} value={cat}>{cat}</option>
                  ))}
                </select>
              </div>
              <div className="form-actions">
                <button type="submit" className="btn btn-primary">
                  Create & Start Debate
                </button>
                <button
                  type="button"
                  className="btn btn-secondary"
                  onClick={() => setShowCreateForm(false)}
                >
                  Cancel
                </button>
              </div>
            </form>
          </div>
        )}

        {loading ? (
          <div className="loading">Loading topics...</div>
        ) : (
          <div className="topics-grid">
            {filteredTopics.map((topic) => (
              <div key={topic.id} className="topic-card">
                <div className="topic-header">
                  <span className="topic-category">{topic.category || 'General'}</span>
                </div>
                <h3 className="topic-title">{topic.title}</h3>
                {topic.description && (
                  <p className="topic-description">{topic.description}</p>
                )}
                <button
                  className="btn btn-primary btn-start"
                  onClick={() => handleStartDebate(topic.id)}
                >
                  <Sparkles size={18} />
                  Start Debate
                </button>
              </div>
            ))}
          </div>
        )}

        {!loading && filteredTopics.length === 0 && (
          <div className="empty-state">
            <p>No topics found. Create one to get started!</p>
          </div>
        )}
      </div>
    </div>
  );
}

export default TopicSelection;
