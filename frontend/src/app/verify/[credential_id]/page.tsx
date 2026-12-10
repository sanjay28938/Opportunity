"use client";

import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import Link from "next/link";
import { AlertTriangle, ArrowRight, CheckCircle2, XCircle } from "lucide-react";
import { portfolioApi } from "@/lib/api";
import { CredentialVerificationResult } from "@/types/project";

export default function VerifyCredentialPage() {
  const params = useParams();
  const credentialId = params.credential_id as string;

  const [result, setResult] = useState<CredentialVerificationResult | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function verify() {
      try {
        setLoading(true);
        const data = await portfolioApi.verifyCredential(credentialId);
        setResult(data);
      } catch (err: any) {
        setError(err.message || "Failed to verify credential.");
      } finally {
        setLoading(false);
      }
    }
    if (credentialId) verify();
  }, [credentialId]);

  return (
    <div className="bg-slate-50 text-slate-900 rounded-2xl p-4 sm:p-6">
      <div className="max-w-3xl mx-auto py-8">
        <div className="text-center mb-10">
          <span className="text-xs uppercase font-extrabold tracking-widest text-indigo-600">
            OpportunityAI Credential Registry
          </span>
          <h1 className="text-3xl font-black mt-2 text-slate-900">Public Credential Verification</h1>
          <p className="text-sm text-slate-500 mt-1">RFC 8785 Canonical JSON &amp; HMAC-SHA256 Authenticity Proof</p>
        </div>

        {loading ? (
          <div className="p-12 text-center bg-white border border-slate-200 rounded-2xl shadow-sm">
            <div className="animate-spin w-8 h-8 border-4 border-indigo-600 border-t-transparent rounded-full mx-auto mb-4" />
            <p className="text-sm text-slate-500">Verifying cryptographic signature and lifecycle status...</p>
          </div>
        ) : error || !result?.exists ? (
          <div className="p-8 bg-rose-50 border border-rose-200 rounded-2xl text-center space-y-4">
            <XCircle className="w-8 h-8 text-rose-600 mx-auto" />
            <h2 className="text-lg font-bold text-rose-800">Invalid or Unrecognized Credential</h2>
            <p className="text-sm text-rose-700">
              {error || result?.status || "The requested credential ID could not be found in the registry."}
            </p>
            <div className="pt-2 flex flex-wrap items-center justify-center gap-3">
              <Link href="/portfolio" className="px-4 py-2 rounded-xl bg-white border border-rose-200 text-xs font-bold text-slate-700 hover:bg-slate-50 transition">
                My Portfolio
              </Link>
              <Link href="/projects" className="px-4 py-2 rounded-xl bg-indigo-600 text-xs font-bold text-white hover:bg-indigo-700 transition">
                Explore Projects
              </Link>
            </div>
          </div>
        ) : (
          <div className="bg-white border border-slate-200 rounded-2xl p-8 shadow-sm">
            {/* Status Header */}
            <div className="flex items-center justify-between pb-6 border-b border-slate-200 mb-6">
              <div>
                <span className="text-xs text-slate-500 block">Verification Status</span>
                <span
                  className={`inline-flex items-center gap-1.5 text-lg font-black uppercase ${
                    result.is_valid ? "text-emerald-700" : "text-amber-700"
                  }`}
                >
                  {result.is_valid ? (
                    <>
                      <CheckCircle2 className="w-5 h-5 text-emerald-600" />
                      <span>Currently Valid</span>
                    </>
                  ) : (
                    <>
                      <AlertTriangle className="w-5 h-5 text-amber-600" />
                      <span>{result.status}</span>
                    </>
                  )}
                </span>
              </div>
              <div className="text-right">
                <span className="text-xs text-slate-500 block">Historical Authenticity</span>
                <span className="text-sm font-bold text-emerald-700">
                  {result.historical_authenticity ? "Verified Non-Tampered" : "Failed Signature"}
                </span>
              </div>
            </div>

            {/* Record Fields */}
            <div className="space-y-4 text-sm">
              <div>
                <span className="text-xs font-semibold text-slate-500 uppercase">Credential URN</span>
                <p className="font-mono text-slate-900 break-all">{result.credential_id}</p>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <span className="text-xs font-semibold text-slate-500 uppercase">Issued Date</span>
                  <p className="text-slate-700">
                    {result.issued_at ? new Date(result.issued_at).toLocaleString() : "N/A"}
                  </p>
                </div>
                <div>
                  <span className="text-xs font-semibold text-slate-500 uppercase">Expires Date</span>
                  <p className="text-slate-700">
                    {result.expires_at ? new Date(result.expires_at).toLocaleString() : "N/A"}
                  </p>
                </div>
              </div>

              <div>
                <span className="text-xs font-semibold text-slate-500 uppercase">Verification Tier</span>
                <p className="text-slate-700">{result.verification_tier || "Standard"}</p>
              </div>

              {result.latest_event_type && (
                <div className="p-4 bg-slate-50 border border-slate-200/80 rounded-xl mt-4">
                  <span className="text-xs font-semibold text-slate-600 uppercase block mb-1">
                    Latest Lifecycle Event: {result.latest_event_type}
                  </span>
                  <p className="text-xs text-slate-600">
                    {result.latest_event_reason || "Standard issuance lifecycle record."}
                  </p>
                </div>
              )}
            </div>

            <div className="mt-8 pt-6 border-t border-slate-200 flex flex-wrap items-center justify-center gap-6">
              <Link href="/portfolio" className="inline-flex items-center gap-1.5 text-sm font-semibold text-slate-700 hover:text-indigo-600">
                <span>View Student Portfolio</span>
              </Link>
              <Link href="/projects" className="inline-flex items-center gap-1.5 text-sm font-semibold text-indigo-600 hover:underline">
                <span>Explore OpportunityAI Projects</span>
                <ArrowRight className="w-4 h-4" />
              </Link>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
