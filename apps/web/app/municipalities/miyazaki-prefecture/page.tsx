import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "宮崎県｜宮崎県総合計画2023・財政・知事公約・県議会",
  description: "宮崎県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/miyazaki-prefecture") },
};

export default function MiyazakiPrefecturePage() {
  return <TohokuMunicipalityReview slug="miyazaki-prefecture" />;
}
