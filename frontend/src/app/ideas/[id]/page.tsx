"use client";

import { useEffect, useState, useCallback } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import { ideaBoardApi, authApi } from "@/lib/api";
import { isAuthenticated, getUser } from "@/lib/auth";
import { sanitizeExternalUrl } from "@/lib/safeUrl";
import {
  BoardIdeaDetailItem,
  BoardReactionType,
  BoardCommentPayload,
  BoardJoinRequestPayload,
  BoardProgressUpdatePayload,
  BoardTeamSpacePayload,
  User,
} from "@/types";
import {
  ArrowLeft,
  Lightbulb,
  Users,
  MessageSquare,
  Sparkles,
  Lock,
  Unlock,
  Eye,
  EyeOff,
  ThumbsUp,
  HandHelping,
  SearchCode,
  Flag,
  CheckCircle2,
  XCircle,
  Plus,
  Send,
  ExternalLink,
  Edit3,
  Archive,
  AlertCircle,
  ShieldCheck,
  Clock,
  X,
  FileText,
} from "lucide-react";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Input } from "@/components/ui/Input";
import { AlertBanner } from "@/components/ui/AlertBanner";

export default function IdeaDetailPage() {
  const params = useParams();
  const router = useRouter();
  const ideaId = Number(params?.id);

  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [idea, setIdea] = useState<BoardIdeaDetailItem | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionSuccess, setActionSuccess] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  // Comments state
  const [newComment, setNewComment] = useState("");
  const [isSubmittingComment, setIsSubmittingComment] = useState(false);

  // Join Request state
  const [showJoinModal, setShowJoinModal] = useState(false);
  const [joinSkill, setJoinSkill] = useState("");
  const [joinMessage, setJoinMessage] = useState("");
  const [isSubmittingJoin, setIsSubmittingJoin] = useState(false);

  // Progress Update state
  const [showUpdateModal, setShowUpdateModal] = useState(false);
  const [updateTitle, setUpdateTitle] = useState("");
  const [updateContent, setUpdateContent] = useState("");
  const [isSubmittingUpdate, setIsSubmittingUpdate] = useState(false);

  // Edit Team Space state
  const [showTeamSpaceModal, setShowTeamSpaceModal] = useState(false);
  const [spaceNotes, setSpaceNotes] = useState("");
  const [spaceLinks, setSpaceLinks] = useState<{ title: string; url: string }[]>([]);
  const [newLinkTitle, setNewLinkTitle] = useState("");
  const [newLinkUrl, setNewLinkUrl] = useState("");
  const [isSavingSpace, setIsSavingSpace] = useState(false);

  // Report Modal
  const [reportingTarget, setReportingTarget] = useState<{ type: "idea" | "comment"; id: number } | null>(null);
  const [reportReason, setReportReason] = useState("Inappropriate content or spam");
  const [reportDetails, setReportDetails] = useState("");
  const [isSubmittingReport, setIsSubmittingReport] = useState(false);

  const loadIdea = useCallback(async () => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const [u, data] = await Promise.all([
        getUser() ? Promise.resolve(getUser()!) : authApi.getMe(),
        ideaBoardApi.getIdea(ideaId),
      ]);
      setCurrentUser(u);
      setIdea(data);
      if (data.team_space) {
        setSpaceNotes(data.team_space.notes || "");
        setSpaceLinks(data.team_space.links || []);
      }
    } catch (err: any) {
      if (err.status === 401) {
        router.push("/login");
        return;
      }
      setError(err.message || "Failed to load idea details.");
    } finally {
      setLoading(false);
    }
  }, [ideaId, router]);

  useEffect(() => {
    if (ideaId) {
      loadIdea();
    }
  }, [ideaId, loadIdea]);

  // Reactions toggle
  const handleToggleReaction = async (type: BoardReactionType) => {
    if (!idea) return;
    try {
      const updated = await ideaBoardApi.toggleReaction(idea.id, type);
      setIdea((prev) => (prev ? { ...prev, reactions_summary: updated } : prev));
    } catch (err: any) {
      setActionError(err.message || "Failed to toggle reaction.");
    }
  };

  // Submit comment
  const handleCreateComment = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newComment.trim() || !idea) return;

    try {
      setIsSubmittingComment(true);
      setActionError(null);
      const comment = await ideaBoardApi.createComment(idea.id, { content: newComment.trim() });
      setIdea((prev) => (prev ? { ...prev, comments: [...prev.comments, comment] } : prev));
      setNewComment("");
      setActionSuccess("Comment posted.");
    } catch (err: any) {
      setActionError(err.message || "Failed to post comment.");
    } finally {
      setIsSubmittingComment(false);
    }
  };

  // Submit join request
  const handleSendJoinRequest = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!idea) return;

    try {
      setIsSubmittingJoin(true);
      setActionError(null);
      const payload: BoardJoinRequestPayload = {
        skill_offered: joinSkill.trim(),
        message: joinMessage.trim(),
      };
      await ideaBoardApi.createJoinRequest(idea.id, payload);
      setShowJoinModal(false);
      setJoinSkill("");
      setJoinMessage("");
      setActionSuccess("Collaboration request sent to the idea creator.");
      loadIdea();
    } catch (err: any) {
      setActionError(err.message || "Failed to submit collaboration request.");
    } finally {
      setIsSubmittingJoin(false);
    }
  };

  // Review join request (accept/decline)
  const handleReviewJoinRequest = async (requestId: number, status: "accepted" | "declined") => {
    if (!idea) return;
    try {
      setActionError(null);
      await ideaBoardApi.reviewJoinRequest(idea.id, requestId, status);
      setActionSuccess(`Collaboration request ${status}.`);
      loadIdea();
    } catch (err: any) {
      setActionError(err.message || `Failed to review join request.`);
    }
  };

  // Post progress update
  const handleCreateUpdate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!idea) return;

    try {
      setIsSubmittingUpdate(true);
      setActionError(null);
      const payload: BoardProgressUpdatePayload = {
        title: updateTitle.trim(),
        content: updateContent.trim(),
      };
      const created = await ideaBoardApi.createProgressUpdate(idea.id, payload);
      setIdea((prev) => (prev ? { ...prev, updates: [created, ...prev.updates] } : prev));
      setShowUpdateModal(false);
      setUpdateTitle("");
      setUpdateContent("");
      setActionSuccess("Progress update published to the team and campus feed.");
    } catch (err: any) {
      setActionError(err.message || "Failed to post progress update.");
    } finally {
      setIsSubmittingUpdate(false);
    }
  };

  // Save team space
  const handleSaveTeamSpace = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!idea) return;

    try {
      setIsSavingSpace(true);
      setActionError(null);
      const payload: BoardTeamSpacePayload = {
        notes: spaceNotes,
        links: spaceLinks,
      };
      const updated = await ideaBoardApi.updateTeamSpace(idea.id, payload);
      setIdea((prev) => (prev ? { ...prev, team_space: updated } : prev));
      setShowTeamSpaceModal(false);
      setActionSuccess("Private team workspace updated.");
    } catch (err: any) {
      setActionError(err.message || "Failed to update team workspace.");
    } finally {
      setIsSavingSpace(false);
    }
  };

  // Toggle reveal name (Owner only)
  const handleToggleRevealName = async () => {
    if (!idea) return;
    try {
      setActionError(null);
      const updated = await ideaBoardApi.updateIdea(idea.id, {
        reveal_name: !idea.author.is_name_revealed,
      });
      setIdea((prev) => (prev ? { ...prev, author: updated.author } : prev));
      setActionSuccess(
        !idea.author.is_name_revealed
          ? "Your real identity is now revealed to classmates."
          : "Your identity is now hidden behind your nickname for classmates."
      );
    } catch (err: any) {
      setActionError(err.message || "Failed to update identity visibility.");
    }
  };

  // Close / Archive idea (Owner only)
  const handleUpdateStatus = async (newStatus: "open" | "closed" | "archived") => {
    if (!idea) return;
    try {
      setActionError(null);
      const updated = await ideaBoardApi.updateIdea(idea.id, { status: newStatus });
      setIdea((prev) => (prev ? { ...prev, status: updated.status } : prev));
      setActionSuccess(`Idea marked as ${newStatus}.`);
    } catch (err: any) {
      setActionError(err.message || "Failed to update idea status.");
    }
  };

  // Submit report
  const handleSubmitReport = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!reportingTarget || !idea) return;

    try {
      setIsSubmittingReport(true);
      setActionError(null);
      await ideaBoardApi.submitReport(idea.id, {
        target_type: reportingTarget.type,
        target_id: reportingTarget.id,
        reason: reportReason,
        details: reportDetails.trim() || undefined,
      });
      setReportingTarget(null);
      setReportDetails("");
      setActionSuccess("Report submitted for college admin review. Thank you.");
    } catch (err: any) {
      setActionError(err.message || "Failed to submit report.");
    } finally {
      setIsSubmittingReport(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-50 py-12">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 space-y-6 animate-pulse">
          <div className="h-6 w-32 bg-slate-200 rounded" />
          <div className="h-48 bg-slate-200 rounded-xl" />
          <div className="h-32 bg-slate-200 rounded-xl" />
        </div>
      </div>
    );
  }

  if (error || !idea) {
    return (
      <div className="min-h-screen bg-slate-50 py-12">
        <div className="max-w-3xl mx-auto px-4 sm:px-6 text-center space-y-4">
          <div className="w-12 h-12 rounded-full bg-rose-50 text-rose-600 flex items-center justify-center mx-auto">
            <AlertCircle className="w-6 h-6" />
          </div>
          <h2 className="text-xl font-bold text-slate-900">Idea Not Found</h2>
          <p className="text-sm text-slate-600">
            {error || "This idea does not exist or is not available in your campus directory."}
          </p>
          <div className="pt-2">
            <Link href="/ideas">
              <Button variant="secondary" size="md" leftIcon={<ArrowLeft className="w-4 h-4" />}>
                Back to Idea Board
              </Button>
            </Link>
          </div>
        </div>
      </div>
    );
  }

  const isOwner = idea.author.is_author;
  const isTeamMember = idea.user_team_role !== null && idea.user_team_role !== undefined;
  const canAccessTeamSpace = isTeamMember || currentUser?.role === "college_admin" || currentUser?.role === "head_admin";
  const reactions = idea.reactions_summary;

  return (
    <div className="min-h-screen bg-slate-50 py-8">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 space-y-6">
        {/* Top Back Link */}
        <div className="flex items-center justify-between">
          <Link
            href="/ideas"
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-600 hover:text-slate-900 transition-colors"
          >
            <ArrowLeft className="w-4 h-4" />
            <span>Back to Idea Board</span>
          </Link>

          <button
            onClick={() => setReportingTarget({ type: "idea", id: idea.id })}
            className="text-xs text-slate-400 hover:text-rose-600 inline-flex items-center gap-1 transition-colors"
          >
            <Flag className="w-3.5 h-3.5" />
            <span>Report Idea</span>
          </button>
        </div>

        {/* Action Alerts */}
        {actionSuccess && (
          <AlertBanner
            variant="success"
            title="Success"
            onDismiss={() => setActionSuccess(null)}
          >
            {actionSuccess}
          </AlertBanner>
        )}
        {actionError && (
          <AlertBanner
            variant="error"
            title="Error"
            onDismiss={() => setActionError(null)}
          >
            {actionError}
          </AlertBanner>
        )}

        {/* Main Idea Overview Card */}
        <Card variant="default" className="p-6 sm:p-8 bg-white border-slate-200/90 shadow-2xs space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-start justify-between gap-4">
            <div className="space-y-2">
              <div className="flex items-center gap-2 flex-wrap">
                {idea.is_featured && (
                  <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full text-xs font-bold bg-amber-50 text-amber-800 border border-amber-300">
                    <Sparkles className="w-3.5 h-3.5 text-amber-500" />
                    Featured Project
                  </span>
                )}
                <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold capitalize bg-slate-100 text-slate-700 border border-slate-200">
                  {idea.stage}
                </span>
                <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold capitalize ${
                  idea.status === "open"
                    ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                    : "bg-slate-100 text-slate-600 border border-slate-200"
                }`}>
                  Status: {idea.status}
                </span>
              </div>

              <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
                {idea.title}
              </h1>
            </div>

            {/* Author Identity Badge */}
            <div className="p-3 rounded-xl bg-slate-50 border border-slate-200/90 text-right shrink-0">
              <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500 block">
                Project Author
              </span>
              <div className="flex items-center gap-1.5 justify-end mt-0.5">
                <span className="text-xs font-bold text-slate-800">
                  {idea.author.display_name}
                </span>
                {idea.author.is_name_revealed ? (
                  <span title="Verified Student Name"><Eye className="w-3.5 h-3.5 text-emerald-600" /></span>
                ) : (
                  <span title="Classmate Nickname"><EyeOff className="w-3.5 h-3.5 text-slate-400" /></span>
                )}
              </div>
              {idea.author.real_email && (
                <span className="text-[11px] text-slate-500 block mt-0.5 font-mono">
                  {idea.author.real_email}
                </span>
              )}
            </div>
          </div>

          {/* Problem Statement */}
          <div className="space-y-2">
            <h2 className="text-xs font-bold uppercase tracking-wider text-slate-500">
              Problem & Engineering Scope
            </h2>
            <p className="text-sm sm:text-base text-slate-700 leading-relaxed whitespace-pre-line">
              {idea.problem}
            </p>
          </div>

          {/* Looking For Badges */}
          {(idea.help_needed.skills.length > 0 || idea.help_needed.roles.length > 0) && (
            <div className="space-y-2 pt-2 border-t border-slate-100">
              <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500">
                Skills & Roles Needed
              </h3>
              <div className="flex flex-wrap gap-2">
                {idea.help_needed.skills.map((s, idx) => (
                  <span
                    key={idx}
                    className="inline-flex items-center px-3 py-1 rounded-lg text-xs font-semibold bg-blue-50 text-blue-800 border border-blue-200"
                  >
                    {s}
                  </span>
                ))}
                {idea.help_needed.roles.map((r, idx) => (
                  <span
                    key={idx}
                    className="inline-flex items-center px-3 py-1 rounded-lg text-xs font-semibold bg-purple-50 text-purple-800 border border-purple-200"
                  >
                    {r}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Tags */}
          {idea.tags && idea.tags.length > 0 && (
            <div className="flex flex-wrap gap-1.5 pt-1">
              {idea.tags.map((tag, idx) => (
                <span key={idx} className="text-xs font-medium text-slate-500 bg-slate-100 px-2 py-0.5 rounded-md">
                  #{tag}
                </span>
              ))}
            </div>
          )}

          {/* Positive Reactions Bar (no downvotes) */}
          <div className="pt-4 border-t border-slate-200 flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => handleToggleReaction("great_idea")}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-colors ${
                  reactions.user_reactions.includes("great_idea")
                    ? "bg-indigo-600 text-white shadow-2xs"
                    : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}
              >
                <ThumbsUp className="w-3.5 h-3.5" />
                <span>Great Idea ({reactions.great_idea_count})</span>
              </button>

              <button
                type="button"
                onClick={() => handleToggleReaction("i_can_help")}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-colors ${
                  reactions.user_reactions.includes("i_can_help")
                    ? "bg-emerald-600 text-white shadow-2xs"
                    : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}
              >
                <HandHelping className="w-3.5 h-3.5" />
                <span>I Can Help ({reactions.i_can_help_count})</span>
              </button>

              <button
                type="button"
                onClick={() => handleToggleReaction("needs_a_closer_look")}
                className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold transition-colors ${
                  reactions.user_reactions.includes("needs_a_closer_look")
                    ? "bg-amber-600 text-white shadow-2xs"
                    : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                }`}
              >
                <SearchCode className="w-3.5 h-3.5" />
                <span>Needs Closer Look ({reactions.needs_a_closer_look_count})</span>
              </button>
            </div>

            {/* Non-team Member Join CTA */}
            {!isOwner && !isTeamMember && idea.status === "open" && (
              <div>
                {idea.user_join_request_status === "pending" ? (
                  <span className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-semibold bg-amber-50 text-amber-800 border border-amber-300">
                    <Clock className="w-3.5 h-3.5 text-amber-600" />
                    Request Pending Creator Review
                  </span>
                ) : idea.user_join_request_status === "declined" ? (
                  <span className="inline-flex items-center gap-1 px-3 py-1.5 rounded-lg text-xs font-semibold bg-slate-100 text-slate-600 border border-slate-200">
                    Request Declined
                  </span>
                ) : (
                  <Button
                    variant="primary"
                    size="sm"
                    leftIcon={<Plus className="w-3.5 h-3.5" />}
                    onClick={() => setShowJoinModal(true)}
                  >
                    Request to Join Team
                  </Button>
                )}
              </div>
            )}
          </div>

          {/* Owner Controls Row */}
          {isOwner && (
            <div className="pt-4 border-t border-slate-200 bg-slate-50/60 -mx-6 -mb-6 sm:-mx-8 sm:-mb-8 p-4 sm:p-6 rounded-b-xl flex flex-wrap items-center justify-between gap-3">
              <div className="flex items-center gap-2">
                <Button
                  variant="secondary"
                  size="sm"
                  leftIcon={idea.author.is_name_revealed ? <EyeOff className="w-3.5 h-3.5" /> : <Eye className="w-3.5 h-3.5" />}
                  onClick={handleToggleRevealName}
                >
                  {idea.author.is_name_revealed ? "Hide Real Name" : "Reveal Real Name"}
                </Button>

                {idea.status === "open" ? (
                  <Button
                    variant="secondary"
                    size="sm"
                    leftIcon={<Archive className="w-3.5 h-3.5" />}
                    onClick={() => handleUpdateStatus("closed")}
                  >
                    Close Collaboration
                  </Button>
                ) : (
                  <Button
                    variant="secondary"
                    size="sm"
                    onClick={() => handleUpdateStatus("open")}
                  >
                    Reopen Idea
                  </Button>
                )}
              </div>

              <span className="text-xs text-slate-500 font-medium">
                You are the project creator
              </span>
            </div>
          )}
        </Card>

        {/* Owner's Join Requests Management Panel */}
        {isOwner && idea.join_requests && idea.join_requests.length > 0 && (
          <Card variant="default" className="p-6 bg-white border-slate-200 shadow-2xs space-y-4">
            <div className="flex items-center justify-between border-b border-slate-200 pb-3">
              <div className="flex items-center gap-2">
                <Users className="w-4 h-4 text-indigo-600" />
                <h3 className="text-base font-bold text-slate-900">Collaboration Requests ({idea.join_requests.length})</h3>
              </div>
            </div>

            <div className="divide-y divide-slate-100">
              {idea.join_requests.map((req) => (
                <div key={req.id} className="py-3 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-bold text-slate-900">{req.requester_name}</span>
                      <span className="text-[11px] font-mono text-slate-500">{req.requester_email}</span>
                      <span className={`inline-flex items-center px-2 py-0.2 rounded-full text-[10px] font-semibold capitalize ${
                        req.status === "pending"
                          ? "bg-amber-50 text-amber-800 border border-amber-200"
                          : req.status === "accepted"
                          ? "bg-emerald-50 text-emerald-800 border border-emerald-200"
                          : "bg-slate-100 text-slate-600"
                      }`}>
                        {req.status}
                      </span>
                    </div>
                    <p className="text-xs text-slate-600">
                      <span className="font-semibold text-slate-700">Skill:</span> {req.skill_offered}
                    </p>
                    <p className="text-xs text-slate-500 italic">
                      &ldquo;{req.message}&rdquo;
                    </p>
                  </div>

                  {req.status === "pending" && (
                    <div className="flex items-center gap-2 shrink-0">
                      <Button
                        variant="primary"
                        size="sm"
                        leftIcon={<CheckCircle2 className="w-3.5 h-3.5" />}
                        onClick={() => handleReviewJoinRequest(req.id, "accepted")}
                      >
                        Accept
                      </Button>
                      <Button
                        variant="secondary"
                        size="sm"
                        leftIcon={<XCircle className="w-3.5 h-3.5" />}
                        onClick={() => handleReviewJoinRequest(req.id, "declined")}
                      >
                        Decline
                      </Button>
                    </div>
                  )}
                </div>
              ))}
            </div>
          </Card>
        )}

        {/* Team Members List */}
        <Card variant="default" className="p-6 bg-white border-slate-200 shadow-2xs space-y-4">
          <div className="flex items-center justify-between border-b border-slate-200 pb-3">
            <div className="flex items-center gap-2">
              <Users className="w-4 h-4 text-indigo-600" />
              <h3 className="text-base font-bold text-slate-900">Project Team ({idea.team_members.length})</h3>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 gap-3">
            {idea.team_members.map((member) => (
              <div
                key={member.id}
                className="p-3 rounded-xl bg-slate-50 border border-slate-200/80 flex items-center justify-between"
              >
                <div className="flex items-center gap-2">
                  <div className="w-7 h-7 rounded-full bg-indigo-100 text-indigo-700 font-bold flex items-center justify-center text-xs">
                    {member.full_name.charAt(0).toUpperCase()}
                  </div>
                  <div>
                    <span className="text-xs font-bold text-slate-800 block truncate max-w-[130px]">
                      {member.full_name}
                    </span>
                    <span className="text-[10px] text-slate-500 capitalize">{member.role}</span>
                  </div>
                </div>

                {member.role === "owner" && (
                  <span className="text-[10px] font-bold text-indigo-700 bg-indigo-50 border border-indigo-200 px-2 py-0.5 rounded-full">
                    Lead
                  </span>
                )}
              </div>
            ))}
          </div>
        </Card>

        {/* Private Team Workspace (Text Notes & Links, Restricted Access) */}
        {canAccessTeamSpace ? (
          <Card variant="default" className="p-6 sm:p-8 bg-white border-indigo-200/90 shadow-2xs space-y-5">
            <div className="flex items-center justify-between border-b border-slate-200 pb-4">
              <div className="flex items-center gap-2.5">
                <span className="p-2 bg-indigo-50 text-indigo-700 rounded-lg">
                  <Lock className="w-5 h-5" />
                </span>
                <div>
                  <h3 className="text-lg font-bold text-slate-900">Private Team Workspace</h3>
                  <p className="text-xs text-slate-500">
                    Visible strictly to confirmed team members and college administrators
                  </p>
                </div>
              </div>

              {isTeamMember && (
                <Button
                  variant="secondary"
                  size="sm"
                  leftIcon={<Edit3 className="w-3.5 h-3.5" />}
                  onClick={() => setShowTeamSpaceModal(true)}
                >
                  Edit Workspace
                </Button>
              )}
            </div>

            <div className="space-y-4">
              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-1">
                  Team Notes & Architecture Decisions
                </h4>
                <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/80 text-xs sm:text-sm text-slate-800 whitespace-pre-wrap min-h-[80px]">
                  {idea.team_space?.notes || (
                    <span className="text-slate-400 italic">
                      No team notes added yet. Click &ldquo;Edit Workspace&rdquo; to store sprint plans and meeting summaries.
                    </span>
                  )}
                </div>
              </div>

              <div>
                <h4 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2">
                  Shared Team Resources & Repositories
                </h4>
                {idea.team_space?.links && idea.team_space.links.length > 0 ? (
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                    {idea.team_space.links.map((link, idx) => {
                      const safeUrl = sanitizeExternalUrl(link.url);
                      return safeUrl ? (
                        <a
                          key={idx}
                          href={safeUrl}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="p-2.5 rounded-lg border border-slate-200 bg-white hover:bg-slate-50 flex items-center justify-between text-xs font-semibold text-indigo-600 transition-colors group"
                        >
                          <span className="truncate mr-2">{link.title}</span>
                          <ExternalLink className="w-3.5 h-3.5 text-slate-400 group-hover:text-indigo-600 shrink-0" />
                        </a>
                      ) : (
                        <div
                          key={idx}
                          className="p-2.5 rounded-lg border border-rose-200 bg-rose-50/50 flex items-center justify-between text-xs font-semibold text-slate-600"
                        >
                          <span className="truncate mr-2">{link.title} (unsafe URL blocked)</span>
                        </div>
                      );
                    })}
                  </div>
                ) : (
                  <p className="text-xs text-slate-400 italic">No resource links shared yet.</p>
                )}
              </div>
            </div>
          </Card>
        ) : (
          <div className="p-6 rounded-2xl bg-white border border-slate-200/90 shadow-2xs flex items-center gap-4">
            <div className="w-10 h-10 rounded-xl bg-slate-100 text-slate-500 flex items-center justify-center shrink-0">
              <Lock className="w-5 h-5" />
            </div>
            <div>
              <h4 className="text-sm font-bold text-slate-800">Private Team Workspace Locked</h4>
              <p className="text-xs text-slate-500 mt-0.5">
                Internal notes, meeting logs, and development links are restricted exclusively to accepted team members and faculty administrators.
              </p>
            </div>
          </div>
        )}

        {/* Progress Updates Feed */}
        <Card variant="default" className="p-6 sm:p-8 bg-white border-slate-200 shadow-2xs space-y-5">
          <div className="flex items-center justify-between border-b border-slate-200 pb-4">
            <div className="flex items-center gap-2">
              <Clock className="w-4 h-4 text-indigo-600" />
              <h3 className="text-lg font-bold text-slate-900">Project Progress Updates</h3>
            </div>

            {isTeamMember && (
              <Button
                variant="primary"
                size="sm"
                leftIcon={<Plus className="w-3.5 h-3.5" />}
                onClick={() => setShowUpdateModal(true)}
              >
                Post Update
              </Button>
            )}
          </div>

          {idea.updates.length === 0 ? (
            <p className="text-xs text-slate-400 italic py-2">No progress updates posted yet.</p>
          ) : (
            <div className="space-y-4">
              {idea.updates.map((update) => (
                <div key={update.id} className="p-4 rounded-xl bg-slate-50 border border-slate-200/80 space-y-2">
                  <div className="flex items-center justify-between text-xs">
                    <span className="font-bold text-slate-900 text-sm">{update.title}</span>
                    <span className="text-slate-400">{new Date(update.created_at).toLocaleDateString()}</span>
                  </div>
                  <p className="text-xs sm:text-sm text-slate-700 whitespace-pre-wrap leading-relaxed">
                    {update.content}
                  </p>
                  <span className="text-[11px] text-slate-500 block">
                    Posted by <span className="font-semibold">{update.author_name}</span>
                  </span>
                </div>
              ))}
            </div>
          )}
        </Card>

        {/* Public Campus Discussion & Q&A */}
        <Card variant="default" className="p-6 sm:p-8 bg-white border-slate-200 shadow-2xs space-y-6">
          <div className="flex items-center gap-2 border-b border-slate-200 pb-3">
            <MessageSquare className="w-4 h-4 text-indigo-600" />
            <h3 className="text-lg font-bold text-slate-900">Campus Discussion ({idea.comments.length})</h3>
          </div>

          {/* New Comment Form */}
          <form onSubmit={handleCreateComment} className="space-y-3">
            <textarea
              rows={3}
              placeholder="Ask a technical question, suggest an API/stack, or offer constructive feedback..."
              value={newComment}
              onChange={(e) => setNewComment(e.target.value)}
              className="w-full p-3 text-xs sm:text-sm rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-slate-50/50"
              required
            />
            <div className="flex items-center justify-between">
              <span className="text-[11px] text-slate-400">
                Contact details (phone/email) are blocked in comments.
              </span>
              <Button
                type="submit"
                variant="primary"
                size="sm"
                isLoading={isSubmittingComment}
                leftIcon={<Send className="w-3.5 h-3.5" />}
              >
                Post Comment
              </Button>
            </div>
          </form>

          {/* Comments List */}
          <div className="divide-y divide-slate-100 pt-2">
            {idea.comments.length === 0 ? (
              <p className="text-xs text-slate-400 italic py-4 text-center">No comments yet. Start the conversation!</p>
            ) : (
              idea.comments.map((comment) => (
                <div key={comment.id} className="py-4 space-y-1.5">
                  <div className="flex items-center justify-between text-xs">
                    <div className="flex items-center gap-2">
                      <div className="w-5 h-5 rounded-full bg-slate-200 text-slate-700 font-bold flex items-center justify-center text-[10px]">
                        {comment.author_name.charAt(0).toUpperCase()}
                      </div>
                      <span className="font-bold text-slate-800">{comment.author_name}</span>
                      <span className="text-slate-400">· {new Date(comment.created_at).toLocaleDateString()}</span>
                    </div>

                    <button
                      onClick={() => setReportingTarget({ type: "comment", id: comment.id })}
                      className="text-slate-400 hover:text-rose-600 text-xs transition-colors p-1"
                      title="Report comment"
                    >
                      <Flag className="w-3 h-3" />
                    </button>
                  </div>
                  <p className="text-xs sm:text-sm text-slate-700 pl-7 leading-relaxed whitespace-pre-wrap">
                    {comment.content}
                  </p>
                </div>
              ))
            )}
          </div>
        </Card>

        {/* Join Request Modal */}
        {showJoinModal && (
          <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
            <div className="bg-white rounded-2xl max-w-lg w-full p-6 sm:p-8 space-y-5 shadow-xl border border-slate-200">
              <div className="flex items-center justify-between border-b border-slate-200 pb-3">
                <div className="flex items-center gap-2">
                  <Users className="w-5 h-5 text-indigo-600" />
                  <h3 className="text-lg font-bold text-slate-900">Request to Join Team</h3>
                </div>
                <button onClick={() => setShowJoinModal(false)} className="text-slate-400 hover:text-slate-600">
                  <X className="w-5 h-5" />
                </button>
              </div>

              <form onSubmit={handleSendJoinRequest} className="space-y-4">
                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1">
                    Skills You Can Offer *
                  </label>
                  <Input
                    placeholder="e.g. FastAPI backend, PostgreSQL, Docker"
                    value={joinSkill}
                    onChange={(e) => setJoinSkill(e.target.value)}
                    required
                  />
                </div>

                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1">
                    Message to Project Creator *
                  </label>
                  <textarea
                    rows={4}
                    placeholder="Briefly explain what you would like to build and any relevant past experience..."
                    value={joinMessage}
                    onChange={(e) => setJoinMessage(e.target.value)}
                    className="w-full p-3 text-xs sm:text-sm rounded-lg border border-slate-200"
                    required
                  />
                  <p className="mt-1 text-[11px] text-slate-500">
                    Do not share phone numbers or personal emails here. Your verified student profile will be shown to the creator.
                  </p>
                </div>

                <div className="flex items-center justify-end gap-3 pt-3">
                  <Button
                    type="button"
                    variant="secondary"
                    size="sm"
                    onClick={() => setShowJoinModal(false)}
                  >
                    Cancel
                  </Button>
                  <Button
                    type="submit"
                    variant="primary"
                    size="sm"
                    isLoading={isSubmittingJoin}
                  >
                    Send Request
                  </Button>
                </div>
              </form>
            </div>
          </div>
        )}

        {/* Post Update Modal */}
        {showUpdateModal && (
          <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
            <div className="bg-white rounded-2xl max-w-lg w-full p-6 sm:p-8 space-y-5 shadow-xl border border-slate-200">
              <div className="flex items-center justify-between border-b border-slate-200 pb-3">
                <div className="flex items-center gap-2">
                  <Clock className="w-5 h-5 text-indigo-600" />
                  <h3 className="text-lg font-bold text-slate-900">Post Team Progress Update</h3>
                </div>
                <button onClick={() => setShowUpdateModal(false)} className="text-slate-400 hover:text-slate-600">
                  <X className="w-5 h-5" />
                </button>
              </div>

              <form onSubmit={handleCreateUpdate} className="space-y-4">
                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1">
                    Update Milestone / Headline *
                  </label>
                  <Input
                    placeholder="e.g. Completed PCB prototype and initial sensor readings"
                    value={updateTitle}
                    onChange={(e) => setUpdateTitle(e.target.value)}
                    required
                  />
                </div>

                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1">
                    Progress Description *
                  </label>
                  <textarea
                    rows={4}
                    placeholder="Share what the team built, challenges solved, or current status..."
                    value={updateContent}
                    onChange={(e) => setUpdateContent(e.target.value)}
                    className="w-full p-3 text-xs sm:text-sm rounded-lg border border-slate-200"
                    required
                  />
                </div>

                <div className="flex items-center justify-end gap-3 pt-3">
                  <Button
                    type="button"
                    variant="secondary"
                    size="sm"
                    onClick={() => setShowUpdateModal(false)}
                  >
                    Cancel
                  </Button>
                  <Button
                    type="submit"
                    variant="primary"
                    size="sm"
                    isLoading={isSubmittingUpdate}
                  >
                    Publish Update
                  </Button>
                </div>
              </form>
            </div>
          </div>
        )}

        {/* Edit Team Space Modal */}
        {showTeamSpaceModal && (
          <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
            <div className="bg-white rounded-2xl max-w-xl w-full p-6 sm:p-8 space-y-5 shadow-xl border border-slate-200">
              <div className="flex items-center justify-between border-b border-slate-200 pb-3">
                <div className="flex items-center gap-2">
                  <Lock className="w-5 h-5 text-indigo-600" />
                  <h3 className="text-lg font-bold text-slate-900">Edit Team Workspace</h3>
                </div>
                <button onClick={() => setShowTeamSpaceModal(false)} className="text-slate-400 hover:text-slate-600">
                  <X className="w-5 h-5" />
                </button>
              </div>

              <form onSubmit={handleSaveTeamSpace} className="space-y-4">
                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1">
                    Team Notes & Action Items (Text Only)
                  </label>
                  <textarea
                    rows={6}
                    placeholder="Private notes for accepted team members..."
                    value={spaceNotes}
                    onChange={(e) => setSpaceNotes(e.target.value)}
                    className="w-full p-3 text-xs sm:text-sm rounded-lg border border-slate-200"
                  />
                </div>

                <div className="space-y-2">
                  <label className="block text-xs font-bold uppercase tracking-wider text-slate-700">
                    Shared Links
                  </label>
                  {spaceLinks.map((link, idx) => (
                    <div key={idx} className="flex items-center justify-between gap-2 text-xs bg-slate-50 p-2 rounded-lg border border-slate-200">
                      <span className="truncate font-semibold">{link.title}</span>
                      <span className="text-slate-400 truncate max-w-[200px]">{link.url}</span>
                      <button
                        type="button"
                        onClick={() => setSpaceLinks(spaceLinks.filter((_, i) => i !== idx))}
                        className="text-rose-600 hover:text-rose-800 p-1"
                      >
                        <X className="w-3.5 h-3.5" />
                      </button>
                    </div>
                  ))}

                  <div className="flex gap-2 pt-1">
                    <input
                      type="text"
                      placeholder="Link Title (e.g. GitHub Repo)"
                      value={newLinkTitle}
                      onChange={(e) => setNewLinkTitle(e.target.value)}
                      className="flex-1 p-2 text-xs rounded-lg border border-slate-200"
                    />
                    <input
                      type="url"
                      placeholder="URL (https://...)"
                      value={newLinkUrl}
                      onChange={(e) => setNewLinkUrl(e.target.value)}
                      className="flex-1 p-2 text-xs rounded-lg border border-slate-200"
                    />
                    <Button
                      type="button"
                      variant="secondary"
                      size="sm"
                      onClick={() => {
                        if (newLinkTitle.trim() && newLinkUrl.trim()) {
                          setSpaceLinks([...spaceLinks, { title: newLinkTitle.trim(), url: newLinkUrl.trim() }]);
                          setNewLinkTitle("");
                          setNewLinkUrl("");
                        }
                      }}
                    >
                      Add
                    </Button>
                  </div>
                </div>

                <div className="flex items-center justify-end gap-3 pt-3">
                  <Button
                    type="button"
                    variant="secondary"
                    size="sm"
                    onClick={() => setShowTeamSpaceModal(false)}
                  >
                    Cancel
                  </Button>
                  <Button
                    type="submit"
                    variant="primary"
                    size="sm"
                    isLoading={isSavingSpace}
                  >
                    Save Workspace
                  </Button>
                </div>
              </form>
            </div>
          </div>
        )}

        {/* Report Modal */}
        {reportingTarget && (
          <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
            <div className="bg-white rounded-2xl max-w-md w-full p-6 space-y-5 shadow-xl border border-slate-200">
              <div className="flex items-center justify-between border-b border-slate-200 pb-3">
                <div className="flex items-center gap-2 text-rose-700">
                  <Flag className="w-5 h-5 text-rose-600" />
                  <h3 className="text-lg font-bold">Report Content</h3>
                </div>
                <button onClick={() => setReportingTarget(null)} className="text-slate-400 hover:text-slate-600">
                  <X className="w-5 h-5" />
                </button>
              </div>

              <form onSubmit={handleSubmitReport} className="space-y-4">
                <div>
                  <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                    Reason
                  </label>
                  <select
                    value={reportReason}
                    onChange={(e) => setReportReason(e.target.value)}
                    className="w-full p-2.5 text-xs rounded-lg border border-slate-200 bg-white"
                  >
                    <option value="Inappropriate content or spam">Inappropriate content or spam</option>
                    <option value="Personal contact details shared">Personal contact details shared</option>
                    <option value="Harassment or abusive language">Harassment or abusive language</option>
                    <option value="Academic integrity violation">Academic integrity violation</option>
                    <option value="Other code of conduct breach">Other code of conduct breach</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                    Details (Optional)
                  </label>
                  <textarea
                    rows={3}
                    placeholder="Provide details..."
                    value={reportDetails}
                    onChange={(e) => setReportDetails(e.target.value)}
                    className="w-full p-2.5 text-xs rounded-lg border border-slate-200"
                  />
                </div>

                <div className="flex items-center justify-end gap-3 pt-2">
                  <Button
                    type="button"
                    variant="secondary"
                    size="sm"
                    onClick={() => setReportingTarget(null)}
                  >
                    Cancel
                  </Button>
                  <Button
                    type="submit"
                    variant="danger"
                    size="sm"
                    isLoading={isSubmittingReport}
                  >
                    Submit Report
                  </Button>
                </div>
              </form>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
