import React, { useState, useEffect } from 'react';
import { Send, Loader2, RefreshCw, Lightbulb } from 'lucide-react';
import { apiService } from '../services/apiService';

const QueryInterface = ({ 
  onQuerySubmit, 
  onExampleQuery, 
  loading, 
  currentQuery, 
  onClearResults 
}) => {
  const [question, setQuestion] = useState('');
  const [exampleQueries, setExampleQueries] = useState([]);

  useEffect(() => {
    const loadExamples = async () => {
      try {
        const examples = await apiService.getExampleQueries();
        setExampleQueries(examples);
      } catch (error) {
        console.error('Failed to load example queries:', error);
      }
    };

    loadExamples();
  }, []);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (question.trim() && !loading) {
      onQuerySubmit(question.trim());
      setQuestion('');
    }
  };

  const handleExampleClick = (example) => {
    setQuestion(example);
    onExampleQuery(example);
  };

  const handleClear = () => {
    setQuestion('');
    onClearResults();
  };

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
      <div className="flex items-center justify-between mb-6">
        <h2 className="text-xl font-semibold text-gray-900">
          Ask a Question
        </h2>
        {currentQuery && (
          <button
            onClick={handleClear}
            className="flex items-center space-x-2 px-3 py-1 text-sm text-gray-600 hover:text-gray-800 transition-colors"
          >
            <RefreshCw className="w-4 h-4" />
            <span>Clear</span>
          </button>
        )}
      </div>

      <form onSubmit={handleSubmit} className="space-y-4">
        <div className="relative">
          <textarea
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask a question about your operational data... (e.g., 'Which department has the highest unresolved issues?')"
            className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent resize-none"
            rows={3}
            disabled={loading}
          />
          <div className="absolute bottom-3 right-3">
            <button
              type="submit"
              disabled={!question.trim() || loading}
              className={`flex items-center space-x-2 px-4 py-2 rounded-lg font-medium transition-all ${
                !question.trim() || loading
                  ? 'bg-gray-100 text-gray-400 cursor-not-allowed'
                  : 'bg-primary-500 text-white hover:bg-primary-600 shadow-sm hover:shadow-md'
              }`}
            >
              {loading ? (
                <Loader2 className="w-4 h-4 animate-spin" />
              ) : (
                <Send className="w-4 h-4" />
              )}
              <span>{loading ? 'Processing...' : 'Ask'}</span>
            </button>
          </div>
        </div>
      </form>

      {/* Example Queries */}
      {exampleQueries.length > 0 && (
        <div className="mt-8">
          <div className="flex items-center space-x-2 mb-4">
            <Lightbulb className="w-5 h-5 text-yellow-500" />
            <h3 className="text-lg font-medium text-gray-900">
              Example Questions
            </h3>
          </div>
          
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {exampleQueries.slice(0, 6).map((example, index) => (
              <button
                key={index}
                onClick={() => handleExampleClick(example)}
                disabled={loading}
                className={`text-left p-3 rounded-lg border transition-all ${
                  loading
                    ? 'border-gray-200 text-gray-400 cursor-not-allowed'
                    : 'border-gray-200 text-gray-700 hover:border-primary-300 hover:bg-primary-50 hover:text-primary-700'
                }`}
              >
                <div className="text-sm font-medium">{example}</div>
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Current Query Display */}
      {currentQuery && (
        <div className="mt-6 p-4 bg-gray-50 rounded-lg border">
          <div className="text-sm font-medium text-gray-700 mb-1">
            Current Query:
          </div>
          <div className="text-sm text-gray-600">{currentQuery}</div>
        </div>
      )}
    </div>
  );
};

export default QueryInterface;
