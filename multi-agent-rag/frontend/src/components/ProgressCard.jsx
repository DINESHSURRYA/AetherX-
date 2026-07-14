import React from 'react';
import { motion } from 'framer-motion';
import { CheckCircle2, Loader2 } from 'lucide-react';

export default function ProgressCard({ status, progress, result }) {
  if (status === 'idle') return null;

  return (
    <motion.div 
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      className="mt-6 bg-slate-800/80 rounded-xl p-6 border border-slate-700 backdrop-blur-sm"
    >
      <div className="flex items-center gap-4 mb-4">
        {status === 'uploading' || status === 'processing' ? (
          <Loader2 className="w-6 h-6 text-blue-400 animate-spin" />
        ) : (
          <CheckCircle2 className="w-6 h-6 text-green-400" />
        )}
        <h4 className="text-lg font-medium text-white">
          {status === 'uploading' && 'Uploading Document...'}
          {status === 'processing' && 'Processing & Indexing...'}
          {status === 'success' && 'Document Ready!'}
          {status === 'error' && 'Upload Failed'}
        </h4>
      </div>

      {(status === 'uploading' || status === 'processing') && (
        <div className="w-full bg-slate-700 rounded-full h-2 mb-2 overflow-hidden">
          <motion.div 
            className="bg-blue-500 h-2 rounded-full" 
            initial={{ width: 0 }}
            animate={{ width: `${progress}%` }}
            transition={{ duration: 0.3 }}
          />
        </div>
      )}

      {status === 'success' && result && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mt-4">
          <div className="bg-slate-900/50 p-3 rounded-lg">
            <div className="text-xs text-slate-400 mb-1">File Name</div>
            <div className="text-sm font-medium truncate" title={result.filename}>{result.filename}</div>
          </div>
          <div className="bg-slate-900/50 p-3 rounded-lg">
            <div className="text-xs text-slate-400 mb-1">Category</div>
            <div className="text-sm font-medium text-blue-400">{result.category}</div>
          </div>
          <div className="bg-slate-900/50 p-3 rounded-lg">
            <div className="text-xs text-slate-400 mb-1">Estimated Pages</div>
            <div className="text-sm font-medium">{result.pages}</div>
          </div>
          <div className="bg-slate-900/50 p-3 rounded-lg">
            <div className="text-xs text-slate-400 mb-1">Chunks Indexed</div>
            <div className="text-sm font-medium">{result.chunks}</div>
          </div>
        </div>
      )}
    </motion.div>
  );
}
