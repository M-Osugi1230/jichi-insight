import type { FiscalRecord, EvidencePacket } from "./finance";
import type { SourceRecord } from "./catalog";
import okinawaPrefectureMunicipality from "../../../data/reviewed/okinawa-prefecture/municipality.json";
import okinawaPrefecturePlan from "../../../data/reviewed/okinawa-prefecture/plan_review.json";
import okinawaPrefectureFiscal from "../../../data/reviewed/okinawa-prefecture/fiscal_records.json";
import okinawaPrefectureSettlement from "../../../data/reviewed/okinawa-prefecture/settlement_records.json";
import okinawaPrefectureBudgetEvidence from "../../../data/reviewed/okinawa-prefecture/evidence_packets.json";
import okinawaPrefectureSettlementEvidence from "../../../data/reviewed/okinawa-prefecture/settlement_evidence_packets.json";
import okinawaPrefectureSources from "../../../data/catalog/okinawa_prefecture_finance_sources.json";
import miyazakiPrefectureMunicipality from "../../../data/reviewed/miyazaki-prefecture/municipality.json";
import miyazakiPrefecturePlan from "../../../data/reviewed/miyazaki-prefecture/plan_review.json";
import miyazakiPrefectureFiscal from "../../../data/reviewed/miyazaki-prefecture/fiscal_records.json";
import miyazakiPrefectureSettlement from "../../../data/reviewed/miyazaki-prefecture/settlement_records.json";
import miyazakiPrefectureBudgetEvidence from "../../../data/reviewed/miyazaki-prefecture/evidence_packets.json";
import miyazakiPrefectureSettlementEvidence from "../../../data/reviewed/miyazaki-prefecture/settlement_evidence_packets.json";
import miyazakiPrefectureSources from "../../../data/catalog/miyazaki_prefecture_finance_sources.json";
import kagoshimaPrefectureMunicipality from "../../../data/reviewed/kagoshima-prefecture/municipality.json";
import kagoshimaPrefecturePlan from "../../../data/reviewed/kagoshima-prefecture/plan_review.json";
import kagoshimaPrefectureFiscal from "../../../data/reviewed/kagoshima-prefecture/fiscal_records.json";
import kagoshimaPrefectureSettlement from "../../../data/reviewed/kagoshima-prefecture/settlement_records.json";
import kagoshimaPrefectureBudgetEvidence from "../../../data/reviewed/kagoshima-prefecture/evidence_packets.json";
import kagoshimaPrefectureSettlementEvidence from "../../../data/reviewed/kagoshima-prefecture/settlement_evidence_packets.json";
import kagoshimaPrefectureSources from "../../../data/catalog/kagoshima_prefecture_finance_sources.json";
import nagasakiPrefectureMunicipality from "../../../data/reviewed/nagasaki-prefecture/municipality.json";
import nagasakiPrefecturePlan from "../../../data/reviewed/nagasaki-prefecture/plan_review.json";
import nagasakiPrefectureFiscal from "../../../data/reviewed/nagasaki-prefecture/fiscal_records.json";
import nagasakiPrefectureSettlement from "../../../data/reviewed/nagasaki-prefecture/settlement_records.json";
import nagasakiPrefectureBudgetEvidence from "../../../data/reviewed/nagasaki-prefecture/evidence_packets.json";
import nagasakiPrefectureSettlementEvidence from "../../../data/reviewed/nagasaki-prefecture/settlement_evidence_packets.json";
import nagasakiPrefectureSources from "../../../data/catalog/nagasaki_prefecture_finance_sources.json";
import oitaPrefectureMunicipality from "../../../data/reviewed/oita-prefecture/municipality.json";
import oitaPrefecturePlan from "../../../data/reviewed/oita-prefecture/plan_review.json";
import oitaPrefectureFiscal from "../../../data/reviewed/oita-prefecture/fiscal_records.json";
import oitaPrefectureSettlement from "../../../data/reviewed/oita-prefecture/settlement_records.json";
import oitaPrefectureBudgetEvidence from "../../../data/reviewed/oita-prefecture/evidence_packets.json";
import oitaPrefectureSettlementEvidence from "../../../data/reviewed/oita-prefecture/settlement_evidence_packets.json";
import oitaPrefectureSources from "../../../data/catalog/oita_prefecture_finance_sources.json";
import yamaguchiPrefectureMunicipality from "../../../data/reviewed/yamaguchi-prefecture/municipality.json";
import yamaguchiPrefecturePlan from "../../../data/reviewed/yamaguchi-prefecture/plan_review.json";
import yamaguchiPrefectureFiscal from "../../../data/reviewed/yamaguchi-prefecture/fiscal_records.json";
import yamaguchiPrefectureSettlement from "../../../data/reviewed/yamaguchi-prefecture/settlement_records.json";
import yamaguchiPrefectureBudgetEvidence from "../../../data/reviewed/yamaguchi-prefecture/evidence_packets.json";
import yamaguchiPrefectureSettlementEvidence from "../../../data/reviewed/yamaguchi-prefecture/settlement_evidence_packets.json";
import yamaguchiPrefectureSources from "../../../data/catalog/yamaguchi_prefecture_finance_sources.json";
import sagaPrefectureMunicipality from "../../../data/reviewed/saga-prefecture/municipality.json";
import sagaPrefecturePlan from "../../../data/reviewed/saga-prefecture/plan_review.json";
import sagaPrefectureFiscal from "../../../data/reviewed/saga-prefecture/fiscal_records.json";
import sagaPrefectureSettlement from "../../../data/reviewed/saga-prefecture/settlement_records.json";
import sagaPrefectureBudgetEvidence from "../../../data/reviewed/saga-prefecture/evidence_packets.json";
import sagaPrefectureSettlementEvidence from "../../../data/reviewed/saga-prefecture/settlement_evidence_packets.json";
import sagaPrefectureSources from "../../../data/catalog/saga_prefecture_finance_sources.json";
import tottoriPrefectureMunicipality from "../../../data/reviewed/tottori-prefecture/municipality.json";
import tottoriPrefecturePlan from "../../../data/reviewed/tottori-prefecture/plan_review.json";
import tottoriPrefectureFiscal from "../../../data/reviewed/tottori-prefecture/fiscal_records.json";
import tottoriPrefectureSettlement from "../../../data/reviewed/tottori-prefecture/settlement_records.json";
import tottoriPrefectureBudgetEvidence from "../../../data/reviewed/tottori-prefecture/evidence_packets.json";
import tottoriPrefectureSettlementEvidence from "../../../data/reviewed/tottori-prefecture/settlement_evidence_packets.json";
import tottoriPrefectureSources from "../../../data/catalog/tottori_prefecture_finance_sources.json";
import shimanePrefectureMunicipality from "../../../data/reviewed/shimane-prefecture/municipality.json";
import shimanePrefecturePlan from "../../../data/reviewed/shimane-prefecture/plan_review.json";
import shimanePrefectureFiscal from "../../../data/reviewed/shimane-prefecture/fiscal_records.json";
import shimanePrefectureSettlement from "../../../data/reviewed/shimane-prefecture/settlement_records.json";
import shimanePrefectureBudgetEvidence from "../../../data/reviewed/shimane-prefecture/evidence_packets.json";
import shimanePrefectureSettlementEvidence from "../../../data/reviewed/shimane-prefecture/settlement_evidence_packets.json";
import shimanePrefectureSources from "../../../data/catalog/shimane_prefecture_finance_sources.json";
import naraPrefectureMunicipality from "../../../data/reviewed/nara-prefecture/municipality.json";
import naraPrefecturePlan from "../../../data/reviewed/nara-prefecture/plan_review.json";
import naraPrefectureFiscal from "../../../data/reviewed/nara-prefecture/fiscal_records.json";
import naraPrefectureSettlement from "../../../data/reviewed/nara-prefecture/settlement_records.json";
import naraPrefectureBudgetEvidence from "../../../data/reviewed/nara-prefecture/evidence_packets.json";
import naraPrefectureSettlementEvidence from "../../../data/reviewed/nara-prefecture/settlement_evidence_packets.json";
import naraPrefectureSources from "../../../data/catalog/nara_prefecture_finance_sources.json";
import wakayamaPrefectureMunicipality from "../../../data/reviewed/wakayama-prefecture/municipality.json";
import wakayamaPrefecturePlan from "../../../data/reviewed/wakayama-prefecture/plan_review.json";
import wakayamaPrefectureFiscal from "../../../data/reviewed/wakayama-prefecture/fiscal_records.json";
import wakayamaPrefectureSettlement from "../../../data/reviewed/wakayama-prefecture/settlement_records.json";
import wakayamaPrefectureBudgetEvidence from "../../../data/reviewed/wakayama-prefecture/evidence_packets.json";
import wakayamaPrefectureSettlementEvidence from "../../../data/reviewed/wakayama-prefecture/settlement_evidence_packets.json";
import wakayamaPrefectureSources from "../../../data/catalog/wakayama_prefecture_finance_sources.json";
import miePrefectureMunicipality from "../../../data/reviewed/mie-prefecture/municipality.json";
import miePrefecturePlan from "../../../data/reviewed/mie-prefecture/plan_review.json";
import miePrefectureFiscal from "../../../data/reviewed/mie-prefecture/fiscal_records.json";
import miePrefectureSettlement from "../../../data/reviewed/mie-prefecture/settlement_records.json";
import miePrefectureBudgetEvidence from "../../../data/reviewed/mie-prefecture/evidence_packets.json";
import miePrefectureSettlementEvidence from "../../../data/reviewed/mie-prefecture/settlement_evidence_packets.json";
import miePrefectureSources from "../../../data/catalog/mie_prefecture_finance_sources.json";
import shigaPrefectureMunicipality from "../../../data/reviewed/shiga-prefecture/municipality.json";
import shigaPrefecturePlan from "../../../data/reviewed/shiga-prefecture/plan_review.json";
import shigaPrefectureFiscal from "../../../data/reviewed/shiga-prefecture/fiscal_records.json";
import shigaPrefectureSettlement from "../../../data/reviewed/shiga-prefecture/settlement_records.json";
import shigaPrefectureBudgetEvidence from "../../../data/reviewed/shiga-prefecture/evidence_packets.json";
import shigaPrefectureSettlementEvidence from "../../../data/reviewed/shiga-prefecture/settlement_evidence_packets.json";
import shigaPrefectureSources from "../../../data/catalog/shiga_prefecture_finance_sources.json";
import naganoPrefectureMunicipality from "../../../data/reviewed/nagano-prefecture/municipality.json";
import naganoPrefecturePlan from "../../../data/reviewed/nagano-prefecture/plan_review.json";
import naganoPrefectureFiscal from "../../../data/reviewed/nagano-prefecture/fiscal_records.json";
import naganoPrefectureSettlement from "../../../data/reviewed/nagano-prefecture/settlement_records.json";
import naganoPrefectureBudgetEvidence from "../../../data/reviewed/nagano-prefecture/evidence_packets.json";
import naganoPrefectureSettlementEvidence from "../../../data/reviewed/nagano-prefecture/settlement_evidence_packets.json";
import naganoPrefectureSources from "../../../data/catalog/nagano_prefecture_finance_sources.json";
import gifuPrefectureMunicipality from "../../../data/reviewed/gifu-prefecture/municipality.json";
import gifuPrefecturePlan from "../../../data/reviewed/gifu-prefecture/plan_review.json";
import gifuPrefectureFiscal from "../../../data/reviewed/gifu-prefecture/fiscal_records.json";
import gifuPrefectureSettlement from "../../../data/reviewed/gifu-prefecture/settlement_records.json";
import gifuPrefectureBudgetEvidence from "../../../data/reviewed/gifu-prefecture/evidence_packets.json";
import gifuPrefectureSettlementEvidence from "../../../data/reviewed/gifu-prefecture/settlement_evidence_packets.json";
import gifuPrefectureSources from "../../../data/catalog/gifu_prefecture_finance_sources.json";
import fukuiPrefectureMunicipality from "../../../data/reviewed/fukui-prefecture/municipality.json";
import fukuiPrefecturePlan from "../../../data/reviewed/fukui-prefecture/plan_review.json";
import fukuiPrefectureFiscal from "../../../data/reviewed/fukui-prefecture/fiscal_records.json";
import fukuiPrefectureSettlement from "../../../data/reviewed/fukui-prefecture/settlement_records.json";
import fukuiPrefectureBudgetEvidence from "../../../data/reviewed/fukui-prefecture/evidence_packets.json";
import fukuiPrefectureSettlementEvidence from "../../../data/reviewed/fukui-prefecture/settlement_evidence_packets.json";
import fukuiPrefectureSources from "../../../data/catalog/fukui_prefecture_finance_sources.json";
import yamanashiPrefectureMunicipality from "../../../data/reviewed/yamanashi-prefecture/municipality.json";
import yamanashiPrefecturePlan from "../../../data/reviewed/yamanashi-prefecture/plan_review.json";
import yamanashiPrefectureFiscal from "../../../data/reviewed/yamanashi-prefecture/fiscal_records.json";
import yamanashiPrefectureSettlement from "../../../data/reviewed/yamanashi-prefecture/settlement_records.json";
import yamanashiPrefectureBudgetEvidence from "../../../data/reviewed/yamanashi-prefecture/evidence_packets.json";
import yamanashiPrefectureSettlementEvidence from "../../../data/reviewed/yamanashi-prefecture/settlement_evidence_packets.json";
import yamanashiPrefectureSources from "../../../data/catalog/yamanashi_prefecture_finance_sources.json";
import fukushimaPrefectureMunicipality from "../../../data/reviewed/fukushima-prefecture/municipality.json";
import fukushimaPrefecturePlan from "../../../data/reviewed/fukushima-prefecture/plan_review.json";
import fukushimaPrefectureFiscal from "../../../data/reviewed/fukushima-prefecture/fiscal_records.json";
import fukushimaPrefectureSettlement from "../../../data/reviewed/fukushima-prefecture/settlement_records.json";
import fukushimaPrefectureBudgetEvidence from "../../../data/reviewed/fukushima-prefecture/evidence_packets.json";
import fukushimaPrefectureSettlementEvidence from "../../../data/reviewed/fukushima-prefecture/settlement_evidence_packets.json";
import fukushimaPrefectureSources from "../../../data/catalog/fukushima_prefecture_finance_sources.json";
import fukushimaCityMunicipality from "../../../data/reviewed/fukushima-city/municipality.json";
import fukushimaCityPlan from "../../../data/reviewed/fukushima-city/plan_review.json";
import fukushimaCityFiscal from "../../../data/reviewed/fukushima-city/fiscal_records.json";
import fukushimaCitySettlement from "../../../data/reviewed/fukushima-city/settlement_records.json";
import fukushimaCityBudgetEvidence from "../../../data/reviewed/fukushima-city/evidence_packets.json";
import fukushimaCitySettlementEvidence from "../../../data/reviewed/fukushima-city/settlement_evidence_packets.json";
import fukushimaCitySources from "../../../data/catalog/fukushima_city_finance_sources.json";
import yamagataPrefectureMunicipality from "../../../data/reviewed/yamagata-prefecture/municipality.json";
import yamagataPrefecturePlan from "../../../data/reviewed/yamagata-prefecture/plan_review.json";
import yamagataPrefectureFiscal from "../../../data/reviewed/yamagata-prefecture/fiscal_records.json";
import yamagataPrefectureSettlement from "../../../data/reviewed/yamagata-prefecture/settlement_records.json";
import yamagataPrefectureBudgetEvidence from "../../../data/reviewed/yamagata-prefecture/evidence_packets.json";
import yamagataPrefectureSettlementEvidence from "../../../data/reviewed/yamagata-prefecture/settlement_evidence_packets.json";
import yamagataPrefectureSources from "../../../data/catalog/yamagata_prefecture_finance_sources.json";
import yamagataCityMunicipality from "../../../data/reviewed/yamagata-city/municipality.json";
import yamagataCityPlan from "../../../data/reviewed/yamagata-city/plan_review.json";
import yamagataCityFiscal from "../../../data/reviewed/yamagata-city/fiscal_records.json";
import yamagataCitySettlement from "../../../data/reviewed/yamagata-city/settlement_records.json";
import yamagataCityBudgetEvidence from "../../../data/reviewed/yamagata-city/evidence_packets.json";
import yamagataCitySettlementEvidence from "../../../data/reviewed/yamagata-city/settlement_evidence_packets.json";
import yamagataCitySources from "../../../data/catalog/yamagata_city_finance_sources.json";
import akitaPrefectureMunicipality from "../../../data/reviewed/akita-prefecture/municipality.json";
import akitaPrefecturePlan from "../../../data/reviewed/akita-prefecture/plan_review.json";
import akitaPrefectureFiscal from "../../../data/reviewed/akita-prefecture/fiscal_records.json";
import akitaPrefectureSettlement from "../../../data/reviewed/akita-prefecture/settlement_records.json";
import akitaPrefectureBudgetEvidence from "../../../data/reviewed/akita-prefecture/evidence_packets.json";
import akitaPrefectureSettlementEvidence from "../../../data/reviewed/akita-prefecture/settlement_evidence_packets.json";
import akitaPrefectureSources from "../../../data/catalog/akita_prefecture_finance_sources.json";
import akitaCityMunicipality from "../../../data/reviewed/akita-city/municipality.json";
import akitaCityPlan from "../../../data/reviewed/akita-city/plan_review.json";
import akitaCityFiscal from "../../../data/reviewed/akita-city/fiscal_records.json";
import akitaCitySettlement from "../../../data/reviewed/akita-city/settlement_records.json";
import akitaCityBudgetEvidence from "../../../data/reviewed/akita-city/evidence_packets.json";
import akitaCitySettlementEvidence from "../../../data/reviewed/akita-city/settlement_evidence_packets.json";
import akitaCitySources from "../../../data/catalog/akita_city_finance_sources.json";
import iwatePrefectureMunicipality from "../../../data/reviewed/iwate-prefecture/municipality.json";
import iwatePrefecturePlan from "../../../data/reviewed/iwate-prefecture/plan_review.json";
import iwatePrefectureFiscal from "../../../data/reviewed/iwate-prefecture/fiscal_records.json";
import iwatePrefectureSettlement from "../../../data/reviewed/iwate-prefecture/settlement_records.json";
import iwatePrefectureBudgetEvidence from "../../../data/reviewed/iwate-prefecture/evidence_packets.json";
import iwatePrefectureSettlementEvidence from "../../../data/reviewed/iwate-prefecture/settlement_evidence_packets.json";
import iwatePrefectureSources from "../../../data/catalog/iwate_prefecture_finance_sources.json";
import moriokaCityMunicipality from "../../../data/reviewed/morioka-city/municipality.json";
import moriokaCityPlan from "../../../data/reviewed/morioka-city/plan_review.json";
import moriokaCityFiscal from "../../../data/reviewed/morioka-city/fiscal_records.json";
import moriokaCitySettlement from "../../../data/reviewed/morioka-city/settlement_records.json";
import moriokaCityBudgetEvidence from "../../../data/reviewed/morioka-city/evidence_packets.json";
import moriokaCitySettlementEvidence from "../../../data/reviewed/morioka-city/settlement_evidence_packets.json";
import moriokaCitySources from "../../../data/catalog/morioka_city_finance_sources.json";
import aomoriPrefectureMunicipality from "../../../data/reviewed/aomori-prefecture/municipality.json";
import aomoriPrefecturePlan from "../../../data/reviewed/aomori-prefecture/plan_review.json";
import aomoriPrefectureFiscal from "../../../data/reviewed/aomori-prefecture/fiscal_records.json";
import aomoriPrefectureSettlement from "../../../data/reviewed/aomori-prefecture/settlement_records.json";
import aomoriPrefectureBudgetEvidence from "../../../data/reviewed/aomori-prefecture/evidence_packets.json";
import aomoriPrefectureSettlementEvidence from "../../../data/reviewed/aomori-prefecture/settlement_evidence_packets.json";
import aomoriPrefectureSources from "../../../data/catalog/aomori_prefecture_finance_sources.json";
import aomoriCityMunicipality from "../../../data/reviewed/aomori-city/municipality.json";
import aomoriCityPlan from "../../../data/reviewed/aomori-city/plan_review.json";
import aomoriCityFiscal from "../../../data/reviewed/aomori-city/fiscal_records.json";
import aomoriCitySettlement from "../../../data/reviewed/aomori-city/settlement_records.json";
import aomoriCityBudgetEvidence from "../../../data/reviewed/aomori-city/evidence_packets.json";
import aomoriCitySettlementEvidence from "../../../data/reviewed/aomori-city/settlement_evidence_packets.json";
import aomoriCitySources from "../../../data/catalog/aomori_city_finance_sources.json";
import toyamaPrefectureMunicipality from "../../../data/reviewed/toyama-prefecture/municipality.json";
import toyamaPrefecturePlan from "../../../data/reviewed/toyama-prefecture/plan_review.json";
import toyamaPrefectureFiscal from "../../../data/reviewed/toyama-prefecture/fiscal_records.json";
import toyamaPrefectureSettlement from "../../../data/reviewed/toyama-prefecture/settlement_records.json";
import toyamaPrefectureBudgetEvidence from "../../../data/reviewed/toyama-prefecture/evidence_packets.json";
import toyamaPrefectureSettlementEvidence from "../../../data/reviewed/toyama-prefecture/settlement_evidence_packets.json";
import toyamaPrefectureSources from "../../../data/catalog/toyama_prefecture_finance_sources.json";
import ishikawaPrefectureMunicipality from "../../../data/reviewed/ishikawa-prefecture/municipality.json";
import ishikawaPrefecturePlan from "../../../data/reviewed/ishikawa-prefecture/plan_review.json";
import ishikawaPrefectureFiscal from "../../../data/reviewed/ishikawa-prefecture/fiscal_records.json";
import ishikawaPrefectureSettlement from "../../../data/reviewed/ishikawa-prefecture/settlement_records.json";
import ishikawaPrefectureBudgetEvidence from "../../../data/reviewed/ishikawa-prefecture/evidence_packets.json";
import ishikawaPrefectureSettlementEvidence from "../../../data/reviewed/ishikawa-prefecture/settlement_evidence_packets.json";
import ishikawaPrefectureSources from "../../../data/catalog/ishikawa_prefecture_finance_sources.json";
import gunmaPrefectureMunicipality from "../../../data/reviewed/gunma-prefecture/municipality.json";
import gunmaPrefecturePlan from "../../../data/reviewed/gunma-prefecture/plan_review.json";
import gunmaPrefectureFiscal from "../../../data/reviewed/gunma-prefecture/fiscal_records.json";
import gunmaPrefectureSettlement from "../../../data/reviewed/gunma-prefecture/settlement_records.json";
import gunmaPrefectureBudgetEvidence from "../../../data/reviewed/gunma-prefecture/evidence_packets.json";
import gunmaPrefectureSettlementEvidence from "../../../data/reviewed/gunma-prefecture/settlement_evidence_packets.json";
import gunmaPrefectureSources from "../../../data/catalog/gunma_prefecture_finance_sources.json";
import tokyoPrefectureMunicipality from "../../../data/reviewed/tokyo-prefecture/municipality.json";
import tokyoPrefecturePlan from "../../../data/reviewed/tokyo-prefecture/plan_review.json";
import tokyoPrefectureFiscal from "../../../data/reviewed/tokyo-prefecture/fiscal_records.json";
import tokyoPrefectureSettlement from "../../../data/reviewed/tokyo-prefecture/settlement_records.json";
import tokyoPrefectureBudgetEvidence from "../../../data/reviewed/tokyo-prefecture/evidence_packets.json";
import tokyoPrefectureSettlementEvidence from "../../../data/reviewed/tokyo-prefecture/settlement_evidence_packets.json";
import tokyoPrefectureSources from "../../../data/catalog/tokyo_prefecture_finance_sources.json";
import ibarakiPrefectureMunicipality from "../../../data/reviewed/ibaraki-prefecture/municipality.json";
import ibarakiPrefecturePlan from "../../../data/reviewed/ibaraki-prefecture/plan_review.json";
import ibarakiPrefectureFiscal from "../../../data/reviewed/ibaraki-prefecture/fiscal_records.json";
import ibarakiPrefectureSettlement from "../../../data/reviewed/ibaraki-prefecture/settlement_records.json";
import ibarakiPrefectureBudgetEvidence from "../../../data/reviewed/ibaraki-prefecture/evidence_packets.json";
import ibarakiPrefectureSettlementEvidence from "../../../data/reviewed/ibaraki-prefecture/settlement_evidence_packets.json";
import ibarakiPrefectureSources from "../../../data/catalog/ibaraki_prefecture_finance_sources.json";
import tochigiPrefectureMunicipality from "../../../data/reviewed/tochigi-prefecture/municipality.json";
import tochigiPrefecturePlan from "../../../data/reviewed/tochigi-prefecture/plan_review.json";
import tochigiPrefectureFiscal from "../../../data/reviewed/tochigi-prefecture/fiscal_records.json";
import tochigiPrefectureSettlement from "../../../data/reviewed/tochigi-prefecture/settlement_records.json";
import tochigiPrefectureBudgetEvidence from "../../../data/reviewed/tochigi-prefecture/evidence_packets.json";
import tochigiPrefectureSettlementEvidence from "../../../data/reviewed/tochigi-prefecture/settlement_evidence_packets.json";
import tochigiPrefectureSources from "../../../data/catalog/tochigi_prefecture_finance_sources.json";
import tokushimaPrefectureMunicipality from "../../../data/reviewed/tokushima-prefecture/municipality.json";
import tokushimaPrefecturePlan from "../../../data/reviewed/tokushima-prefecture/plan_review.json";
import tokushimaPrefectureFiscal from "../../../data/reviewed/tokushima-prefecture/fiscal_records.json";
import tokushimaPrefectureSettlement from "../../../data/reviewed/tokushima-prefecture/settlement_records.json";
import tokushimaPrefectureBudgetEvidence from "../../../data/reviewed/tokushima-prefecture/evidence_packets.json";
import tokushimaPrefectureSettlementEvidence from "../../../data/reviewed/tokushima-prefecture/settlement_evidence_packets.json";
import tokushimaPrefectureSources from "../../../data/catalog/tokushima_prefecture_finance_sources.json";
import tokushimaCityMunicipality from "../../../data/reviewed/tokushima-city/municipality.json";
import tokushimaCityPlan from "../../../data/reviewed/tokushima-city/plan_review.json";
import tokushimaCityFiscal from "../../../data/reviewed/tokushima-city/fiscal_records.json";
import tokushimaCitySettlement from "../../../data/reviewed/tokushima-city/settlement_records.json";
import tokushimaCityBudgetEvidence from "../../../data/reviewed/tokushima-city/evidence_packets.json";
import tokushimaCitySettlementEvidence from "../../../data/reviewed/tokushima-city/settlement_evidence_packets.json";
import tokushimaCitySources from "../../../data/catalog/tokushima_city_finance_sources.json";
import kochiPrefectureMunicipality from "../../../data/reviewed/kochi-prefecture/municipality.json";
import kochiPrefecturePlan from "../../../data/reviewed/kochi-prefecture/plan_review.json";
import kochiPrefectureFiscal from "../../../data/reviewed/kochi-prefecture/fiscal_records.json";
import kochiPrefectureSettlement from "../../../data/reviewed/kochi-prefecture/settlement_records.json";
import kochiPrefectureBudgetEvidence from "../../../data/reviewed/kochi-prefecture/evidence_packets.json";
import kochiPrefectureSettlementEvidence from "../../../data/reviewed/kochi-prefecture/settlement_evidence_packets.json";
import kochiPrefectureSources from "../../../data/catalog/kochi_prefecture_finance_sources.json";
import kochiCityMunicipality from "../../../data/reviewed/kochi-city/municipality.json";
import kochiCityPlan from "../../../data/reviewed/kochi-city/plan_review.json";
import kochiCityFiscal from "../../../data/reviewed/kochi-city/fiscal_records.json";
import kochiCitySettlement from "../../../data/reviewed/kochi-city/settlement_records.json";
import kochiCityBudgetEvidence from "../../../data/reviewed/kochi-city/evidence_packets.json";
import kochiCitySettlementEvidence from "../../../data/reviewed/kochi-city/settlement_evidence_packets.json";
import kochiCitySources from "../../../data/catalog/kochi_city_finance_sources.json";
import kagawaPrefectureMunicipality from "../../../data/reviewed/kagawa-prefecture/municipality.json";
import kagawaPrefecturePlan from "../../../data/reviewed/kagawa-prefecture/plan_review.json";
import kagawaPrefectureFiscal from "../../../data/reviewed/kagawa-prefecture/fiscal_records.json";
import kagawaPrefectureSettlement from "../../../data/reviewed/kagawa-prefecture/settlement_records.json";
import kagawaPrefectureBudgetEvidence from "../../../data/reviewed/kagawa-prefecture/evidence_packets.json";
import kagawaPrefectureSettlementEvidence from "../../../data/reviewed/kagawa-prefecture/settlement_evidence_packets.json";
import kagawaPrefectureSources from "../../../data/catalog/kagawa_prefecture_finance_sources.json";
import takamatsuCityMunicipality from "../../../data/reviewed/takamatsu-city/municipality.json";
import takamatsuCityPlan from "../../../data/reviewed/takamatsu-city/plan_review.json";
import takamatsuCityFiscal from "../../../data/reviewed/takamatsu-city/fiscal_records.json";
import takamatsuCitySettlement from "../../../data/reviewed/takamatsu-city/settlement_records.json";
import takamatsuCityBudgetEvidence from "../../../data/reviewed/takamatsu-city/evidence_packets.json";
import takamatsuCitySettlementEvidence from "../../../data/reviewed/takamatsu-city/settlement_evidence_packets.json";
import takamatsuCitySources from "../../../data/catalog/takamatsu_city_finance_sources.json";
import ehimePrefectureMunicipality from "../../../data/reviewed/ehime-prefecture/municipality.json";
import ehimePrefecturePlan from "../../../data/reviewed/ehime-prefecture/plan_review.json";
import ehimePrefectureFiscal from "../../../data/reviewed/ehime-prefecture/fiscal_records.json";
import ehimePrefectureSettlement from "../../../data/reviewed/ehime-prefecture/settlement_records.json";
import ehimePrefectureBudgetEvidence from "../../../data/reviewed/ehime-prefecture/evidence_packets.json";
import ehimePrefectureSettlementEvidence from "../../../data/reviewed/ehime-prefecture/settlement_evidence_packets.json";
import ehimePrefectureSources from "../../../data/catalog/ehime_prefecture_finance_sources.json";
import matsuyamaCityMunicipality from "../../../data/reviewed/matsuyama-city/municipality.json";
import matsuyamaCityPlan from "../../../data/reviewed/matsuyama-city/plan_review.json";
import matsuyamaCityFiscal from "../../../data/reviewed/matsuyama-city/fiscal_records.json";
import matsuyamaCitySettlement from "../../../data/reviewed/matsuyama-city/settlement_records.json";
import matsuyamaCityBudgetEvidence from "../../../data/reviewed/matsuyama-city/evidence_packets.json";
import matsuyamaCitySettlementEvidence from "../../../data/reviewed/matsuyama-city/settlement_evidence_packets.json";
import matsuyamaCitySources from "../../../data/catalog/matsuyama_city_finance_sources.json";
export type TohokuSlug = "okinawa-prefecture" | "miyazaki-prefecture" | "kagoshima-prefecture" | "nagasaki-prefecture" | "oita-prefecture" | "yamaguchi-prefecture" | "saga-prefecture" | "tottori-prefecture" | "shimane-prefecture" | "nara-prefecture" | "wakayama-prefecture" | "mie-prefecture" | "shiga-prefecture" | "nagano-prefecture" | "gifu-prefecture" | "fukui-prefecture" | "yamanashi-prefecture" | "toyama-prefecture" | "ishikawa-prefecture" | "gunma-prefecture" | "tokyo-prefecture" | "ibaraki-prefecture" | "tochigi-prefecture" | "tokushima-prefecture" | "tokushima-city" | "kochi-prefecture" | "kochi-city" | "kagawa-prefecture" | "takamatsu-city" | "ehime-prefecture" | "matsuyama-city" | "iwate-prefecture" | "morioka-city" | "aomori-prefecture" | "aomori-city" | "fukushima-prefecture" | "fukushima-city" | "yamagata-prefecture" | "yamagata-city" | "akita-prefecture" | "akita-city";
export type TohokuFinance = { municipality: {id:string; official_code:string;name_ja:string;last_verified_at:string;data_status:string}; records: FiscalRecord[]; evidencePackets: EvidencePacket[]; sources: SourceRecord[]; plan: {records: Array<{id:string;title:string;statement:string;decision:string;source_url?:string;evidence_location?:string}>; reviewed_at?:string; quality_boundary?:string} };
export const tohokuFinance: Record<TohokuSlug, TohokuFinance> = {
  "okinawa-prefecture": {
    municipality: okinawaPrefectureMunicipality,
    plan: okinawaPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(okinawaPrefectureFiscal as FiscalRecord[]),
      ...(okinawaPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(okinawaPrefectureBudgetEvidence as EvidencePacket[]),
      ...(okinawaPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: okinawaPrefectureSources.records as SourceRecord[],
  },
  "miyazaki-prefecture": {
    municipality: miyazakiPrefectureMunicipality,
    plan: miyazakiPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(miyazakiPrefectureFiscal as FiscalRecord[]),
      ...(miyazakiPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(miyazakiPrefectureBudgetEvidence as EvidencePacket[]),
      ...(miyazakiPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: miyazakiPrefectureSources.records as SourceRecord[],
  },
  "kagoshima-prefecture": {
    municipality: kagoshimaPrefectureMunicipality,
    plan: kagoshimaPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(kagoshimaPrefectureFiscal as FiscalRecord[]),
      ...(kagoshimaPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(kagoshimaPrefectureBudgetEvidence as EvidencePacket[]),
      ...(kagoshimaPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: kagoshimaPrefectureSources.records as SourceRecord[],
  },
  "nagasaki-prefecture": {
    municipality: nagasakiPrefectureMunicipality,
    plan: nagasakiPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(nagasakiPrefectureFiscal as FiscalRecord[]),
      ...(nagasakiPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(nagasakiPrefectureBudgetEvidence as EvidencePacket[]),
      ...(nagasakiPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: nagasakiPrefectureSources.records as SourceRecord[],
  },
  "oita-prefecture": {
    municipality: oitaPrefectureMunicipality,
    plan: oitaPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(oitaPrefectureFiscal as FiscalRecord[]),
      ...(oitaPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(oitaPrefectureBudgetEvidence as EvidencePacket[]),
      ...(oitaPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: oitaPrefectureSources.records as SourceRecord[],
  },
  "yamaguchi-prefecture": {
    municipality: yamaguchiPrefectureMunicipality,
    plan: yamaguchiPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(yamaguchiPrefectureFiscal as FiscalRecord[]),
      ...(yamaguchiPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(yamaguchiPrefectureBudgetEvidence as EvidencePacket[]),
      ...(yamaguchiPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: yamaguchiPrefectureSources.records as SourceRecord[],
  },
  "saga-prefecture": {
    municipality: sagaPrefectureMunicipality,
    plan: sagaPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(sagaPrefectureFiscal as FiscalRecord[]),
      ...(sagaPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(sagaPrefectureBudgetEvidence as EvidencePacket[]),
      ...(sagaPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: sagaPrefectureSources.records as SourceRecord[],
  },
  "tottori-prefecture": {
    municipality: tottoriPrefectureMunicipality,
    plan: tottoriPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(tottoriPrefectureFiscal as FiscalRecord[]),
      ...(tottoriPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(tottoriPrefectureBudgetEvidence as EvidencePacket[]),
      ...(tottoriPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: tottoriPrefectureSources.records as SourceRecord[],
  },
  "shimane-prefecture": {
    municipality: shimanePrefectureMunicipality,
    plan: shimanePrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(shimanePrefectureFiscal as FiscalRecord[]),
      ...(shimanePrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(shimanePrefectureBudgetEvidence as EvidencePacket[]),
      ...(shimanePrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: shimanePrefectureSources.records as SourceRecord[],
  },
  "nara-prefecture": {
    municipality: naraPrefectureMunicipality,
    plan: naraPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(naraPrefectureFiscal as FiscalRecord[]),
      ...(naraPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(naraPrefectureBudgetEvidence as EvidencePacket[]),
      ...(naraPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: naraPrefectureSources.records as SourceRecord[],
  },
  "wakayama-prefecture": {
    municipality: wakayamaPrefectureMunicipality,
    plan: wakayamaPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(wakayamaPrefectureFiscal as FiscalRecord[]),
      ...(wakayamaPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(wakayamaPrefectureBudgetEvidence as EvidencePacket[]),
      ...(wakayamaPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: wakayamaPrefectureSources.records as SourceRecord[],
  },
  "mie-prefecture": {
    municipality: miePrefectureMunicipality,
    plan: miePrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(miePrefectureFiscal as FiscalRecord[]),
      ...(miePrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(miePrefectureBudgetEvidence as EvidencePacket[]),
      ...(miePrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: miePrefectureSources.records as SourceRecord[],
  },
  "shiga-prefecture": {
    municipality: shigaPrefectureMunicipality,
    plan: shigaPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(shigaPrefectureFiscal as FiscalRecord[]),
      ...(shigaPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(shigaPrefectureBudgetEvidence as EvidencePacket[]),
      ...(shigaPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: shigaPrefectureSources.records as SourceRecord[],
  },
  "nagano-prefecture": {
    municipality: naganoPrefectureMunicipality,
    plan: naganoPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(naganoPrefectureFiscal as FiscalRecord[]),
      ...(naganoPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(naganoPrefectureBudgetEvidence as EvidencePacket[]),
      ...(naganoPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: naganoPrefectureSources.records as SourceRecord[],
  },
  "gifu-prefecture": {
    municipality: gifuPrefectureMunicipality,
    plan: gifuPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(gifuPrefectureFiscal as FiscalRecord[]),
      ...(gifuPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(gifuPrefectureBudgetEvidence as EvidencePacket[]),
      ...(gifuPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: gifuPrefectureSources.records as SourceRecord[],
  },
  "fukui-prefecture": {
    municipality: fukuiPrefectureMunicipality,
    plan: fukuiPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(fukuiPrefectureFiscal as FiscalRecord[]),
      ...(fukuiPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(fukuiPrefectureBudgetEvidence as EvidencePacket[]),
      ...(fukuiPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: fukuiPrefectureSources.records as SourceRecord[],
  },
  "yamanashi-prefecture": {
    municipality: yamanashiPrefectureMunicipality,
    plan: yamanashiPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(yamanashiPrefectureFiscal as FiscalRecord[]),
      ...(yamanashiPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(yamanashiPrefectureBudgetEvidence as EvidencePacket[]),
      ...(yamanashiPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: yamanashiPrefectureSources.records as SourceRecord[],
  },
  "toyama-prefecture": {
    municipality: toyamaPrefectureMunicipality,
    plan: toyamaPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(toyamaPrefectureFiscal as FiscalRecord[]),
      ...(toyamaPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(toyamaPrefectureBudgetEvidence as EvidencePacket[]),
      ...(toyamaPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: toyamaPrefectureSources.records as SourceRecord[],
  },
  "ishikawa-prefecture": {
    municipality: ishikawaPrefectureMunicipality,
    plan: ishikawaPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(ishikawaPrefectureFiscal as FiscalRecord[]),
      ...(ishikawaPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(ishikawaPrefectureBudgetEvidence as EvidencePacket[]),
      ...(ishikawaPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: ishikawaPrefectureSources.records as SourceRecord[],
  },
  "gunma-prefecture": {
    municipality: gunmaPrefectureMunicipality,
    plan: gunmaPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(gunmaPrefectureFiscal as FiscalRecord[]),
      ...(gunmaPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(gunmaPrefectureBudgetEvidence as EvidencePacket[]),
      ...(gunmaPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: gunmaPrefectureSources.records as SourceRecord[],
  },
  "tokyo-prefecture": {
    municipality: tokyoPrefectureMunicipality,
    plan: tokyoPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(tokyoPrefectureFiscal as FiscalRecord[]),
      ...(tokyoPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(tokyoPrefectureBudgetEvidence as EvidencePacket[]),
      ...(tokyoPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: tokyoPrefectureSources.records as SourceRecord[],
  },
  "ibaraki-prefecture": {
    municipality: ibarakiPrefectureMunicipality,
    plan: ibarakiPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(ibarakiPrefectureFiscal as FiscalRecord[]),
      ...(ibarakiPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(ibarakiPrefectureBudgetEvidence as EvidencePacket[]),
      ...(ibarakiPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: ibarakiPrefectureSources.records as SourceRecord[],
  },
  "tochigi-prefecture": {
    municipality: tochigiPrefectureMunicipality,
    plan: tochigiPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(tochigiPrefectureFiscal as FiscalRecord[]),
      ...(tochigiPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(tochigiPrefectureBudgetEvidence as EvidencePacket[]),
      ...(tochigiPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: tochigiPrefectureSources.records as SourceRecord[],
  },
  "tokushima-prefecture": {
    municipality: tokushimaPrefectureMunicipality,
    plan: tokushimaPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(tokushimaPrefectureFiscal as FiscalRecord[]),
      ...(tokushimaPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(tokushimaPrefectureBudgetEvidence as EvidencePacket[]),
      ...(tokushimaPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: tokushimaPrefectureSources.records as SourceRecord[],
  },
  "tokushima-city": {
    municipality: tokushimaCityMunicipality,
    plan: tokushimaCityPlan as TohokuFinance["plan"],
    records: [
      ...(tokushimaCityFiscal as FiscalRecord[]),
      ...(tokushimaCitySettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(tokushimaCityBudgetEvidence as EvidencePacket[]),
      ...(tokushimaCitySettlementEvidence as EvidencePacket[]),
    ],
    sources: tokushimaCitySources.records as SourceRecord[],
  },
  "kochi-prefecture": {
    municipality: kochiPrefectureMunicipality,
    plan: kochiPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(kochiPrefectureFiscal as FiscalRecord[]),
      ...(kochiPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(kochiPrefectureBudgetEvidence as EvidencePacket[]),
      ...(kochiPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: kochiPrefectureSources.records as SourceRecord[],
  },
  "kochi-city": {
    municipality: kochiCityMunicipality,
    plan: kochiCityPlan as TohokuFinance["plan"],
    records: [
      ...(kochiCityFiscal as FiscalRecord[]),
      ...(kochiCitySettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(kochiCityBudgetEvidence as EvidencePacket[]),
      ...(kochiCitySettlementEvidence as EvidencePacket[]),
    ],
    sources: kochiCitySources.records as SourceRecord[],
  },
  "kagawa-prefecture": {
    municipality: kagawaPrefectureMunicipality,
    plan: kagawaPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(kagawaPrefectureFiscal as FiscalRecord[]),
      ...(kagawaPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(kagawaPrefectureBudgetEvidence as EvidencePacket[]),
      ...(kagawaPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: kagawaPrefectureSources.records as SourceRecord[],
  },
  "takamatsu-city": {
    municipality: takamatsuCityMunicipality,
    plan: takamatsuCityPlan as TohokuFinance["plan"],
    records: [
      ...(takamatsuCityFiscal as FiscalRecord[]),
      ...(takamatsuCitySettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(takamatsuCityBudgetEvidence as EvidencePacket[]),
      ...(takamatsuCitySettlementEvidence as EvidencePacket[]),
    ],
    sources: takamatsuCitySources.records as SourceRecord[],
  },
  "ehime-prefecture": {
    municipality: ehimePrefectureMunicipality,
    plan: ehimePrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(ehimePrefectureFiscal as FiscalRecord[]),
      ...(ehimePrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(ehimePrefectureBudgetEvidence as EvidencePacket[]),
      ...(ehimePrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: ehimePrefectureSources.records as SourceRecord[],
  },
  "matsuyama-city": {
    municipality: matsuyamaCityMunicipality,
    plan: matsuyamaCityPlan as TohokuFinance["plan"],
    records: [
      ...(matsuyamaCityFiscal as FiscalRecord[]),
      ...(matsuyamaCitySettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(matsuyamaCityBudgetEvidence as EvidencePacket[]),
      ...(matsuyamaCitySettlementEvidence as EvidencePacket[]),
    ],
    sources: matsuyamaCitySources.records as SourceRecord[],
  },
  "iwate-prefecture": {
    municipality: iwatePrefectureMunicipality,
    plan: iwatePrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(iwatePrefectureFiscal as FiscalRecord[]),
      ...(iwatePrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(iwatePrefectureBudgetEvidence as EvidencePacket[]),
      ...(iwatePrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: iwatePrefectureSources.records as SourceRecord[],
  },
  "morioka-city": {
    municipality: moriokaCityMunicipality,
    plan: moriokaCityPlan as TohokuFinance["plan"],
    records: [
      ...(moriokaCityFiscal as FiscalRecord[]),
      ...(moriokaCitySettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(moriokaCityBudgetEvidence as EvidencePacket[]),
      ...(moriokaCitySettlementEvidence as EvidencePacket[]),
    ],
    sources: moriokaCitySources.records as SourceRecord[],
  },
  "aomori-prefecture": {
    municipality: aomoriPrefectureMunicipality,
    plan: aomoriPrefecturePlan as TohokuFinance["plan"],
    records: [
      ...(aomoriPrefectureFiscal as FiscalRecord[]),
      ...(aomoriPrefectureSettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(aomoriPrefectureBudgetEvidence as EvidencePacket[]),
      ...(aomoriPrefectureSettlementEvidence as EvidencePacket[]),
    ],
    sources: aomoriPrefectureSources.records as SourceRecord[],
  },
  "aomori-city": {
    municipality: aomoriCityMunicipality,
    plan: aomoriCityPlan as TohokuFinance["plan"],
    records: [
      ...(aomoriCityFiscal as FiscalRecord[]),
      ...(aomoriCitySettlement as FiscalRecord[]),
    ],
    evidencePackets: [
      ...(aomoriCityBudgetEvidence as EvidencePacket[]),
      ...(aomoriCitySettlementEvidence as EvidencePacket[]),
    ],
    sources: aomoriCitySources.records as SourceRecord[],
  },
  "fukushima-prefecture": {
    municipality: fukushimaPrefectureMunicipality,
    plan: fukushimaPrefecturePlan as TohokuFinance["plan"],
    records: [...(fukushimaPrefectureFiscal as FiscalRecord[]), ...(fukushimaPrefectureSettlement as FiscalRecord[])],
    evidencePackets: [...(fukushimaPrefectureBudgetEvidence as EvidencePacket[]), ...(fukushimaPrefectureSettlementEvidence as EvidencePacket[])],
    sources: fukushimaPrefectureSources.records as SourceRecord[],
  },
  "fukushima-city": {
    municipality: fukushimaCityMunicipality,
    plan: fukushimaCityPlan as TohokuFinance["plan"],
    records: [...(fukushimaCityFiscal as FiscalRecord[]), ...(fukushimaCitySettlement as FiscalRecord[])],
    evidencePackets: [...(fukushimaCityBudgetEvidence as EvidencePacket[]), ...(fukushimaCitySettlementEvidence as EvidencePacket[])],
    sources: fukushimaCitySources.records as SourceRecord[],
  },
  "yamagata-prefecture": {
    municipality: yamagataPrefectureMunicipality,
    plan: yamagataPrefecturePlan as TohokuFinance["plan"],
    records: [...(yamagataPrefectureFiscal as FiscalRecord[]), ...(yamagataPrefectureSettlement as FiscalRecord[])],
    evidencePackets: [...(yamagataPrefectureBudgetEvidence as EvidencePacket[]), ...(yamagataPrefectureSettlementEvidence as EvidencePacket[])],
    sources: yamagataPrefectureSources.records as SourceRecord[],
  },
  "yamagata-city": {
    municipality: yamagataCityMunicipality,
    plan: yamagataCityPlan as TohokuFinance["plan"],
    records: [...(yamagataCityFiscal as FiscalRecord[]), ...(yamagataCitySettlement as FiscalRecord[])],
    evidencePackets: [...(yamagataCityBudgetEvidence as EvidencePacket[]), ...(yamagataCitySettlementEvidence as EvidencePacket[])],
    sources: yamagataCitySources.records as SourceRecord[],
  },
  "akita-prefecture": {
    municipality: akitaPrefectureMunicipality,
    plan: akitaPrefecturePlan as TohokuFinance["plan"],
    records: [...(akitaPrefectureFiscal as FiscalRecord[]), ...(akitaPrefectureSettlement as FiscalRecord[])],
    evidencePackets: [...(akitaPrefectureBudgetEvidence as EvidencePacket[]), ...(akitaPrefectureSettlementEvidence as EvidencePacket[])],
    sources: akitaPrefectureSources.records as SourceRecord[],
  },
  "akita-city": {
    municipality: akitaCityMunicipality,
    plan: akitaCityPlan as TohokuFinance["plan"],
    records: [...(akitaCityFiscal as FiscalRecord[]), ...(akitaCitySettlement as FiscalRecord[])],
    evidencePackets: [...(akitaCityBudgetEvidence as EvidencePacket[]), ...(akitaCitySettlementEvidence as EvidencePacket[])],
    sources: akitaCitySources.records as SourceRecord[],
  },
};
export function tohokuBudgetRecord(slug: TohokuSlug, metric: string) {
  const { records, municipality } = tohokuFinance[slug];
  return records.find((record) =>
    record.municipality_id === municipality.id &&
    record.review_status === "reviewed" &&
    record.stage === "initial_budget" &&
    record.account_type === "general" &&
    record.fiscal_year === 2026 &&
    record.metric === metric,
  );
}
