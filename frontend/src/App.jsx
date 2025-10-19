import { ChatProvider } from './contexts/ChatContext'
import ChatInterface from './components/ChatInterface'
import ErrorBoundary from './components/ErrorBoundary'
import './App.css'

function App() {
  return (
    <ErrorBoundary>
      <ChatProvider>
        <div className="App">
          <header className="App-header">
            <h1>💬 AI Chat Interface</h1>
          </header>
          <main>
            <ChatInterface />
          </main>
        </div>
      </ChatProvider>
    </ErrorBoundary>
  )
}

export default App
