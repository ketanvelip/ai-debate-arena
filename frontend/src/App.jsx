import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Header from './components/Header';
import Home from './pages/Home';
import TopicSelection from './pages/TopicSelection';
import DebateArena from './pages/DebateArena';
import DebateArchive from './pages/DebateArchive';
import './App.css';

function App() {
  return (
    <Router>
      <div className="app">
        <Header />
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/topics" element={<TopicSelection />} />
          <Route path="/debate/:id" element={<DebateArena />} />
          <Route path="/archive" element={<DebateArchive />} />
        </Routes>
      </div>
    </Router>
  );
}

export default App;
