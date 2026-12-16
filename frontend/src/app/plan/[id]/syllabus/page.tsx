import { redirect } from "next/navigation";

/** Compatibility route: the full syllabus is now the Syllabus section of /my-learning. */
export default async function PlanSyllabusPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const planId = Number(id) || 0;
  redirect(`/my-learning?view=syllabus${planId ? `&plan=${planId}` : ""}`);
}
