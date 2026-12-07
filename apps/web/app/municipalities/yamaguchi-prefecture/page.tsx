import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "山口県｜やまぐち未来維新プラン・財政・知事公約・県議会",
  description: "山口県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/yamaguchi-prefecture") },
};

export default function YamaguchiPrefecturePage() {
  return <TohokuMunicipalityReview slug="yamaguchi-prefecture" />;
}
