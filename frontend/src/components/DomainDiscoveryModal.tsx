"use client";

import { useState } from "react";
import { Domain } from "@/types";
import {
  Compass,
  X,
  Check,
  ArrowLeft,
  ArrowRight,
  Target,
  RefreshCw,
  Globe,
  Coffee,
  BarChart3,
  FileCode,
  Palette,
  Landmark,
  TrendingUp,
  Zap,
  Rocket,
  CreditCard,
  Bot,
  Boxes,
  Sparkles,
  Puzzle,
  Ruler,
  Settings,
  Laptop,
  Building2,
  Cloud,
} from "lucide-react";

interface DomainDiscoveryModalProps {
  isOpen: boolean;
  onClose: () => void;
  domains: Domain[];
  onSelectDomain: (domainId: number) => void;
}

interface QuestionOption {
  text: string;
  subtext: string;
  icon: string;
  weights: {
    web: number;
    java: number;
    data: number;
    python: number;
  };
}

interface QuizQuestion {
  title: string;
  description: string;
  options: QuestionOption[];
}

function renderOptionIcon(icon: string) {
  switch (icon) {
    case "globe":
      return <Globe className="w-5 h-5 text-indigo-600" />;
    case "coffee":
      return <Coffee className="w-5 h-5 text-indigo-600" />;
    case "barchart":
      return <BarChart3 className="w-5 h-5 text-indigo-600" />;
    case "code":
      return <FileCode className="w-5 h-5 text-indigo-600" />;
    case "palette":
      return <Palette className="w-5 h-5 text-indigo-600" />;
    case "landmark":
      return <Landmark className="w-5 h-5 text-indigo-600" />;
    case "trending-up":
      return <TrendingUp className="w-5 h-5 text-indigo-600" />;
    case "zap":
      return <Zap className="w-5 h-5 text-indigo-600" />;
    case "rocket":
      return <Rocket className="w-5 h-5 text-indigo-600" />;
    case "credit-card":
      return <CreditCard className="w-5 h-5 text-indigo-600" />;
    case "bot":
      return <Bot className="w-5 h-5 text-indigo-600" />;
    case "boxes":
      return <Boxes className="w-5 h-5 text-indigo-600" />;
    case "sparkles":
      return <Sparkles className="w-5 h-5 text-indigo-600" />;
    case "puzzle":
      return <Puzzle className="w-5 h-5 text-indigo-600" />;
    case "ruler":
      return <Ruler className="w-5 h-5 text-indigo-600" />;
    case "settings":
      return <Settings className="w-5 h-5 text-indigo-600" />;
    case "laptop":
      return <Laptop className="w-5 h-5 text-indigo-600" />;
    case "building":
      return <Building2 className="w-5 h-5 text-indigo-600" />;
    case "cloud":
      return <Cloud className="w-5 h-5 text-indigo-600" />;
    default:
      return <Sparkles className="w-5 h-5 text-indigo-600" />;
  }
}

const QUIZ_QUESTIONS: QuizQuestion[] = [
  {
    title: "1. What type of creations excite you the most?",
    description: "Think about what kind of software product you would love to build from scratch.",
    options: [
      {
        icon: "globe",
        text: "Interactive Web Interfaces & Apps",
        subtext: "Snappy, responsive web applications, interactive dashboards, and intuitive user experiences.",
        weights: { web: 3, python: 1, java: 0, data: 0 },
      },
      {
        icon: "coffee",
        text: "Enterprise Systems & Banking Backends",
        subtext: "High-concurrency transaction services, secure corporate systems, and robust enterprise architecture.",
        weights: { web: 0, java: 3, python: 1, data: 0 },
      },
      {
        icon: "barchart",
        text: "Data Insights & Business Intelligence",
        subtext: "Digging into SQL databases, discovering statistical trends, and predicting business outcomes.",
        weights: { web: 0, java: 0, data: 3, python: 1 },
      },
      {
        icon: "code",
        text: "Fast Cloud APIs & Automation",
        subtext: "Writing clean REST APIs, background task workers, automation bots, and cloud microservices.",
        weights: { web: 1, java: 1, data: 1, python: 3 },
      },
    ],
  },
  {
    title: "2. What is your preferred problem-solving style?",
    description: "When tackling a challenge, which approach feels most natural and satisfying to you?",
    options: [
      {
        icon: "palette",
        text: "Visual & UX-First",
        subtext: "I love immediate visual feedback — seeing how components render, respond, and feel to users.",
        weights: { web: 3, python: 0, java: 0, data: 1 },
      },
      {
        icon: "landmark",
        text: "Strict Object-Oriented Design",
        subtext: "I like structured patterns, type safety, modular inheritance, and robust system integrity.",
        weights: { web: 1, java: 3, python: 1, data: 0 },
      },
      {
        icon: "trending-up",
        text: "Analytical & Pattern-Driven",
        subtext: "I ask 'what do the numbers say?', analyze distributions, and visualize insights in charts.",
        weights: { web: 0, java: 0, data: 3, python: 1 },
      },
      {
        icon: "zap",
        text: "Concise & Pragmatic Scripting",
        subtext: "I prefer clean, readable syntax, rapid iteration, and orchestrating server libraries.",
        weights: { web: 1, java: 1, data: 1, python: 3 },
      },
    ],
  },
  {
    title: "3. Which dream project would you be proudest to demo?",
    description: "Imagine walking into a campus placement interview with this portfolio centerpiece.",
    options: [
      {
        icon: "rocket",
        text: "A Collaborative SaaS Web App",
        subtext: "A Notion or Figma-like tool with real-time UI, responsive themes, and live user collaboration.",
        weights: { web: 3, python: 1, java: 0, data: 0 },
      },
      {
        icon: "credit-card",
        text: "A High-Throughput Fintech Engine",
        subtext: "A high-concurrency transaction pipeline with microservices, Redis caching, and Kafka events.",
        weights: { web: 0, java: 3, python: 1, data: 0 },
      },
      {
        icon: "bot",
        text: "An AI-Powered Executive Dashboard",
        subtext: "A financial intelligence platform predicting customer churn with charts and automated recommendations.",
        weights: { web: 1, java: 0, data: 3, python: 1 },
      },
      {
        icon: "boxes",
        text: "A Scalable Cloud API with Docker",
        subtext: "A production-grade REST API backend with async Celery task queues, database pools, and CI/CD.",
        weights: { web: 1, java: 1, data: 1, python: 3 },
      },
    ],
  },
  {
    title: "4. How do you feel about mathematics vs visual interface design?",
    description: "Different tech domains balance creative visual styling vs statistical logic differently.",
    options: [
      {
        icon: "sparkles",
        text: "I Prefer Visual Styling over Math",
        subtext: "I enjoy CSS layouts, UI animations, and client-side logic much more than statistical math.",
        weights: { web: 3, python: 1, java: 0, data: 0 },
      },
      {
        icon: "puzzle",
        text: "I Prefer System Architecture & Algorithms",
        subtext: "I enjoy data structures, concurrency, relational schemas, and design patterns over visual design.",
        weights: { web: 0, java: 3, python: 2, data: 1 },
      },
      {
        icon: "ruler",
        text: "I Am Comfortable with Statistics & SQL",
        subtext: "I enjoy working with tables, aggregation queries, statistical formulas, and data models.",
        weights: { web: 0, java: 0, data: 3, python: 1 },
      },
      {
        icon: "settings",
        text: "I Prefer Backend Logic & Tool Integration",
        subtext: "I like writing business logic, connecting external APIs, and building server pipelines.",
        weights: { web: 1, java: 2, data: 1, python: 3 },
      },
    ],
  },
  {
    title: "5. What is your primary placement & career target?",
    description: "Where do you see yourself working after graduating from college?",
    options: [
      {
        icon: "laptop",
        text: "Frontend / Full-Stack Web Developer",
        subtext: "At high-growth tech startups, digital product studios, or global web agencies.",
        weights: { web: 3, python: 1, java: 0, data: 0 },
      },
      {
        icon: "building",
        text: "Enterprise Software Specialist / Java Developer",
        subtext: "At multinational IT consultancies, global investment banks, and enterprise corporate tech.",
        weights: { web: 0, java: 3, python: 1, data: 0 },
      },
      {
        icon: "barchart",
        text: "Data Analyst, BI Specialist, or Applied AI Analyst",
        subtext: "In consulting firms, financial services, analytics centers of excellence, or ecommerce brands.",
        weights: { web: 0, java: 0, data: 3, python: 1 },
      },
      {
        icon: "cloud",
        text: "Python Backend Developer / Cloud Systems Specialist",
        subtext: "Building modern backend infrastructure, automation workflows, and microservice APIs.",
        weights: { web: 1, java: 1, data: 1, python: 3 },
      },
    ],
  },
];

const DOMAIN_RATIONALES: Record<string, string> = {
  web: "Your answers highlight a strong affinity for immediate visual feedback, creative user interface design, and building responsive products that end users interact with every day.",
  java: "Your answers reflect a preference for structured object-oriented architecture, enterprise software reliability, high concurrency, and mission-critical corporate backend services.",
  data: "Your responses demonstrate analytical thinking, a curiosity for uncovering patterns from data, and an interest in business metrics and predictive intelligence.",
  python: "Your choices show a passion for clean, readable code, rapid REST API development, asynchronous background workers, and modern cloud backend systems.",
};

export default function DomainDiscoveryModal({
  isOpen,
  onClose,
  domains,
  onSelectDomain,
}: DomainDiscoveryModalProps) {
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [selectedAnswers, setSelectedAnswers] = useState<number[]>([]);
  const [quizFinished, setQuizFinished] = useState(false);

  if (!isOpen) return null;

  const currentQuestion = QUIZ_QUESTIONS[currentQuestionIndex];
  const isLastQuestion = currentQuestionIndex === QUIZ_QUESTIONS.length - 1;

  const handleSelectOption = (optionIndex: number) => {
    const updated = [...selectedAnswers];
    updated[currentQuestionIndex] = optionIndex;
    setSelectedAnswers(updated);
  };

  const handleNext = () => {
    if (selectedAnswers[currentQuestionIndex] === undefined) return;
    if (isLastQuestion) {
      setQuizFinished(true);
    } else {
      setCurrentQuestionIndex((prev) => prev + 1);
    }
  };

  const handleBack = () => {
    if (currentQuestionIndex > 0) {
      setCurrentQuestionIndex((prev) => prev - 1);
    }
  };

  const handleReset = () => {
    setCurrentQuestionIndex(0);
    setSelectedAnswers([]);
    setQuizFinished(false);
  };

  // Calculate scores when quiz is finished
  const calculateResults = () => {
    const scores = { web: 0, java: 0, data: 0, python: 0 };
    selectedAnswers.forEach((optIdx, qIdx) => {
      if (optIdx !== undefined && QUIZ_QUESTIONS[qIdx]) {
        const option = QUIZ_QUESTIONS[qIdx].options[optIdx];
        if (option) {
          scores.web += option.weights.web;
          scores.java += option.weights.java;
          scores.data += option.weights.data;
          scores.python += option.weights.python;
        }
      }
    });

    const maxPoints = QUIZ_QUESTIONS.length * 3; // 15
    const getPercentage = (pts: number) => Math.min(98, Math.max(35, Math.round((pts / maxPoints) * 100)));

    const matchScores = [
      { key: "web", nameMatcher: "web", percent: getPercentage(scores.web) },
      { key: "java", nameMatcher: "java", percent: getPercentage(scores.java) },
      { key: "data", nameMatcher: "data", percent: getPercentage(scores.data) },
      { key: "python", nameMatcher: "python", percent: getPercentage(scores.python) },
    ];

    matchScores.sort((a, b) => b.percent - a.percent);
    const topKey = matchScores[0].key;

    // Find corresponding actual Domain from domains list
    const findDomain = (key: string) => {
      return (
        domains.find((d) => d.name.toLowerCase().includes(key)) ||
        domains[0]
      );
    };

    const topDomain = findDomain(topKey);

    return {
      topKey,
      topDomain,
      topPercent: matchScores[0].percent,
      matchScores: matchScores.map((m) => ({
        ...m,
        domain: findDomain(m.key),
      })),
      rationale: DOMAIN_RATIONALES[topKey] || DOMAIN_RATIONALES.web,
    };
  };

  const results = quizFinished ? calculateResults() : null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 backdrop-blur-xs p-4 animate-in fade-in duration-150"
      role="dialog"
      aria-modal="true"
      aria-labelledby="domain-discovery-title"
    >
      <div className="bg-white rounded-3xl max-w-xl w-full p-6 sm:p-8 shadow-2xl border border-slate-200/90 overflow-hidden relative max-h-[90vh] flex flex-col justify-between">
        {/* Header */}
        <div className="flex items-center justify-between pb-4 border-b border-slate-100 mb-4">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 rounded-xl bg-indigo-50 border border-indigo-100 text-indigo-600 flex items-center justify-center shrink-0">
              <Compass className="w-5 h-5 text-indigo-600" />
            </div>
            <div>
              <h2 id="domain-discovery-title" className="text-lg font-bold text-slate-900">
                AI Career Domain Discovery
              </h2>
              <p className="text-xs text-slate-500">
                {!quizFinished
                  ? `Question ${currentQuestionIndex + 1} of ${QUIZ_QUESTIONS.length}`
                  : "Personalized Career Recommendations"}
              </p>
            </div>
          </div>
          <button
            type="button"
            onClick={onClose}
            className="w-8 h-8 rounded-lg text-slate-400 hover:text-slate-600 hover:bg-slate-100 flex items-center justify-center transition-colors"
            aria-label="Close dialog"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        {/* Quiz Body */}
        {!quizFinished ? (
          <div className="space-y-4 overflow-y-auto pr-1">
            {/* Progress bar */}
            <div className="w-full bg-slate-100 rounded-full h-1.5 overflow-hidden">
              <div
                className="bg-indigo-600 h-1.5 rounded-full transition-all duration-300"
                style={{
                  width: `${((currentQuestionIndex + 1) / QUIZ_QUESTIONS.length) * 100}%`,
                }}
              />
            </div>

            <div>
              <h3 className="text-base font-bold text-slate-900">
                {currentQuestion.title}
              </h3>
              <p className="text-xs text-slate-500 mt-0.5">
                {currentQuestion.description}
              </p>
            </div>

            <div className="space-y-2.5 pt-1">
              {currentQuestion.options.map((opt, idx) => {
                const isSelected = selectedAnswers[currentQuestionIndex] === idx;
                return (
                  <div
                    key={idx}
                    onClick={() => handleSelectOption(idx)}
                    className={`p-3.5 rounded-xl border-2 cursor-pointer transition-all flex items-start gap-3 ${
                      isSelected
                        ? "border-indigo-600 bg-indigo-50/50 shadow-2xs"
                        : "border-slate-200 hover:border-indigo-300 bg-white"
                    }`}
                  >
                    <div className="w-9 h-9 rounded-xl bg-indigo-50 border border-indigo-100 flex items-center justify-center shrink-0">
                      {renderOptionIcon(opt.icon)}
                    </div>
                    <div className="min-w-0 flex-1">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-slate-900 block">
                          {opt.text}
                        </span>
                        <div
                          className={`w-4 h-4 rounded-full border-2 flex items-center justify-center shrink-0 ${
                            isSelected
                              ? "border-indigo-600 bg-indigo-600 text-white"
                              : "border-slate-300 bg-white"
                          }`}
                        >
                          {isSelected && <Check className="w-2.5 h-2.5 stroke-[2.5]" />}
                        </div>
                      </div>
                      <p className="text-[11px] text-slate-500 mt-0.5 leading-relaxed">
                        {opt.subtext}
                      </p>
                    </div>
                  </div>
                );
              })}
            </div>

            {/* Navigation Footer */}
            <div className="pt-4 border-t border-slate-100 flex items-center justify-between">
              <button
                type="button"
                onClick={handleBack}
                disabled={currentQuestionIndex === 0}
                className="px-4 py-2 border border-slate-200 text-slate-600 hover:bg-slate-50 rounded-xl text-xs font-semibold transition-colors disabled:opacity-40 flex items-center gap-1.5"
              >
                <ArrowLeft className="w-3.5 h-3.5" />
                <span>Back</span>
              </button>

              <button
                type="button"
                onClick={handleNext}
                disabled={selectedAnswers[currentQuestionIndex] === undefined}
                className="px-5 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-xs font-bold transition-all shadow-xs disabled:opacity-50 flex items-center gap-1.5"
              >
                <span>{isLastQuestion ? "View Recommendations" : "Next Question"}</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        ) : (
          /* Results View */
          results && (
            <div className="space-y-4 overflow-y-auto pr-1">
              {/* Recommendation Callout */}
              <div className="p-5 sm:p-6 rounded-2xl bg-indigo-50/60 border border-indigo-200 text-center shadow-xs">
                <div className="w-12 h-12 rounded-2xl bg-white border border-indigo-100 shadow-2xs flex items-center justify-center mx-auto mb-3">
                  <Target className="w-6 h-6 text-indigo-600" />
                </div>
                <span className="px-3 py-1 rounded-full text-[10px] font-black uppercase tracking-wider bg-indigo-600 text-white shadow-2xs">
                  {results.topPercent}% Fit Match
                </span>
                <h3 className="text-xl font-black text-slate-900 mt-2">
                  {results.topDomain.name}
                </h3>
                <p className="text-xs text-slate-600 mt-1 max-w-md mx-auto leading-relaxed">
                  {results.rationale}
                </p>
              </div>

              {/* All Domain Match Breakdown */}
              <div>
                <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 block mb-2">
                  Match Breakdown Across Domains
                </span>
                <div className="space-y-2">
                  {results.matchScores.map((item) => (
                    <div
                      key={item.key}
                      onClick={() => {
                        onSelectDomain(item.domain.id);
                        onClose();
                      }}
                      className="p-3 bg-slate-50 hover:bg-indigo-50/40 rounded-xl border border-slate-200 hover:border-indigo-300 transition cursor-pointer flex items-center justify-between gap-3"
                    >
                      <div className="min-w-0 flex-1">
                        <div className="flex items-center justify-between text-xs font-bold text-slate-800 mb-1">
                          <span className="truncate">{item.domain.name}</span>
                          <span className="text-indigo-600 font-extrabold">{item.percent}%</span>
                        </div>
                        <div className="w-full bg-slate-200 rounded-full h-1.5 overflow-hidden">
                          <div
                            className="bg-indigo-600 h-1.5 rounded-full"
                            style={{ width: `${item.percent}%` }}
                          />
                        </div>
                      </div>
                      <span className="text-[10px] font-bold text-indigo-700 bg-white border border-indigo-200 px-2 py-1 rounded-md shrink-0">
                        Choose
                      </span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Actions */}
              <div className="pt-3 border-t border-slate-100 flex flex-col sm:flex-row items-center justify-between gap-2.5">
                <button
                  type="button"
                  onClick={handleReset}
                  className="w-full sm:w-auto px-4 py-2 text-slate-600 hover:text-slate-900 hover:bg-slate-100 rounded-xl text-xs font-semibold transition-colors flex items-center justify-center gap-1.5"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  <span>Retake Quiz</span>
                </button>

                <button
                  type="button"
                  onClick={() => {
                    onSelectDomain(results.topDomain.id);
                    onClose();
                  }}
                  className="w-full sm:w-auto px-6 py-2.5 bg-indigo-600 hover:bg-indigo-700 text-white rounded-xl text-xs font-bold transition shadow-xs flex items-center justify-center gap-1.5"
                >
                  <span>Select Recommended Track &amp; Continue</span>
                  <ArrowRight className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          )
        )}
      </div>
    </div>
  );
}
