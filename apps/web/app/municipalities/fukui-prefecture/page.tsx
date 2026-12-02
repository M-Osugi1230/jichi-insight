import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "福井県｜福井県長期ビジョン・財政・知事公約・県議会",
  description: "福井県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/fukui-prefecture") },
};

export default function FukuiPrefecturePage() {
  return <TohokuMunicipalityReview slug="fukui-prefecture" />;
}
