import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "滋賀県｜滋賀県基本構想「変わる滋賀 続く幸せ」・財政・知事公約・県議会",
  description: "滋賀県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/shiga-prefecture") },
};

export default function ShigaPrefecturePage() {
  return <TohokuMunicipalityReview slug="shiga-prefecture" />;
}
