import React, { useState, useEffect } from 'react';
import QueryInterface from './components/QueryInterface';
import ResultsDisplay from './components/ResultsDisplay';
import DatabaseInfo from './components/DatabaseInfo';
import Header from './components/Header';
import ErrorBoundary from './components/ErrorBoundary';
import { apiService } from './services/apiService';

function App() {
  const [currentQuery, setCurrentQuery] = useState('');
  const [results, setResults] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [queryHistory, setQueryHistory] = useState([]);
  const [databaseInfo, setDatabaseInfo] = useState(null);

  // Load database info on component mount
  useEffect(() => {
    const loadDatabaseInfo = async () => {
      try {
        const info = await apiService.getDatabaseInfo();
        setDatabaseInfo(info);
      } catch (err) {
        console.error('Failed to load database info:', err);
      }
    };

    loadDatabaseInfo();
  }, []);

  const handleQuerySubmit = async (question) => {
    if (!question.trim()) return;

    setLoading(true);
    setError(null);
    setCurrentQuery(question);

    try {
      const result = await apiService.queryDatabase(question);
      
      if (result.status === 'error') {
        setError(result.answer);
        setResults(null);
      } else {
        setResults(result);
        setQueryHistory(prev => [result, ...prev.slice(0, 9)]); // Keep last 10 queries
      }
    } catch (err) {
      setError(err.message || 'An error occurred while processing your query');
      setResults(null);
    } finally {
      setLoading(false);
    }
  };

  const handleExampleQuery = (exampleQuestion) => {
    handleQuerySubmit(exampleQuestion);
  };

  const handleClearResults = () => {
    setResults(null);
    setError(null);
    setCurrentQuery('');
  };

  return (
    <ErrorBoundary>
      <div className="min-h-screen bg-gray-50">
        <Header />
        
        <main className="container mx-auto px-4 py-8">
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
            {/* Query Interface - Left Column */}
            <div className="lg:col-span-2">
              <QueryInterface
                onQuerySubmit={handleQuerySubmit}
                onExampleQuery={handleExampleQuery}
                loading={loading}
                currentQuery={currentQuery}
                onClearResults={handleClearResults}
              />
              
              {/* Results Display */}
              <div className="mt-8">
                <ResultsDisplay
                  results={results}
                  loading={loading}
                  error={error}
                  queryHistory={queryHistory}
                />
              </div>
            </div>

            {/* Database Info - Right Column */}
            <div className="lg:col-span-1">
              <DatabaseInfo databaseInfo={databaseInfo} />
            </div>
          </div>
        </main>
      </div>
    </ErrorBoundary>
  );
}

export default App;
