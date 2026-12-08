import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "大分県｜安心・元気・未来創造ビジョン2024・財政・知事公約・県議会",
  description: "大分県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/oita-prefecture") },
};

export default function OitaPrefecturePage() {
  return <TohokuMunicipalityReview slug="oita-prefecture" />;
}
