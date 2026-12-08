import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "長崎県｜長崎県総合計画 みんなの未来図2030・財政・知事公約・県議会",
  description: "長崎県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/nagasaki-prefecture") },
};

export default function NagasakiPrefecturePage() {
  return <TohokuMunicipalityReview slug="nagasaki-prefecture" />;
}
