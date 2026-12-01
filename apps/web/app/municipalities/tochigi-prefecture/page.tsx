import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "栃木県｜新とちぎ未来創造プラン・財政・知事公約・県議会",
  description: "栃木県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/tochigi-prefecture") },
};

export default function TochigiPrefecturePage() {
  return <TohokuMunicipalityReview slug="tochigi-prefecture" />;
}
