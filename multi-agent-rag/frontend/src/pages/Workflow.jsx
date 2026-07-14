import React, { useState } from 'react';
import UploadCard from '../components/UploadCard';
import ProgressCard from '../components/ProgressCard';
import WorkflowGraph from '../components/WorkflowGraph';
import ChatWindow from '../components/ChatWindow';

export default function Workflow() {
  const [uploadStatus, setUploadStatus] = useState('idle'); // idle, uploading, processing, success, error
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadResult, setUploadResult] = useState(null);
  const [workflowStep, setWorkflowStep] = useState('idle'); // idle, uploading, classifying, indexing, querying, rag, generating, done

  const handleUploadStart = () => {
    setUploadStatus('uploading');
    setUploadProgress(0);
    setWorkflowStep('uploading');
  };

  const handleUploadProgress = (progress) => {
    setUploadProgress(progress);
    if (progress > 50 && workflowStep === 'uploading') {
      setWorkflowStep('classifying');
    }
  };

  const handleUploadComplete = (result) => {
    setUploadStatus('success');
    setUploadResult(result);
    setWorkflowStep('indexing');
    setTimeout(() => {
      setWorkflowStep('done');
    }, 1500);
  };

  const handleUploadError = (error) => {
    setUploadStatus('error');
    console.error("Upload error:", error);
    setWorkflowStep('idle');
  };

  return (
    <div className="max-w-5xl mx-auto pb-20">
      <header className="mb-12 text-center">
        <h1 className="text-4xl md:text-5xl font-bold mb-4 bg-gradient-to-r from-blue-400 to-indigo-500 bg-clip-text text-transparent">
          AI Multi-Agent Workflow
        </h1>
        <p className="text-lg text-slate-400 max-w-2xl mx-auto">
          Orchestrator + Classifier + ChromaDB + NVIDIA RAG
        </p>
      </header>

      <section className="mb-12">
        <div className="bg-slate-800/40 p-1 rounded-2xl">
          <div className="bg-slate-900 rounded-xl p-6 shadow-xl border border-slate-700/50">
            <UploadCard 
              onUploadStart={handleUploadStart}
              onUploadProgress={handleUploadProgress}
              onUploadComplete={handleUploadComplete}
              onUploadError={handleUploadError}
            />
            <ProgressCard 
              status={uploadStatus} 
              progress={uploadProgress} 
              result={uploadResult} 
            />
          </div>
        </div>
      </section>

      <section className="mb-12">
        <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
          <span className="w-8 h-8 rounded-lg bg-blue-500/20 text-blue-400 flex items-center justify-center text-sm font-bold">1</span>
          System Architecture & Live Flow
        </h2>
        <WorkflowGraph activeStep={workflowStep} />
      </section>

      <section>
        <h2 className="text-xl font-semibold mb-6 flex items-center gap-2">
          <span className="w-8 h-8 rounded-lg bg-indigo-500/20 text-indigo-400 flex items-center justify-center text-sm font-bold">2</span>
          Interact with Orchestrator
        </h2>
        <ChatWindow onWorkflowStep={setWorkflowStep} />
      </section>
    </div>
  );
}
