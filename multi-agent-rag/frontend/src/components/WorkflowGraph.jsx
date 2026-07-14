import React from 'react';
import { motion } from 'framer-motion';
import { Bot, FileStack, Database, Sparkles, User, ArrowRight } from 'lucide-react';

const Node = ({ icon: Icon, title, subtitle, isActive, isSuccess, className }) => (
  <motion.div
    animate={{ 
      scale: isActive ? 1.05 : 1,
      borderColor: isActive ? '#3b82f6' : isSuccess ? '#10b981' : '#334155'
    }}
    className={`relative flex flex-col items-center p-4 rounded-xl border-2 bg-slate-800/80 backdrop-blur z-10 w-40 text-center ${className} transition-colors`}
  >
    <div className={`p-3 rounded-full mb-3 ${isActive ? 'bg-blue-500/20 text-blue-400' : isSuccess ? 'bg-green-500/20 text-green-400' : 'bg-slate-700 text-slate-300'}`}>
      <Icon className="w-6 h-6" />
    </div>
    <h3 className="font-semibold text-sm mb-1">{title}</h3>
    <p className="text-xs text-slate-400">{subtitle}</p>
    
    {isActive && (
      <span className="absolute -top-1 -right-1 flex h-3 w-3">
        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75"></span>
        <span className="relative inline-flex rounded-full h-3 w-3 bg-blue-500"></span>
      </span>
    )}
  </motion.div>
);

const Connection = ({ active }) => (
  <div className="flex-1 flex items-center justify-center h-full min-h-[40px] px-2 text-slate-600">
    <ArrowRight className={`w-5 h-5 transition-colors duration-500 ${active ? 'text-blue-500 animate-pulse' : ''}`} />
  </div>
);

export default function WorkflowGraph({ activeStep }) {
  // activeStep: 'idle', 'uploading', 'classifying', 'indexing', 'querying', 'rag', 'generating', 'done'
  
  return (
    <div className="bg-slate-900/50 rounded-2xl p-8 border border-slate-800 overflow-x-auto my-8">
      <div className="flex flex-col items-center min-w-[800px]">
        
        {/* Top Row: User -> Orchestrator -> Classifier */}
        <div className="flex items-center justify-center w-full mb-12">
          <Node 
            icon={User} 
            title="User" 
            subtitle="Input" 
            isSuccess={activeStep !== 'idle'} 
          />
          <Connection active={['uploading', 'querying'].includes(activeStep)} />
          <Node 
            icon={Bot} 
            title="Orchestrator" 
            subtitle="Master Agent" 
            isActive={['uploading', 'querying', 'generating'].includes(activeStep)}
            isSuccess={['classifying', 'indexing', 'rag', 'done'].includes(activeStep)}
          />
          <Connection active={['classifying', 'rag'].includes(activeStep)} />
          <Node 
            icon={FileStack} 
            title="Classifier" 
            subtitle="RAG Agent" 
            isActive={['classifying', 'rag'].includes(activeStep)}
            isSuccess={['indexing', 'generating', 'done'].includes(activeStep)}
          />
        </div>

        {/* Middle Row: ChromaDB */}
        <div className="flex flex-col items-center relative w-full mb-12">
          <div className="absolute top-0 w-full flex justify-center -mt-8">
             <div className={`w-px h-8 transition-colors duration-500 ${['indexing', 'rag'].includes(activeStep) ? 'bg-blue-500' : 'bg-slate-700'}`} />
          </div>
          <Node 
            icon={Database} 
            title="ChromaDB" 
            subtitle="Vector Store" 
            isActive={['indexing', 'rag'].includes(activeStep)}
            isSuccess={['querying', 'generating', 'done'].includes(activeStep)}
            className="w-64"
          />
          <div className="flex justify-between w-64 mt-4 px-4 text-xs text-slate-500">
             <span>resume_col</span>
             <span>invoice_col</span>
             <span>research_col</span>
          </div>
        </div>

        {/* Bottom Row: LLM */}
        <div className="flex items-center justify-center w-full">
           <div className="flex flex-col items-center relative">
              <div className={`w-px h-8 transition-colors duration-500 ${['generating'].includes(activeStep) ? 'bg-blue-500' : 'bg-slate-700'}`} />
              <Node 
                icon={Sparkles} 
                title="NVIDIA LLM" 
                subtitle="Inference API" 
                isActive={activeStep === 'generating'}
                isSuccess={activeStep === 'done'}
              />
           </div>
        </div>

      </div>
    </div>
  );
}
