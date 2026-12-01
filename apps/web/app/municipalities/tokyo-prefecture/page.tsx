import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "東京都｜2050東京戦略・財政・知事公約・都議会",
  description: "東京都の現行計画、当初予算、決算、重点事業、知事公約と都議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/tokyo-prefecture") },
};

export default function TokyoPrefecturePage() {
  return <TohokuMunicipalityReview slug="tokyo-prefecture" />;
}
