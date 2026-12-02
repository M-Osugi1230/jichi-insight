import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "富山県｜富山県総合計画・財政・知事公約・県議会",
  description: "富山県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/toyama-prefecture") },
};

export default function ToyamaPrefecturePage() {
  return <TohokuMunicipalityReview slug="toyama-prefecture" />;
}
