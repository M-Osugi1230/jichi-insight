import type { Metadata } from "next";
import { TohokuMunicipalityReview } from "@/components/TohokuMunicipalityReview";
import { canonicalFor } from "@/lib/pageMetadata";

export const metadata: Metadata = {
  title: "鹿児島県｜かごしま未来創造ビジョン〈改訂版〉・財政・知事公約・県議会",
  description: "鹿児島県の現行計画、当初予算、決算、重点事業、知事公約と県議会のReviewed資料を表示します。",
  alternates: { canonical: canonicalFor("/municipalities/kagoshima-prefecture") },
};

export default function KagoshimaPrefecturePage() {
  return <TohokuMunicipalityReview slug="kagoshima-prefecture" />;
}
