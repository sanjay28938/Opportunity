"use client";

import Link from "next/link";
import Card from "@/components/ui/Card";
import AlertBanner from "@/components/ui/AlertBanner";
import { ArrowLeft } from "lucide-react";

export default function PrivacyPage() {
  const contactEmail =
    process.env.NEXT_PUBLIC_CONTACT_EMAIL || "contact@opportunityai.org";

  return (
    <div className="max-w-3xl mx-auto py-8 sm:py-12 px-4 pb-24">
      {/* Back button */}
      <div className="mb-6">
        <Link
          href="/"
          className="text-xs font-semibold text-slate-500 hover:text-indigo-600 transition-colors inline-flex items-center gap-1.5"
        >
          <ArrowLeft className="w-3.5 h-3.5" />
          <span>Back to Home</span>
        </Link>
      </div>

      <Card className="border-slate-200/90 shadow-xs" padding="lg">
        {/* Draft Notice Banner */}
        <div className="mb-8">
          <AlertBanner variant="warning" title="MVP Legal Notice (Draft Policy)">
            This document is a plain-language draft privacy policy for the OpportunityAI Minimum Viable Product (MVP). It outlines our actual data handling and retention practices, but must be formally reviewed by qualified legal counsel prior to full public and commercial deployment.
          </AlertBanner>
        </div>

        <h1 className="text-3xl font-extrabold text-slate-900 tracking-tight mb-2">
          Privacy Policy
        </h1>
        <p className="text-xs text-slate-500 mb-8">
          Last updated: October 2026 &middot; Student Data Commitment
        </p>

        <div className="space-y-8 text-sm text-slate-700 leading-relaxed">
          {/* Section 1 */}
          <section>
            <h2 className="text-lg font-bold text-slate-900 mb-2">
              1. What Data We Collect
            </h2>
            <p className="mb-3">
              We collect only the bare minimum information needed to construct your personalized career plan:
            </p>
            <ul className="list-disc pl-5 space-y-1.5 text-slate-600 text-xs">
              <li>
                <strong>Account credentials:</strong> Your name, student email address, and securely salted bcrypt password hash.
              </li>
              <li>
                <strong>Academic background:</strong> College or university name, degree/course (e.g., B.Tech CSE), and current year of study.
              </li>
              <li>
                <strong>Career preferences:</strong> Selected target career track (Web Developer or Data/AI Beginner), current self-declared technical skills, learning interests, weekly dedicated hours, and an optional brief goal statement.
              </li>
            </ul>
          </section>

          {/* Section 2 */}
          <section>
            <h2 className="text-lg font-bold text-slate-900 mb-2">
              2. How We Use Your Data
            </h2>
            <p>
              Your data is used <strong>solely</strong> to assess your qualitative role fit, identify missing skill prerequisites, pace a week-by-week learning roadmap, and suggest distinctive resume projects. We do not use your information to train AI models or profile you for third-party commercial advertising.
            </p>
          </section>

          {/* Section 3 */}
          <section>
            <h2 className="text-lg font-bold text-slate-900 mb-2">
              3. Who Sees Your Data (Data Boundaries)
            </h2>
            <p className="mb-3">
              We respect your confidentiality:
            </p>
            <ul className="list-disc pl-5 space-y-1.5 text-slate-600 text-xs">
              <li>
                <strong>AI Provider:</strong> Google Gemini API processes your academic profile data in structured prompts to return your career roadmap. Google’s enterprise API terms ensure data submitted via the API is not used to train foundational models.
              </li>
              <li>
                <strong>No Data Selling:</strong> We <strong>never</strong> sell, rent, or trade your personal or academic data to third parties, data brokers, or advertisers.
              </li>
              <li>
                <strong>Recruiters &amp; Companies:</strong> We never share your profile, skills, or contact information with recruiters, placement agencies, or hiring managers without your explicit, opt-in consent.
              </li>
            </ul>
          </section>

          {/* Section 4 */}
          <section>
            <h2 className="text-lg font-bold text-slate-900 mb-2">
              4. Complete Account Deletion &amp; Right to Erasure
            </h2>
            <p className="mb-3">
              You own your data. You may permanently erase your entire digital footprint at any time:
            </p>
            <div className="p-4 bg-slate-50 border border-slate-200/80 rounded-2xl text-xs space-y-2">
              <p>
                <strong>How to delete:</strong> Navigate to your{" "}
                <Link href="/settings" className="text-indigo-600 underline font-semibold">
                  Settings Page
                </Link>
                , go to the <strong>Danger Zone</strong>, and confirm account deletion.
              </p>
              <p>
                <strong>What happens:</strong> Your user account, student profile, generated career plans, and checklist steps are permanently deleted from our primary database. Access-restricted backups may retain copies until they expire under the backup retention schedule; deletion from backups occurs on expiry/rotation (retention periods pending legal review — see draft notice above).
              </p>
            </div>
          </section>

          {/* Section 5 */}
          <section>
            <h2 className="text-lg font-bold text-slate-900 mb-2">
              5. Questions and Contact
            </h2>
            <p>
              If you have any questions regarding our data practices or wish to submit an inquiry, contact our team directly at{" "}
              <a
                href={`mailto:${contactEmail}`}
                className="text-indigo-600 underline font-medium"
              >
                {contactEmail}
              </a>
              .
            </p>
          </section>
        </div>
      </Card>
    </div>
  );
}
