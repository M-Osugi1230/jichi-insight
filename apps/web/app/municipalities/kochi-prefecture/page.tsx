import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "高知県｜高知県元気な未来創造戦略・財政・知事公約・県議会",
  description: "高知県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/kochi-prefecture") },
};

export default function KochiPrefecturePage() {
  return <TohokuMunicipalityReview slug="kochi-prefecture" />;
}
