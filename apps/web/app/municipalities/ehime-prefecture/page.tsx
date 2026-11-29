import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "愛媛県｜愛媛県総合計画～未来につなぐ えひめチャレンジプラン～・財政・知事公約・県議会",
  description: "愛媛県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/ehime-prefecture") },
};

export default function EhimePrefecturePage() {
  return <TohokuMunicipalityReview slug="ehime-prefecture" />;
}
