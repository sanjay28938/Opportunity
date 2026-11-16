"use client";

import { useEffect, useState, useCallback } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { ideaBoardApi, authApi, profileApi } from "@/lib/api";
import { isAuthenticated, getUser } from "@/lib/auth";
import {
  BoardIdeaItem,
  BoardIdeaPayload,
  BoardReactionType,
  BoardIdeaStage,
  User,
  Profile,
} from "@/types";
import {
  Lightbulb,
  Search,
  Plus,
  Users,
  MessageSquare,
  Sparkles,
  ShieldAlert,
  Flag,
  CheckCircle2,
  Lock,
  ArrowRight,
  Eye,
  EyeOff,
  ThumbsUp,
  HandHelping,
  SearchCode,
  Tag,
  AlertTriangle,
  X,
} from "lucide-react";
import { Button } from "@/components/ui/Button";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Input } from "@/components/ui/Input";
import { AlertBanner } from "@/components/ui/AlertBanner";

export default function CampusIdeaBoardPage() {
  const router = useRouter();
  const [currentUser, setCurrentUser] = useState<User | null>(null);
  const [profile, setProfile] = useState<Profile | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [actionSuccess, setActionSuccess] = useState<string | null>(null);
  const [actionError, setActionError] = useState<string | null>(null);

  // Ideas state
  const [ideas, setIdeas] = useState<BoardIdeaItem[]>([]);
  const [search, setSearch] = useState("");
  const [stageFilter, setStageFilter] = useState<string>("all");
  const [featuredOnly, setFeaturedOnly] = useState<boolean>(false);

  // New Idea Modal
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [newTitle, setNewTitle] = useState("");
  const [newProblem, setNewProblem] = useState("");
  const [newSkills, setNewSkills] = useState("");
  const [newRoles, setNewRoles] = useState("");
  const [newStage, setNewStage] = useState<BoardIdeaStage>("concept");
  const [newTags, setNewTags] = useState("");
  const [newNickname, setNewNickname] = useState("");
  const [newRevealName, setNewRevealName] = useState(false);
  const [newConsentFeatured, setNewConsentFeatured] = useState(true);
  const [acceptConduct, setAcceptConduct] = useState(false);
  const [isSubmittingIdea, setIsSubmittingIdea] = useState(false);

  // Report Modal
  const [reportingIdea, setReportingIdea] = useState<BoardIdeaItem | null>(null);
  const [reportReason, setReportReason] = useState("Inappropriate content or spam");
  const [reportDetails, setReportDetails] = useState("");
  const [isSubmittingReport, setIsSubmittingReport] = useState(false);

  const loadData = useCallback(async () => {
    if (!isAuthenticated()) {
      router.push("/login");
      return;
    }

    try {
      setLoading(true);
      setError(null);
      const [u, p, ideaList] = await Promise.all([
        getUser() ? Promise.resolve(getUser()!) : authApi.getMe(),
        profileApi.getProfile().catch(() => null),
        ideaBoardApi.listIdeas({
          stage: stageFilter !== "all" ? stageFilter : undefined,
          search: search.trim() ? search.trim() : undefined,
          featured_only: featuredOnly ? true : undefined,
        }),
      ]);
      setCurrentUser(u);
      setProfile(p);
      setIdeas(ideaList);
    } catch (err: any) {
      if (err.status === 401) {
        router.push("/login");
        return;
      }
      setError(err.message || "Failed to load campus idea board.");
    } finally {
      setLoading(false);
    }
  }, [router, stageFilter, search, featuredOnly]);

  useEffect(() => {
    loadData();
  }, [loadData]);

  // Set default nickname suggestion from profile or random alias
  useEffect(() => {
    if (currentUser && !newNickname) {
      const aliasAnimals = ["Falcon", "Otter", "Panda", "Fox", "Hawk", "Eagle", "Lynx", "Badger"];
      const randAnimal = aliasAnimals[Math.floor(Math.random() * aliasAnimals.length)];
      setNewNickname(`Campus${randAnimal}${Math.floor(10 + Math.random() * 90)}`);
    }
  }, [currentUser, newNickname]);

  // Handle reaction toggle
  const handleToggleReaction = async (e: React.MouseEvent, ideaId: number, type: BoardReactionType) => {
    e.preventDefault();
    e.stopPropagation();
    try {
      const updatedSummary = await ideaBoardApi.toggleReaction(ideaId, type);
      setIdeas((prev) =>
        prev.map((item) =>
          item.id === ideaId ? { ...item, reactions_summary: updatedSummary } : item
        )
      );
    } catch (err: any) {
      setActionError(err.message || "Failed to toggle reaction.");
    }
  };

  // Submit new idea
  const handleCreateIdea = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!acceptConduct) {
      setActionError("You must accept the student collaboration code of conduct before posting.");
      return;
    }

    try {
      setIsSubmittingIdea(true);
      setActionError(null);

      const parsedSkills = newSkills
        .split(",")
        .map((s) => s.trim())
        .filter(Boolean);
      const parsedRoles = newRoles
        .split(",")
        .map((r) => r.trim())
        .filter(Boolean);
      const parsedTags = newTags
        .split(",")
        .map((t) => t.trim().toLowerCase())
        .filter(Boolean);

      const payload: BoardIdeaPayload = {
        title: newTitle.trim(),
        problem: newProblem.trim(),
        help_needed: {
          skills: parsedSkills,
          roles: parsedRoles,
        },
        stage: newStage,
        tags: parsedTags,
        display_nickname: newNickname.trim(),
        reveal_name: newRevealName,
        consent_featured: newConsentFeatured,
        accept_code_of_conduct: true,
      };

      const created = await ideaBoardApi.createIdea(payload);
      setShowCreateModal(false);
      setActionSuccess("Idea successfully posted to your campus board!");
      // Reset form
      setNewTitle("");
      setNewProblem("");
      setNewSkills("");
      setNewRoles("");
      setNewTags("");
      setAcceptConduct(false);
      // Reload
      loadData();
    } catch (err: any) {
      setActionError(err.message || "Failed to post idea.");
    } finally {
      setIsSubmittingIdea(false);
    }
  };

  // Submit report
  const handleSubmitReport = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!reportingIdea) return;

    try {
      setIsSubmittingReport(true);
      setActionError(null);
      await ideaBoardApi.submitReport(reportingIdea.id, {
        target_type: "idea",
        target_id: reportingIdea.id,
        reason: reportReason,
        details: reportDetails.trim() || undefined,
      });
      setReportingIdea(null);
      setReportDetails("");
      setActionSuccess("Report submitted for college admin review. Thank you for keeping campus safe.");
    } catch (err: any) {
      setActionError(err.message || "Failed to submit report.");
    } finally {
      setIsSubmittingReport(false);
    }
  };

  return (
    <div className="min-h-screen bg-slate-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-6">
        {/* Navigation Breadcrumb / Header */}
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-2 border-b border-slate-200">
          <div>
            <div className="flex items-center gap-2">
              <span className="p-1.5 bg-indigo-50 border border-indigo-200 rounded-lg text-indigo-700">
                <Lightbulb className="w-5 h-5" />
              </span>
              <h1 className="text-2xl sm:text-3xl font-extrabold text-slate-900 tracking-tight">
                Campus Idea Board
              </h1>
            </div>
            <p className="mt-1 text-sm text-slate-600">
              Collaborate with classmates on startup ideas, campus innovations, and capstone projects.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <Button
              variant="primary"
              size="md"
              leftIcon={<Plus className="w-4 h-4" />}
              onClick={() => {
                setActionError(null);
                setShowCreateModal(true);
              }}
            >
              Post an Idea
            </Button>
          </div>
        </div>

        {/* Confidentiality and Safety Educational Banner (Mandatory Requirement) */}
        <div className="p-4 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 flex items-start gap-3 shadow-2xs">
          <ShieldAlert className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" />
          <div className="text-xs sm:text-sm leading-relaxed">
            <span className="font-bold">Campus Collaboration & Privacy Notice:</span> Anything you post here is visible to your classmates; use the private pitch area for confidential ideas. Direct messages outside confirmed teams and posting personal contact details (phone numbers, emails) are strictly prohibited to ensure a safe learning space.
          </div>
        </div>

        {/* Global Action Feedback */}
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
            title="Action Error"
            onDismiss={() => setActionError(null)}
          >
            {actionError}
          </AlertBanner>
        )}
        {error && (
          <AlertBanner
            variant="error"
            title="Error Loading Ideas"
            onDismiss={() => setError(null)}
          >
            {error}
          </AlertBanner>
        )}

        {/* Search & Filters */}
        <div className="bg-white p-4 rounded-xl border border-slate-200 shadow-2xs flex flex-col md:flex-row items-center gap-3 justify-between">
          <div className="w-full md:w-80 relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-3" />
            <input
              type="text"
              placeholder="Search ideas, skills, nicknames..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-3 py-2 text-xs sm:text-sm rounded-lg border border-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500 bg-slate-50/50"
            />
          </div>

          <div className="flex flex-wrap items-center gap-2 w-full md:w-auto">
            <div className="flex items-center gap-1.5 overflow-x-auto py-1">
              {(["all", "concept", "prototyping", "mvp", "scaling"] as const).map((stage) => (
                <button
                  key={stage}
                  onClick={() => setStageFilter(stage)}
                  className={`text-xs font-semibold px-3 py-1.5 rounded-lg capitalize transition-colors ${
                    stageFilter === stage
                      ? "bg-indigo-600 text-white shadow-2xs"
                      : "bg-slate-100 text-slate-700 hover:bg-slate-200"
                  }`}
                >
                  {stage === "all" ? "All Stages" : stage}
                </button>
              ))}
            </div>

            <button
              onClick={() => setFeaturedOnly(!featuredOnly)}
              className={`inline-flex items-center gap-1.5 text-xs font-semibold px-3 py-1.5 rounded-lg border transition-colors ${
                featuredOnly
                  ? "bg-amber-50 text-amber-800 border-amber-300"
                  : "bg-white text-slate-600 border-slate-200 hover:bg-slate-50"
              }`}
            >
              <Sparkles className="w-3.5 h-3.5 text-amber-500" />
              <span>Featured Only</span>
            </button>
          </div>
        </div>

        {/* Ideas Grid */}
        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 animate-pulse">
            {[1, 2, 3, 4, 5, 6].map((i) => (
              <div key={i} className="h-64 bg-slate-200/80 rounded-xl" />
            ))}
          </div>
        ) : ideas.length === 0 ? (
          <div className="text-center py-16 bg-white rounded-2xl border border-slate-200/80 p-8 shadow-2xs">
            <div className="w-12 h-12 rounded-full bg-indigo-50 text-indigo-600 flex items-center justify-center mx-auto mb-4">
              <Lightbulb className="w-6 h-6" />
            </div>
            <h3 className="text-lg font-bold text-slate-900">No ideas found</h3>
            <p className="mt-1 text-sm text-slate-500 max-w-md mx-auto">
              Be the first in your campus cohort to pitch an engineering project, prototype, or startup concept!
            </p>
            <div className="mt-6">
              <Button
                variant="primary"
                size="md"
                leftIcon={<Plus className="w-4 h-4" />}
                onClick={() => setShowCreateModal(true)}
              >
                Post Your Idea
              </Button>
            </div>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {ideas.map((idea) => {
              const reactions = idea.reactions_summary;
              const hasGreat = reactions.user_reactions.includes("great_idea");
              const hasHelp = reactions.user_reactions.includes("i_can_help");
              const hasLook = reactions.user_reactions.includes("needs_a_closer_look");

              return (
                <Card
                  key={idea.id}
                  variant="default"
                  className="flex flex-col justify-between h-full bg-white border-slate-200/90 shadow-2xs hover:shadow-md transition-shadow group relative"
                >
                  <div className="p-5 sm:p-6 space-y-4">
                    {/* Top status & author row */}
                    <div className="flex items-center justify-between gap-2">
                      <div className="flex items-center gap-1.5 flex-wrap">
                        {idea.is_featured && (
                          <span className="inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-bold bg-amber-50 text-amber-800 border border-amber-300">
                            <Sparkles className="w-3 h-3 text-amber-500" />
                            Featured
                          </span>
                        )}
                        <span className="inline-flex items-center px-2 py-0.5 rounded-full text-xs font-semibold capitalize bg-slate-100 text-slate-700 border border-slate-200">
                          {idea.stage}
                        </span>
                      </div>

                      <button
                        onClick={(e) => {
                          e.preventDefault();
                          e.stopPropagation();
                          setReportingIdea(idea);
                        }}
                        className="text-slate-400 hover:text-rose-600 transition-colors p-1"
                        title="Report inappropriate post"
                      >
                        <Flag className="w-3.5 h-3.5" />
                      </button>
                    </div>

                    {/* Title */}
                    <div>
                      <Link href={`/ideas/${idea.id}`} className="block group-hover:text-indigo-600 transition-colors">
                        <h3 className="text-base sm:text-lg font-bold text-slate-900 leading-snug line-clamp-2">
                          {idea.title}
                        </h3>
                      </Link>
                      <p className="mt-2 text-xs sm:text-sm text-slate-600 line-clamp-3 leading-relaxed">
                        {idea.problem}
                      </p>
                    </div>

                    {/* Help Needed Badges */}
                    {(idea.help_needed.skills.length > 0 || idea.help_needed.roles.length > 0) && (
                      <div className="space-y-1.5 pt-1">
                        <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">
                          Looking For:
                        </span>
                        <div className="flex flex-wrap gap-1.5">
                          {idea.help_needed.skills.map((skill, sIdx) => (
                            <span
                              key={sIdx}
                              className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-medium bg-blue-50 text-blue-800 border border-blue-200/80"
                            >
                              {skill}
                            </span>
                          ))}
                          {idea.help_needed.roles.map((role, rIdx) => (
                            <span
                              key={rIdx}
                              className="inline-flex items-center px-2 py-0.5 rounded-md text-xs font-medium bg-purple-50 text-purple-800 border border-purple-200/80"
                            >
                              {role}
                            </span>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Tags */}
                    {idea.tags && idea.tags.length > 0 && (
                      <div className="flex flex-wrap gap-1 pt-1">
                        {idea.tags.map((tag, tIdx) => (
                          <span key={tIdx} className="text-xs text-slate-500">
                            #{tag}
                          </span>
                        ))}
                      </div>
                    )}
                  </div>

                  {/* Bottom Footer Details */}
                  <div className="px-5 sm:px-6 py-4 bg-slate-50/70 border-t border-slate-100 rounded-b-xl space-y-3">
                    {/* Author & Team Info */}
                    <div className="flex items-center justify-between text-xs text-slate-600">
                      <div className="flex items-center gap-1.5">
                        <div className="w-5 h-5 rounded-full bg-indigo-100 text-indigo-700 font-bold flex items-center justify-center text-[10px]">
                          {idea.author.display_name.charAt(0).toUpperCase()}
                        </div>
                        <span className="font-semibold text-slate-800 truncate max-w-[140px]">
                          {idea.author.display_name}
                        </span>
                        {idea.author.is_name_revealed ? (
                          <span title="Verified Name"><Eye className="w-3 h-3 text-emerald-600 inline ml-0.5" /></span>
                        ) : (
                          <span title="Classmate Nickname"><EyeOff className="w-3 h-3 text-slate-400 inline ml-0.5" /></span>
                        )}
                      </div>

                      <div className="flex items-center gap-3 text-slate-500">
                        <span className="inline-flex items-center gap-1" title="Team members">
                          <Users className="w-3.5 h-3.5" />
                          <span>{idea.team_size}</span>
                        </span>
                        <span className="inline-flex items-center gap-1" title="Comments">
                          <MessageSquare className="w-3.5 h-3.5" />
                          <span>{idea.comment_count}</span>
                        </span>
                      </div>
                    </div>

                    {/* Reactions Bar (No downvotes, positive support signals) */}
                    <div className="flex items-center justify-between gap-1 pt-1 border-t border-slate-200/60">
                      <div className="flex items-center gap-1.5">
                        <button
                          type="button"
                          onClick={(e) => handleToggleReaction(e, idea.id, "great_idea")}
                          className={`inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs font-semibold transition-colors ${
                            hasGreat
                              ? "bg-indigo-100 text-indigo-800 border border-indigo-300"
                              : "bg-white text-slate-600 border border-slate-200 hover:bg-slate-100"
                          }`}
                          title="Great Idea"
                        >
                          <ThumbsUp className="w-3 h-3 text-indigo-600" />
                          <span>{reactions.great_idea_count}</span>
                        </button>

                        <button
                          type="button"
                          onClick={(e) => handleToggleReaction(e, idea.id, "i_can_help")}
                          className={`inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs font-semibold transition-colors ${
                            hasHelp
                              ? "bg-emerald-100 text-emerald-800 border border-emerald-300"
                              : "bg-white text-slate-600 border border-slate-200 hover:bg-slate-100"
                          }`}
                          title="I Can Help"
                        >
                          <HandHelping className="w-3 h-3 text-emerald-600" />
                          <span>{reactions.i_can_help_count}</span>
                        </button>

                        <button
                          type="button"
                          onClick={(e) => handleToggleReaction(e, idea.id, "needs_a_closer_look")}
                          className={`inline-flex items-center gap-1 px-2 py-1 rounded-md text-xs font-semibold transition-colors ${
                            hasLook
                              ? "bg-amber-100 text-amber-800 border border-amber-300"
                              : "bg-white text-slate-600 border border-slate-200 hover:bg-slate-100"
                          }`}
                          title="Needs A Closer Look"
                        >
                          <SearchCode className="w-3 h-3 text-amber-600" />
                          <span>{reactions.needs_a_closer_look_count}</span>
                        </button>
                      </div>

                      <Link
                        href={`/ideas/${idea.id}`}
                        className="text-xs font-bold text-indigo-600 hover:text-indigo-800 inline-flex items-center gap-1"
                      >
                        <span>Collaborate</span>
                        <ArrowRight className="w-3.5 h-3.5" />
                      </Link>
                    </div>
                  </div>
                </Card>
              );
            })}
          </div>
        )}

        {/* Create Idea Modal */}
        {showCreateModal && (
          <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4 overflow-y-auto">
            <div className="bg-white rounded-2xl max-w-2xl w-full p-6 sm:p-8 space-y-6 shadow-xl border border-slate-200 my-8">
              <div className="flex items-center justify-between border-b border-slate-200 pb-4">
                <div className="flex items-center gap-2.5">
                  <span className="p-2 bg-indigo-50 text-indigo-600 rounded-lg">
                    <Lightbulb className="w-5 h-5" />
                  </span>
                  <div>
                    <h2 className="text-xl font-bold text-slate-900">Post New Campus Idea</h2>
                    <p className="text-xs text-slate-500">Share your vision and assemble a student project team</p>
                  </div>
                </div>
                <button
                  onClick={() => setShowCreateModal(false)}
                  className="text-slate-400 hover:text-slate-600 p-1"
                >
                  <X className="w-5 h-5" />
                </button>
              </div>

              {actionError && (
                <AlertBanner
                  variant="error"
                  title="Validation Error"
                  onDismiss={() => setActionError(null)}
                >
                  {actionError}
                </AlertBanner>
              )}

              <form onSubmit={handleCreateIdea} className="space-y-4">
                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1">
                    Project / Startup Title *
                  </label>
                  <Input
                    placeholder="e.g. Automated Campus Attendance via BLE Beacons"
                    value={newTitle}
                    onChange={(e) => setNewTitle(e.target.value)}
                    required
                  />
                </div>

                <div>
                  <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1">
                    Problem & Technical Scope *
                  </label>
                  <textarea
                    rows={4}
                    placeholder="Describe the real-world problem you are addressing, your proposed engineering solution, and high-level architecture..."
                    value={newProblem}
                    onChange={(e) => setNewProblem(e.target.value)}
                    className="w-full p-3 text-xs sm:text-sm rounded-lg border border-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500 focus:border-indigo-500"
                    required
                  />
                  <p className="mt-1 text-[11px] text-slate-500">
                    Reminder: Do NOT include phone numbers or email addresses in public posts.
                  </p>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1">
                      Skills Needed (comma-separated)
                    </label>
                    <Input
                      placeholder="e.g. Python, OpenCV, React Native"
                      value={newSkills}
                      onChange={(e) => setNewSkills(e.target.value)}
                    />
                  </div>

                  <div>
                    <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1">
                      Roles Needed (comma-separated)
                    </label>
                    <Input
                      placeholder="e.g. Firmware Engineer, Mobile Dev"
                      value={newRoles}
                      onChange={(e) => setNewRoles(e.target.value)}
                    />
                  </div>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1">
                      Development Stage
                    </label>
                    <select
                      value={newStage}
                      onChange={(e) => setNewStage(e.target.value as BoardIdeaStage)}
                      className="w-full p-2.5 text-xs sm:text-sm rounded-lg border border-slate-200 focus:outline-none focus:ring-2 focus:ring-indigo-500 bg-white"
                    >
                      <option value="concept">Concept (Idea & Planning)</option>
                      <option value="prototyping">Prototyping (Active build)</option>
                      <option value="mvp">MVP (Working system)</option>
                      <option value="scaling">Scaling (Deployment & expansion)</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-bold uppercase tracking-wider text-slate-700 mb-1">
                      Tags (comma-separated)
                    </label>
                    <Input
                      placeholder="e.g. iot, ai, web, sustainability"
                      value={newTags}
                      onChange={(e) => setNewTags(e.target.value)}
                    />
                  </div>
                </div>

                {/* Nickname & Privacy Controls */}
                <div className="p-4 rounded-xl bg-slate-50 border border-slate-200/90 space-y-3">
                  <div className="flex items-center gap-2">
                    <Lock className="w-4 h-4 text-indigo-600" />
                    <span className="text-xs font-bold text-slate-900 uppercase tracking-wide">
                      Student Anonymity & Display Settings
                    </span>
                  </div>

                  <div>
                    <label className="block text-xs font-semibold text-slate-700 mb-1">
                      Public Display Nickname
                    </label>
                    <Input
                      placeholder="e.g. QuantumPenguin"
                      value={newNickname}
                      onChange={(e) => setNewNickname(e.target.value)}
                      required
                    />
                    <p className="mt-1 text-[11px] text-slate-500">
                      Classmates will see only this nickname until you choose to reveal your name. College admins can always view your verified student account for safety.
                    </p>
                  </div>

                  <div className="flex items-center gap-2 pt-1">
                    <input
                      type="checkbox"
                      id="revealNameCheck"
                      checked={newRevealName}
                      onChange={(e) => setNewRevealName(e.target.checked)}
                      className="w-4 h-4 text-indigo-600 rounded border-slate-300 focus:ring-indigo-500"
                    />
                    <label htmlFor="revealNameCheck" className="text-xs text-slate-700 font-medium">
                      Reveal my real name ({currentUser?.full_name}) publicly on this idea from the start
                    </label>
                  </div>

                  <div className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      id="consentFeaturedCheck"
                      checked={newConsentFeatured}
                      onChange={(e) => setNewConsentFeatured(e.target.checked)}
                      className="w-4 h-4 text-indigo-600 rounded border-slate-300 focus:ring-indigo-500"
                    />
                    <label htmlFor="consentFeaturedCheck" className="text-xs text-slate-700 font-medium">
                      Allow college administrator to feature this project on the campus board
                    </label>
                  </div>
                </div>

                {/* Code of Conduct Acceptance */}
                <div className="p-3.5 rounded-xl bg-indigo-50/60 border border-indigo-200 text-xs text-indigo-900 space-y-2">
                  <div className="font-bold flex items-center gap-1.5">
                    <CheckCircle2 className="w-4 h-4 text-indigo-600" />
                    <span>Student Collaboration Code of Conduct</span>
                  </div>
                  <p className="text-[11px] text-indigo-800 leading-relaxed">
                    By submitting, I agree to treat peers with mutual respect, refrain from academic dishonesty or harassment, keep project communication professional, and comply with campus intellectual property guidelines.
                  </p>
                  <div className="flex items-center gap-2 pt-1">
                    <input
                      type="checkbox"
                      id="acceptConductCheck"
                      checked={acceptConduct}
                      onChange={(e) => setAcceptConduct(e.target.checked)}
                      className="w-4 h-4 text-indigo-600 rounded border-indigo-300 focus:ring-indigo-500"
                      required
                    />
                    <label htmlFor="acceptConductCheck" className="text-xs font-bold text-indigo-950">
                      I accept the Campus Collaboration Code of Conduct *
                    </label>
                  </div>
                </div>

                <div className="flex items-center justify-end gap-3 pt-4 border-t border-slate-200">
                  <Button
                    type="button"
                    variant="secondary"
                    size="md"
                    onClick={() => setShowCreateModal(false)}
                  >
                    Cancel
                  </Button>
                  <Button
                    type="submit"
                    variant="primary"
                    size="md"
                    isLoading={isSubmittingIdea}
                    disabled={!acceptConduct}
                  >
                    Post Idea to Campus
                  </Button>
                </div>
              </form>
            </div>
          </div>
        )}

        {/* Report Modal */}
        {reportingIdea && (
          <div className="fixed inset-0 z-50 bg-slate-900/40 backdrop-blur-xs flex items-center justify-center p-4">
            <div className="bg-white rounded-2xl max-w-md w-full p-6 space-y-5 shadow-xl border border-slate-200">
              <div className="flex items-center justify-between border-b border-slate-200 pb-3">
                <div className="flex items-center gap-2 text-rose-700">
                  <Flag className="w-5 h-5 text-rose-600" />
                  <h3 className="text-lg font-bold">Report Content</h3>
                </div>
                <button onClick={() => setReportingIdea(null)} className="text-slate-400 hover:text-slate-600">
                  <X className="w-5 h-5" />
                </button>
              </div>

              <p className="text-xs text-slate-600 leading-relaxed">
                Reports are sent directly to your College Administrator moderation queue. Please describe the violation.
              </p>

              <form onSubmit={handleSubmitReport} className="space-y-4">
                <div>
                  <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                    Violation Reason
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
                    <option value="Plagiarism or IP infringement">Plagiarism or IP infringement</option>
                    <option value="Other code of conduct breach">Other code of conduct breach</option>
                  </select>
                </div>

                <div>
                  <label className="block text-xs font-bold text-slate-700 uppercase mb-1">
                    Additional Details (Optional)
                  </label>
                  <textarea
                    rows={3}
                    placeholder="Provide additional context for college administrators..."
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
                    onClick={() => setReportingIdea(null)}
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
