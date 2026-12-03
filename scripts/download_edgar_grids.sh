#!/bin/bash
# EDGAR v6.0 / EDGAR_2026_GHG 0.1° 격자 배출량(CO2, CH4) 내려받기 → reference/edgar_grid/
#   총량: v6.0 2014–2018, 2026 2014–2020 / 부문별: v6.0 2018, 2026 2020
set -u; cd "$(dirname "$0")/../reference/edgar_grid"
B=https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/EDGAR/datasets
get(){ [ -s "$2" ] && return 0; curl -fsSL --retry 3 -o "$2.part" "$1" && mv "$2.part" "$2" && echo "ok $2" || { rm -f "$2.part"; echo "MISS $1"; }; }
V6C=v60_GHG/CO2_excl_short-cycle_org_C; V6M=v60_GHG/CH4
for y in 2014 2015 2016 2017 2018; do
  get $B/$V6C/TOTALS/v6.0_CO2_excl_short-cycle_org_C_${y}_TOTALS.0.1x0.1.zip v60_CO2_${y}_TOTALS.zip
  get $B/$V6M/TOTALS/v6.0_CH4_${y}_TOTALS.0.1x0.1.zip v60_CH4_${y}_TOTALS.zip; done
for y in 2014 2015 2016 2017 2018 2019 2020; do for g in CO2 CH4; do
  get $B/EDGAR_2026_GHG/$g/TOTALS/emi_nc/EDGAR_2026_GHG_${g}_${y}_TOTALS_emi_nc.zip e26_${g}_${y}_TOTALS.zip; done; done
for s in AGS CHE ENE FFF IND IRO NEU NFE NMM PRO PRU_SOL RCO REF_TRF SWD_INC TNR_Aviation_CDS TNR_Aviation_CRS TNR_Aviation_LTO TNR_Aviation_SPS TNR_Other TNR_Ship TRO_noRES; do
  get $B/$V6C/$s/v6.0_CO2_excl_short-cycle_org_C_2018_$s.0.1x0.1.zip v60_CO2_2018_$s.zip; done
for s in AGS AWB CHE ENE ENF FFF IND IRO MNM PRO PRO_COAL PRO_GAS PRO_OIL RCO REF_TRF SWD_INC SWD_LDF TNR_Aviation_CDS TNR_Aviation_CRS TNR_Aviation_LTO TNR_Aviation_SPS TNR_Other TNR_Ship TRO_noRES WWT; do
  get $B/$V6M/$s/v6.0_CH4_2018_$s.0.1x0.1.zip v60_CH4_2018_$s.zip; done
for s in AGS CHE ENE IND IRO NEU NFE NMM PRO_FFF PRU_SOL RCO REF_TRF SWD_INC TNR_Aviation_CDS TNR_Aviation_CRS TNR_Aviation_LTO TNR_Aviation_SPS TNR_Other TNR_Ship TRO; do
  get $B/EDGAR_2026_GHG/CO2/$s/emi_nc/EDGAR_2026_GHG_CO2_2020_${s}_emi_nc.zip e26_CO2_2020_$s.zip; done
for s in AGS AWB CHE ENE ENF IND IRO MNM PRO_COAL PRO_FFF PRO_GAS PRO_OIL RCO REF_TRF SWD_INC SWD_LDF TNR_Aviation_CDS TNR_Aviation_CRS TNR_Aviation_LTO TNR_Aviation_SPS TNR_Other TNR_Ship TRO WWT; do
  get $B/EDGAR_2026_GHG/CH4/$s/emi_nc/EDGAR_2026_GHG_CH4_2020_${s}_emi_nc.zip e26_CH4_2020_$s.zip; done
echo DONE
