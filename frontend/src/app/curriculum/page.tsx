import { redirect } from "next/navigation";

/** Compatibility route: the semester roadmap is now /my-learning Weekly Plan. */
export default function CurriculumPage() {
  redirect("/my-learning?view=week");
}
