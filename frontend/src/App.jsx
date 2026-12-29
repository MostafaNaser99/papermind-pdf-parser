import { useState } from 'react';
import './App.css';

const API_URL = import.meta.env.VITE_API_URL;

function Header() {
  return (
    <header className="header">
      <a href="/" className="logo">Paper<span>Mind</span></a>
      <a
        href="https://github.com/"
        target="_blank"
        rel="noreferrer"
        className="github-button"
      >
        GitHub ↗
      </a>
    </header>
  );
}

function FileUpload({ file, onFileUpload }) {
  return (
    <div className="upload-section">
      <label htmlFor="pdf-file" className="upload-box">
        <span className="upload-icon">↑</span>
        <strong>
          {file ? file.name : 'Upload a PDF document'}
        </strong>
        <span>Click to browse your files</span>
      </label>

      <input
        id="pdf-file"
        type="file"
        accept=".pdf,application/pdf"
        onChange={(e) => onFileUpload(e.target.files?.[0] || null)}
        hidden
      />
    </div>
  );
}

function QuestionInput({ question,
  setQuestion,
  onAsk,
  loading,
  documentId,
  uploadStatus}) {
  return (
    <form className="question-form" onSubmit={onAsk}>
      <label htmlFor="question">Your question</label>
      <textarea
        id="question"
        placeholder="Ask something about your document..."
        value={question}
        onChange={(e) => setQuestion(e.target.value)}
        rows={3}
      />
      
      <button
        className="ask-button"
        type="submit"
        disabled={
          loading ||
          !documentId ||
          uploadStatus.includes('Uploading') ||
          uploadStatus.includes('Indexing')
        }
      >
        {loading
          ? 'Thinking...'
          : uploadStatus.includes('Uploading')
            ? 'Uploading PDF...'
            : uploadStatus.includes('Indexing')
              ? 'Checking and indexing PDF...'
              : !documentId
                ? 'Upload a PDF to continue'
                : 'Ask question ↗'}
      </button>

    </form>
  );
}


function AnswerPanel({ answer, sources }) {
  return (
    <section className="answer-panel">
      <div className="answer-heading">
        <span className="answer-dot" />
        <h2>Answer</h2>
      </div>

      <p>
        {answer || 'Your answer will appear here once you ask a question.'}
      </p>

      {sources.length > 0 && (
        <div className="sources-section">
          <h3>Sources</h3>

          {sources.map((source) => (
            <div className="source-card" key={source.source_id}>
              <strong>
                Page {source.page} · {source.source_id}
              </strong>

              <p>{source.text}</p>
            </div>
          ))}
        </div>
      )}
    </section>
  );
}


export default function App() {
  const [file, setFile] = useState(null);
  const [question, setQuestion] = useState('');
  const [answer, setAnswer] = useState('');
  const [sources, setSources] = useState([]);
  const [loading, setLoading] = useState(false);
  const [uploadStatus, setUploadStatus] = useState('');
  const [documentId, setDocumentId] = useState(null);

  
  async function handleAsk(e) {
    e.preventDefault();

    if (!file || !documentId) {
      setAnswer('Please upload a PDF document first.');
      return;
    }

    if (!question.trim()) {
      setAnswer('Please enter a question about your document.');
      return;
    }

    setLoading(true);
    setAnswer('');
    setSources([]);

    try {
      const response = await fetch(
        `${API_URL}/api/documents/${documentId}/ask`,
        {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
          },
          body: JSON.stringify({
            question: question.trim(),
          }),
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Something went wrong.');
      }

      setAnswer(data.answer);
      setSources(data.sources || []);

    } catch (error) {
      setAnswer(error.message);

    } finally {
      setLoading(false);
    }
  }


  async function handleFileUpload(selectedFile) {
    if (!selectedFile) return;

    setFile(selectedFile);
    setUploadStatus('Uploading...');
    setDocumentId(null);

    const formData = new FormData();
    formData.append('file', selectedFile);

    try {
      const response = await fetch(
        `${API_URL}/api/upload`,
        {
          method: 'POST',
          body: formData,
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || 'Upload failed');
      }

      setDocumentId(data.document_id);

      setUploadStatus('Indexing PDF...');

      const indexResponse = await fetch(
        `${API_URL}/api/documents/${data.document_id}/index`,
        {
          method: 'POST',
        }
      );

      const indexData = await indexResponse.json();

      if (!indexResponse.ok) {
        throw new Error(indexData.detail || 'PDF indexing failed.');
      }

      setUploadStatus(
        `Ready! ${indexData.total_chunks_stored} chunks indexed.`
      );


    } catch (error) {
      setUploadStatus(error.message);
    }
  }
  

  return (
    <div className="app">
      <Header />

      <main className="main">
        <div className="intro">
          <span className="eyebrow">DOCUMENT INTELLIGENCE</span>
          <h1>Your documents.<br />Your answers.</h1>
          <p>Upload a PDF, ask a question, and find the information you need.</p>
        </div>

        <div className="workspace">
          <div className="section-heading">
            <span className="step">01</span>
            <h2>Add your document</h2>
          </div>

          <FileUpload file={file} onFileUpload={handleFileUpload} />

          <div className="section-heading question-heading">
            <span className="step">02</span>
            <h2>Ask anything</h2>
          </div>

          <QuestionInput
            question={question}
            setQuestion={setQuestion}
            onAsk={handleAsk}
            loading={loading}
            documentId={documentId}
            uploadStatus={uploadStatus}
          />

          <AnswerPanel
            answer={answer}
            sources={sources}
          />
        </div>

        <footer>Built for curious minds.</footer>
      </main>
    </div>
  );
}