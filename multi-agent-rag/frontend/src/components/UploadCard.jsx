import React, { useCallback } from 'react';
import { useDropzone } from 'react-dropzone';
import { Upload, FileText, CheckCircle, AlertCircle } from 'lucide-react';
import { uploadDocument } from '../services/api';

export default function UploadCard({ onUploadStart, onUploadProgress, onUploadComplete, onUploadError }) {
  const onDrop = useCallback(async (acceptedFiles) => {
    if (acceptedFiles.length === 0) return;
    const file = acceptedFiles[0];
    
    onUploadStart(file);
    try {
      const result = await uploadDocument(file, (progress) => {
        onUploadProgress(progress);
      });
      onUploadComplete(result);
    } catch (error) {
      onUploadError(error.message || 'Upload failed');
    }
  }, [onUploadStart, onUploadProgress, onUploadComplete, onUploadError]);

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/pdf': ['.pdf'],
      'application/vnd.openxmlformats-officedocument.wordprocessingml.document': ['.docx'],
      'text/plain': ['.txt'],
      'text/markdown': ['.md'],
      'text/csv': ['.csv'],
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/vnd.ms-excel': ['.xls'],
      'image/png': ['.png'],
      'image/jpeg': ['.jpg', '.jpeg']
    },
    maxFiles: 1
  });

  return (
    <div 
      {...getRootProps()} 
      className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-all duration-300 ${
        isDragActive ? 'border-blue-500 bg-blue-500/10' : 'border-slate-700 hover:border-slate-500 hover:bg-slate-800/50'
      }`}
    >
      <input {...getInputProps()} />
      <Upload className="w-12 h-12 text-slate-400 mx-auto mb-4" />
      <h3 className="text-xl font-semibold mb-2">Upload Document</h3>
      <p className="text-slate-400 text-sm mb-4">
        Drag & drop or click to select
      </p>
      <div className="flex flex-wrap justify-center gap-2 text-xs text-slate-500 font-medium max-w-[80%] mx-auto">
        <span className="bg-slate-800 px-2 py-1 rounded">PDF</span>
        <span className="bg-slate-800 px-2 py-1 rounded">DOCX</span>
        <span className="bg-slate-800 px-2 py-1 rounded">TXT</span>
        <span className="bg-slate-800 px-2 py-1 rounded">MD</span>
        <span className="bg-slate-800 px-2 py-1 rounded">XLSX</span>
        <span className="bg-slate-800 px-2 py-1 rounded">CSV</span>
        <span className="bg-slate-800 px-2 py-1 rounded">PNG</span>
        <span className="bg-slate-800 px-2 py-1 rounded">JPG</span>
      </div>
    </div>
  );
}
