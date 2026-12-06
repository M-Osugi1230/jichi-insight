import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "三重県｜強じんな美し国ビジョンみえ・みえ元気プラン・財政・知事公約・県議会",
  description: "三重県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/mie-prefecture") },
};

export default function MiePrefecturePage() {
  return <TohokuMunicipalityReview slug="mie-prefecture" />;
}
