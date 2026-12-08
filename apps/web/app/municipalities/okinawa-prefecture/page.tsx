import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "沖縄県｜新・沖縄21世紀ビジョン基本計画（沖縄振興計画）・財政・知事公約・県議会",
  description: "沖縄県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/okinawa-prefecture") },
};

export default function OkinawaPrefecturePage() {
  return <TohokuMunicipalityReview slug="okinawa-prefecture" />;
}
