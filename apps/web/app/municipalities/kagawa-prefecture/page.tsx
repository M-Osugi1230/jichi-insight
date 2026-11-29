import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "香川県｜「人生100年時代のフロンティア県・香川」実現計画・財政・知事公約・県議会",
  description: "香川県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/kagawa-prefecture") },
};

export default function KagawaPrefecturePage() {
  return <TohokuMunicipalityReview slug="kagawa-prefecture" />;
}
