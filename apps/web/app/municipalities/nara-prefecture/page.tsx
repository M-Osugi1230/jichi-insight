import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "奈良県｜奈良県政策集＜令和8年度版＞・財政・知事の任期・県議会",
  description: "奈良県の現行計画、当初予算、決算、重点事業、知事の任期と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/nara-prefecture") },
};

export default function NaraPrefecturePage() {
  return <TohokuMunicipalityReview slug="nara-prefecture" />;
}
