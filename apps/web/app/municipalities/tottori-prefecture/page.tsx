import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "鳥取県｜輝く鳥取創造総合戦略・財政・知事公約・県議会",
  description: "鳥取県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/tottori-prefecture") },
};

export default function TottoriPrefecturePage() {
  return <TohokuMunicipalityReview slug="tottori-prefecture" />;
}
