"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { authApi, recruitmentApi } from "@/lib/api";
import { getUser, clearSession, enforceRoleAccess } from "@/lib/auth";
import Card from "@/components/ui/Card";
import Button from "@/components/ui/Button";
import {
  Briefcase,
  Users,
  CheckCircle,
  Calendar,
  Plus,
  ArrowRight,
  Building2,
  Clock,
  ExternalLink,
  GraduationCap,
  Sparkles,
  LogOut,
  ChevronRight,
  ShieldCheck,
  Globe,
} from "lucide-react";

export default function HRDashboardPage() {
  const router = useRouter();
  const [user, setUser] = useState<any>(null);
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!enforceRoleAccess(router, ["hr", "head_admin"])) return;
    const u = getUser();
    setUser(u);

    const fetchDashboard = async () => {
      try {
        setLoading(true);
        const res = await recruitmentApi.getHRDashboard();
        setData(res);
      } catch (err: any) {
        setError(err.message || "Failed to load recruiter dashboard");
      } finally {
        setLoading(false);
      }
    };

    fetchDashboard();
  }, [router]);

  const handleLogout = async () => {
    try {
      await authApi.logout();
    } catch {
      // Clear local session even if server token already expired
    }
    clearSession();
    router.push("/login");
  };

  if (loading) {
    return (
      <div className="max-w-6xl mx-auto my-12 px-4">
        <div className="animate-pulse space-y-6">
          <div className="h-10 bg-slate-200 rounded w-1/3"></div>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
            {[1, 2, 3, 4].map((i) => (
              <div key={i} className="h-28 bg-slate-100 rounded-xl"></div>
            ))}
          </div>
          <div className="h-64 bg-slate-100 rounded-xl"></div>
        </div>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto my-8 px-4 space-y-8">
      {/* Top Banner */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-6 border-b border-slate-200">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-indigo-50 text-indigo-700 border border-indigo-100">
              Verified Recruiter
            </span>
            <span className="text-xs text-slate-500">• OpportunityAI Campus Network</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight mt-1">
            Recruitment Command Center
          </h1>
          <p className="text-sm text-slate-600 mt-1">
            Discover, evaluate, and shortlist verified student talent from partner institutions.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <Link href="/hr/requests/new">
            <Button variant="primary" size="md" leftIcon={<Plus className="w-4 h-4" />}>
              Create Recruitment Request
            </Button>
          </Link>
          <Button
            variant="ghost"
            size="md"
            className="text-slate-500 hover:text-slate-800"
            onClick={handleLogout}
            leftIcon={<LogOut className="w-4 h-4" />}
          >
            Sign Out
          </Button>
        </div>
      </div>

      {error && (
        <div className="p-4 rounded-xl bg-rose-50 border border-rose-200 text-rose-700 text-sm">
          {error}
        </div>
      )}

      {/* Metrics Row */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <Card className="border-slate-200/90 shadow-2xs hover:border-indigo-200 transition-all">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-xl bg-indigo-50 text-indigo-600 flex items-center justify-center">
              <Briefcase className="w-5 h-5" />
            </div>
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">Active Job Drives</p>
              <p className="text-2xl font-black text-slate-900 mt-0.5">{data?.active_requests_count ?? 0}</p>
            </div>
          </div>
        </Card>

        <Card className="border-slate-200/90 shadow-2xs hover:border-emerald-200 transition-all">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-xl bg-emerald-50 text-emerald-600 flex items-center justify-center">
              <Users className="w-5 h-5" />
            </div>
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">Shortlisted Talent</p>
              <p className="text-2xl font-black text-slate-900 mt-0.5">{data?.total_shortlisted_candidates ?? 0}</p>
            </div>
          </div>
        </Card>

        <Card className="border-slate-200/90 shadow-2xs hover:border-purple-200 transition-all">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-xl bg-purple-50 text-purple-600 flex items-center justify-center">
              <CheckCircle className="w-5 h-5" />
            </div>
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">Assessments Sent</p>
              <p className="text-2xl font-black text-slate-900 mt-0.5">{data?.assessments_conducted ?? 0}</p>
            </div>
          </div>
        </Card>

        <Card className="border-slate-200/90 shadow-2xs hover:border-amber-200 transition-all">
          <div className="flex items-center gap-3">
            <div className="w-11 h-11 rounded-xl bg-amber-50 text-amber-600 flex items-center justify-center">
              <Calendar className="w-5 h-5" />
            </div>
            <div>
              <p className="text-xs font-semibold uppercase tracking-wider text-slate-500">Interviews Scheduled</p>
              <p className="text-2xl font-black text-slate-900 mt-0.5">{data?.interviews_scheduled ?? 0}</p>
            </div>
          </div>
        </Card>
      </div>

      {/* Active Recruitment Requests Section */}
      <div className="space-y-4">
        <div className="flex items-center justify-between">
          <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
            <Briefcase className="w-5 h-5 text-indigo-600" />
            <span>Active Recruitment Drives</span>
          </h2>
          <Link href="/hr/requests/new" className="text-xs font-bold text-indigo-600 hover:text-indigo-800 flex items-center gap-1">
            + Create New Drive
          </Link>
        </div>

        {(!data?.recent_requests || data.recent_requests.length === 0) ? (
          <Card className="text-center py-12 border-dashed border-2 border-slate-200">
            <div className="w-12 h-12 rounded-2xl bg-indigo-50 text-indigo-600 flex items-center justify-center mx-auto mb-3">
              <Sparkles className="w-6 h-6" />
            </div>
            <h3 className="text-base font-bold text-slate-900">No recruitment requests yet</h3>
            <p className="text-xs text-slate-500 max-w-sm mx-auto mt-1 mb-4">
              Post a job description with college scope targeting to match against verified student skill profiles.
            </p>
            <Link href="/hr/requests/new">
              <Button variant="primary" size="sm" leftIcon={<Plus className="w-4 h-4" />}>
                Post First Job Drive
              </Button>
            </Link>
          </Card>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {data.recent_requests.map((req: any) => (
              <Card key={req.id} className="border-slate-200 hover:shadow-md transition-all flex flex-col justify-between">
                <div>
                  <div className="flex items-start justify-between gap-2 mb-2">
                    <span className="px-2 py-0.5 rounded text-[11px] font-bold uppercase tracking-wider bg-slate-100 text-slate-700">
                      {req.employment_type.replace('_', ' ')}
                    </span>

                    {req.college_scope === "specific" ? (
                      <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-50 text-amber-800 border border-amber-200 flex items-center gap-1">
                        <GraduationCap className="w-3.5 h-3.5" />
                        <span>Campus Drive: {req.target_college_name || "Target College"}</span>
                      </span>
                    ) : (
                      <span className="px-2.5 py-0.5 rounded-full text-xs font-bold bg-emerald-50 text-emerald-800 border border-emerald-200 inline-flex items-center gap-1">
                        <Globe className="w-3.5 h-3.5" />
                        <span>All Partner Institutions</span>
                      </span>
                    )}
                  </div>

                  <h3 className="text-lg font-bold text-slate-900 hover:text-indigo-600 transition-colors">
                    <Link href={`/hr/requests/${req.id}`}>
                      {req.title}
                    </Link>
                  </h3>
                  <p className="text-xs text-slate-500 line-clamp-2 mt-1 mb-3">
                    {req.description}
                  </p>

                  <div className="flex flex-wrap gap-1.5 mb-4">
                    {req.required_skills?.slice(0, 4).map((s: string, idx: number) => (
                      <span key={idx} className="px-2 py-0.5 bg-indigo-50/70 text-indigo-700 rounded text-[11px] font-medium border border-indigo-100">
                        {s}
                      </span>
                    ))}
                    {req.required_skills?.length > 4 && (
                      <span className="px-1.5 py-0.5 text-slate-400 text-[11px]">
                        +{req.required_skills.length - 4} more
                      </span>
                    )}
                  </div>
                </div>

                <div className="pt-3 border-t border-slate-100 flex items-center justify-between">
                  <span className="text-xs text-slate-400 flex items-center gap-1">
                    <Clock className="w-3.5 h-3.5" />
                    Deadline: {req.deadline || "Open"}
                  </span>

                  <Link href={`/hr/requests/${req.id}`}>
                    <Button variant="outline" size="sm" rightIcon={<ArrowRight className="w-3.5 h-3.5" />}>
                      View Matches &amp; Shortlist
                    </Button>
                  </Link>
                </div>
              </Card>
            ))}
          </div>
        )}
      </div>

      {/* Submitted Shortlists Section */}
      <div className="space-y-4 pt-4">
        <h2 className="text-lg font-bold text-slate-900 flex items-center gap-2">
          <ShieldCheck className="w-5 h-5 text-indigo-600" />
          <span>Candidate Shortlist Governance</span>
        </h2>

        {(!data?.pending_shortlists || data.pending_shortlists.length === 0) ? (
          <p className="text-xs text-slate-400 italic">No shortlists currently awaiting admin review.</p>
        ) : (
          <div className="overflow-x-auto rounded-xl border border-slate-200 bg-white">
            <table className="w-full text-left text-xs text-slate-600">
              <thead className="bg-slate-50 border-b border-slate-200 text-slate-700 font-bold uppercase tracking-wider text-[10px]">
                <tr>
                  <th className="py-3 px-4">Drive Title</th>
                  <th className="py-3 px-4">Scope</th>
                  <th className="py-3 px-4">Candidates</th>
                  <th className="py-3 px-4">Status</th>
                  <th className="py-3 px-4">Submitted At</th>
                  <th className="py-3 px-4 text-right">Action</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {data.pending_shortlists.map((sl: any) => (
                  <tr key={sl.id} className="hover:bg-slate-50/50">
                    <td className="py-3 px-4 font-bold text-slate-900">{sl.job_title}</td>
                    <td className="py-3 px-4">
                      {sl.college_scope === "specific" ? (
                        <span className="text-amber-800 font-semibold">{sl.target_college_name || "Specific Campus"}</span>
                      ) : (
                        <span className="text-slate-600">All Colleges</span>
                      )}
                    </td>
                    <td className="py-3 px-4 font-semibold text-slate-900">{sl.candidates?.length ?? 0} students</td>
                    <td className="py-3 px-4">
                      {sl.status === "approved" ? (
                        <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                          Approved by Admin
                        </span>
                      ) : sl.status === "rejected" ? (
                        <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-rose-50 text-rose-700 border border-rose-200">
                          Changes Requested
                        </span>
                      ) : (
                        <span className="px-2 py-0.5 rounded-full text-[11px] font-bold bg-amber-50 text-amber-700 border border-amber-200">
                          Pending Admin Review
                        </span>
                      )}
                    </td>
                    <td className="py-3 px-4 text-slate-400">{new Date(sl.submitted_at).toLocaleDateString()}</td>
                    <td className="py-3 px-4 text-right">
                      <Link href={`/hr/requests/${sl.recruitment_request_id}`}>
                        <Button variant="ghost" size="sm" className="text-indigo-600 font-bold">
                          Manage &rarr;
                        </Button>
                      </Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
}
