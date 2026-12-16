import { redirect } from "next/navigation";

/** Compatibility route: deep link into My Learning Weekly Plan. */
export default async function CurriculumWeekPage({ params }: { params: Promise<{ weekNum: string }> }) {
  const { weekNum } = await params;
  const week = Number(weekNum) || 1;
  redirect(`/my-learning?view=week&week=${week}`);
}
