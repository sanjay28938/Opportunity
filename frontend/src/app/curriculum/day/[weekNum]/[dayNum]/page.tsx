import { redirect } from "next/navigation";

/** Compatibility route: deep link into My Learning Day detail. */
export default async function CurriculumDayPage({ params }: { params: Promise<{ weekNum: string; dayNum: string }> }) {
  const { weekNum, dayNum } = await params;
  const week = Number(weekNum) || 1;
  const day = Number(dayNum) || 1;
  redirect(`/my-learning?view=day&week=${week}&day=${day}`);
}
