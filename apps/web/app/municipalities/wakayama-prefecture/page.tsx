import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "和歌山県｜和歌山県総合計画・財政・知事公約・県議会",
  description: "和歌山県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/wakayama-prefecture") },
};

export default function WakayamaPrefecturePage() {
  return <TohokuMunicipalityReview slug="wakayama-prefecture" />;
}
