import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "佐賀県｜佐賀県施策方針2023・財政・知事公約・県議会",
  description: "佐賀県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/saga-prefecture") },
};

export default function SagaPrefecturePage() {
  return <TohokuMunicipalityReview slug="saga-prefecture" />;
}
