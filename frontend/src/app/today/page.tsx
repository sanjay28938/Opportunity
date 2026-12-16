import { redirect } from "next/navigation";

/** Compatibility route: Today is now the Today section of /my-learning. */
export default function TodayPage() {
  redirect("/my-learning?view=today");
}
