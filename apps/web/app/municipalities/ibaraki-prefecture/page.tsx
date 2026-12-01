import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "茨城県｜第3次茨城県総合計画・財政・知事公約・県議会",
  description: "茨城県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/ibaraki-prefecture") },
};

export default function IbarakiPrefecturePage() {
  return <TohokuMunicipalityReview slug="ibaraki-prefecture" />;
}
