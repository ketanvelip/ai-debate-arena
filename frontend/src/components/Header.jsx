import { Link } from 'react-router-dom';
import { MessageSquare, Home, List, Archive } from 'lucide-react';
import './Header.css';

function Header() {
  return (
    <header className="header">
      <div className="container">
        <div className="header-content">
          <Link to="/" className="logo">
            <MessageSquare size={32} />
            <span>AI Debate Arena</span>
          </Link>
          
          <nav className="nav">
            <Link to="/" className="nav-link">
              <Home size={20} />
              <span>Home</span>
            </Link>
            <Link to="/topics" className="nav-link">
              <List size={20} />
              <span>Topics</span>
            </Link>
            <Link to="/archive" className="nav-link">
              <Archive size={20} />
              <span>Archive</span>
            </Link>
          </nav>
        </div>
      </div>
    </header>
  );
}

export default Header;
