import { createRoot } from 'react-dom/client'
import App from './App.jsx'
import './styles.css'

// StrictMode is intentionally omitted: its double-mount in development opens
// and immediately closes the WebSocket, which would spam the room with
// join/leave notices.
createRoot(document.getElementById('root')).render(<App />)
