import { useState, useEffect, useCallback } from 'react';
import { useParams } from 'react-router-dom';
import { debatesAPI, getWebSocketURL } from '../services/api';
import { useWebSocket } from '../hooks/useWebSocket';
import { Brain, Sparkles, ThumbsUp, Trophy } from 'lucide-react';
import './DebateArena.css';

function DebateArena() {
  const { id } = useParams();
  const [debate, setDebate] = useState(null);
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(true);
  const [debateStatus, setDebateStatus] = useState('pending');
  const [voteResults, setVoteResults] = useState(null);
  const [hasVoted, setHasVoted] = useState(false);

  const handleWebSocketMessage = useCallback((data) => {
    console.log('WebSocket message:', data);
    
    if (data.type === 'debate_started') {
      setDebateStatus('in_progress');
    } else if (data.type === 'message') {
      setMessages(prev => [...prev, data.data]);
    } else if (data.type === 'debate_completed') {
      setDebateStatus('completed');
      fetchVoteResults();
    } else if (data.type === 'error') {
      console.error('Debate error:', data.data.message);
    }
  }, []);

  const wsUrl = debateStatus === 'in_progress' ? getWebSocketURL(id) : null;
  const { isConnected } = useWebSocket(wsUrl, handleWebSocketMessage);

  useEffect(() => {
    fetchDebate();
  }, [id]);

  const fetchDebate = async () => {
    try {
      const response = await debatesAPI.getById(id);
      setDebate(response.data);
      setMessages(response.data.messages || []);
      setDebateStatus(response.data.status);
      
      if (response.data.status === 'completed') {
        fetchVoteResults();
      }
    } catch (error) {
      console.error('Error fetching debate:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchVoteResults = async () => {
    try {
      const response = await debatesAPI.getResults(id);
      setVoteResults(response.data);
    } catch (error) {
      console.error('Error fetching vote results:', error);
    }
  };

  const handleVote = async (agent) => {
    if (hasVoted) return;
    
    try {
      const response = await debatesAPI.vote(id, { voted_for: agent });
      setVoteResults(response.data);
      setHasVoted(true);
    } catch (error) {
      console.error('Error voting:', error);
      alert('Error submitting vote. You may have already voted.');
    }
  };

  const getAgentName = (agent) => {
    return agent === 'agent_a' ? 'The Rationalist' : 'The Humanist';
  };

  const getAgentPosition = (agent) => {
    if (!debate) return '';
    return agent === 'agent_a' ? debate.agent_a_position : debate.agent_b_position;
  };

  const getMessageTypeLabel = (type) => {
    const labels = {
      opening_statement: 'Opening Statement',
      argument: 'Argument',
      rebuttal: 'Rebuttal',
      closing_statement: 'Closing Statement'
    };
    return labels[type] || type;
  };

  if (loading) {
    return (
      <div className="debate-arena">
        <div className="container">
          <div className="loading">Loading debate...</div>
        </div>
      </div>
    );
  }

  if (!debate) {
    return (
      <div className="debate-arena">
        <div className="container">
          <div className="error">Debate not found</div>
        </div>
      </div>
    );
  }

  return (
    <div className="debate-arena">
      <div className="container">
        <div className="debate-header">
          <h1 className="debate-topic">{debate.topic.title}</h1>
          <div className="debate-info">
            <span className={`status-badge status-${debateStatus}`}>
              {debateStatus === 'in_progress' && isConnected && '🔴 Live'}
              {debateStatus === 'in_progress' && !isConnected && 'Connecting...'}
              {debateStatus === 'completed' && '✓ Completed'}
              {debateStatus === 'pending' && 'Pending'}
            </span>
          </div>
        </div>

        <div className="agents-display">
          <div className="agent-card agent-a">
            <div className="agent-icon">
              <Brain size={32} />
            </div>
            <h3>{getAgentName('agent_a')}</h3>
            <p className="agent-position">{getAgentPosition('agent_a')}</p>
            <p className="agent-description">Logic-focused, data-driven, analytical</p>
          </div>
          
          <div className="vs-divider">VS</div>
          
          <div className="agent-card agent-b">
            <div className="agent-icon">
              <Sparkles size={32} />
            </div>
            <h3>{getAgentName('agent_b')}</h3>
            <p className="agent-position">{getAgentPosition('agent_b')}</p>
            <p className="agent-description">Ethics-aware, human-focused, empathetic</p>
          </div>
        </div>

        <div className="debate-content">
          {messages.length === 0 && debateStatus === 'pending' && (
            <div className="waiting-message">
              <p>Waiting for debate to start...</p>
            </div>
          )}

          {messages.map((msg, index) => (
            <div
              key={index}
              className={`message message-${msg.agent}`}
            >
              <div className="message-header">
                <span className="agent-name">{getAgentName(msg.agent)}</span>
                <span className="message-type">{getMessageTypeLabel(msg.message_type)}</span>
              </div>
              <div className="message-content">{msg.content}</div>
            </div>
          ))}

          {debateStatus === 'in_progress' && (
            <div className="typing-indicator">
              <span></span>
              <span></span>
              <span></span>
            </div>
          )}
        </div>

        {debateStatus === 'completed' && (
          <div className="voting-section">
            <h2>Who Won the Debate?</h2>
            <p>Cast your vote for the most persuasive argument</p>
            
            <div className="vote-buttons">
              <button
                className={`vote-btn ${hasVoted ? 'disabled' : ''}`}
                onClick={() => handleVote('agent_a')}
                disabled={hasVoted}
              >
                <ThumbsUp size={20} />
                Vote for {getAgentName('agent_a')}
              </button>
              <button
                className={`vote-btn ${hasVoted ? 'disabled' : ''}`}
                onClick={() => handleVote('agent_b')}
                disabled={hasVoted}
              >
                <ThumbsUp size={20} />
                Vote for {getAgentName('agent_b')}
              </button>
            </div>

            {voteResults && (
              <div className="vote-results">
                <h3>
                  <Trophy size={24} />
                  Results
                </h3>
                <div className="results-bars">
                  <div className="result-bar">
                    <div className="result-label">
                      <span>{getAgentName('agent_a')}</span>
                      <span>{voteResults.agent_a_votes} votes</span>
                    </div>
                    <div className="progress-bar">
                      <div
                        className="progress-fill agent-a-fill"
                        style={{
                          width: `${voteResults.total_votes > 0 
                            ? (voteResults.agent_a_votes / voteResults.total_votes) * 100 
                            : 0}%`
                        }}
                      />
                    </div>
                  </div>
                  <div className="result-bar">
                    <div className="result-label">
                      <span>{getAgentName('agent_b')}</span>
                      <span>{voteResults.agent_b_votes} votes</span>
                    </div>
                    <div className="progress-bar">
                      <div
                        className="progress-fill agent-b-fill"
                        style={{
                          width: `${voteResults.total_votes > 0 
                            ? (voteResults.agent_b_votes / voteResults.total_votes) * 100 
                            : 0}%`
                        }}
                      />
                    </div>
                  </div>
                </div>
                {voteResults.winner && (
                  <p className="winner-announcement">
                    🏆 Winner: {getAgentName(voteResults.winner)}
                  </p>
                )}
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
}

export default DebateArena;
