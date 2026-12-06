import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "長野県｜しあわせ信州創造プラン3.0・財政・知事公約・県議会",
  description: "長野県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/nagano-prefecture") },
};

export default function NaganoPrefecturePage() {
  return <TohokuMunicipalityReview slug="nagano-prefecture" />;
}
