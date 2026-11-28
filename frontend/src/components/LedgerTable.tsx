"use client";

import React from "react";
import { FileText, Download, CheckCircle, Clock } from "lucide-react";

interface LedgerTableProps {
  transactions: any[];
}

export const LedgerTable: React.FC<LedgerTableProps> = ({ transactions }) => {
  if (!transactions || transactions.length === 0) {
    return (
      <div className="glass-panel rounded-2xl p-6 text-center text-slate-500">
        <Clock className="w-8 h-8 mx-auto mb-2 text-slate-600" />
        <p className="text-xs">No executed transactions in current session.</p>
      </div>
    );
  }

  return (
    <div className="glass-panel rounded-2xl p-6 shadow-2xl overflow-hidden">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-sm font-semibold tracking-wider uppercase text-slate-300">
          Double-Entry Ledger Audit Trail
        </h3>
        <span className="text-xs text-emerald-400 font-mono bg-emerald-500/10 px-2 py-0.5 rounded border border-emerald-500/20">
          Live Synced ({transactions.length})
        </span>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full text-left text-xs">
          <thead>
            <tr className="border-b border-slate-800 text-slate-400 font-mono text-[11px]">
              <th className="pb-3 font-medium">Txn ID</th>
              <th className="pb-3 font-medium">Counterparty</th>
              <th className="pb-3 font-medium">Type</th>
              <th className="pb-3 font-medium">Amount</th>
              <th className="pb-3 font-medium">Mode</th>
              <th className="pb-3 font-medium">Invoice / Document</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-800/60 font-mono text-slate-300">
            {transactions.map((tx) => (
              <tr key={tx.transaction_id} className="hover:bg-slate-800/30 transition-colors">
                <td className="py-3 text-slate-400">{tx.transaction_id}</td>
                <td className="py-3 font-semibold text-slate-200">{tx.counterparty}</td>
                <td className="py-3 text-[11px] text-emerald-400">{tx.transaction_type}</td>
                <td className="py-3 font-bold text-white">₹{tx.amount?.toFixed(2)}</td>
                <td className="py-3 text-slate-400">{tx.payment_mode}</td>
                <td className="py-3">
                  {tx.invoice_number ? (
                    <a
                      href={`/api/v1/ledger/invoice/${tx.invoice_number}/pdf`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md bg-slate-800 hover:bg-slate-700 text-emerald-400 text-[11px] transition-all"
                    >
                      <Download className="w-3 h-3" />
                      <span>{tx.invoice_number}.pdf</span>
                    </a>
                  ) : (
                    <span className="text-slate-500 text-[11px]">Grievance Filed</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};
