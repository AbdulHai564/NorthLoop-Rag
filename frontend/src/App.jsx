import { useState, useRef, useEffect } from 'react'
import './App.css'

const API_URL = import.meta.env.VITE_API_URL || 'https://rag-project-aca3163b.fastapicloud.dev/chat'

const SUGGESTED = [
  'What is the refund policy?',
  'How much does each plan cost?',
  'What are the limits of the free trial?',
  'How do I reset my password?',
  'How do I turn on two-factor authentication?',
  'How do I export my data?',
  'How do I cancel my subscription?',
  'How do I upgrade my plan?',
]

function parseAnswer(raw) {
  const idx = raw.indexOf('Sources:')
  if (idx === -1) return { text: raw, sources: [] }
  const text = raw.slice(0, idx).trim()
  const sources = raw.slice(idx + 8).split(',').map(s => s.trim()).filter(Boolean)
  return { text, sources }
}

export default function App() {
  const [messages, setMessages] = useState([])
  const [chatId, setChatId] = useState(() => crypto.randomUUID())
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const bottomRef = useRef(null)

  function newChat() {
    setChatId(crypto.randomUUID())
    setMessages([])
    setInput('')
  }

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  async function ask(question) {
    const q = question.trim()
    if (!q || loading) return
    setMessages(m => [...m, { role: 'user', text: q }])
    setInput('')
    setLoading(true)
    try {
      const res = await fetch(API_URL, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question: q, chat_id: chatId }),
      })
      if (!res.ok) throw new Error(res.status === 429 ? 'rate' : 'api')
      const data = await res.json()
      const { text, sources } = parseAnswer(data.final_result || "I don't know.")
      setMessages(m => [...m, { role: 'assistant', text, sources }])
    } catch (e) {
      const text = e.message === 'rate'
        ? 'Too many questions too fast - the API allows 5 per minute. Wait a few seconds and try again.'
        : 'Something went wrong reaching the API. Make sure the backend is running on port 8000 and try again.'
      setMessages(m => [...m, { role: 'assistant', text, sources: [] }])
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="app">
      <header className="header">
        <h1>Northloop Support</h1>
        <p>Answers straight from Northloop's own docs - pricing, refunds, trials and more.</p>
      <button className="chip" onClick={newChat}>New chat</button>
      </header>
      <main className="chat">
        {messages.length === 0 && (
          <div className="empty"><p>Ask anything about Northloop, or tap a question below.</p></div>
        )}
        {messages.map((m, i) => (
          <div key={i} className={`msg ${m.role}`}>
            <div className="bubble">
              <p>{m.text}</p>
              {m.sources && m.sources.length > 0 && (
                <div className="sources">
                  {m.sources.map(s => <span key={s} className="source">{s}</span>)}
                </div>
              )}
            </div>
          </div>
        ))}
        {loading && (
          <div className="msg assistant"><div className="bubble thinking">Thinking...</div></div>
        )}
        <div ref={bottomRef} />
      </main>
      <div className="chips">
        {SUGGESTED.map(q => (
          <button key={q} className="chip" onClick={() => ask(q)} disabled={loading}>{q}</button>
        ))}
      </div>
      <form className="composer" onSubmit={e => { e.preventDefault(); ask(input) }}>
        <input value={input} onChange={e => setInput(e.target.value)} placeholder="Ask about Northloop..." maxLength={500} disabled={loading} />
        <button type="submit" disabled={loading || !input.trim()}>Send</button>
      </form>
    </div>
  )
}
