import json
import os
import requests
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from src.config import settings
from src.core.logger import getLogger
from src.core.rabbitmq import RabbitMQ


_logger = getLogger("scraper")

_SEGMENTS = [
    {
        "section": "Particuliers",
        "listing_path": "/Particuliers/Tous-nos-placements/",
        "partner_id": 382,
        "network": "CRCA",
        "target": "RETAIL",
        "target_key": "particuliers",
    },
    {
        "section": "Professionnels",
        "listing_path": "/Professionnels-agriculteurs/Tous-nos-placements/",
        "partner_id": 383,
        "network": "CRCA",
        "target": "Institutionnel",
        "target_key": "pro_agri_ca",
    },
    {
        "section": "Entreprises",
        "listing_path": "/Entreprises-institutionnels-associations/Tous-nos-placements/",
        "partner_id": 384,
        "network": "CRCA",
        "target": "Institutionnel",
        "target_key": "entreprises_ca",
    },
]


def _build_driver() -> webdriver.Chrome:
    options = Options()
    if settings.SELENIUM_HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument(
        f"--window-size={settings.SELENIUM_WINDOW_WIDTH},{settings.SELENIUM_WINDOW_HEIGHT}"
    )
    options.add_argument(f"--user-agent={settings.USER_AGENT}")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    chromium_path = os.environ.get("CHROME_BIN", "/usr/bin/chromium")
    if os.path.exists(chromium_path):
        options.binary_location = chromium_path
    return webdriver.Chrome(options=options)


def _fetch_all_funds(segment: dict) -> list[dict]:
    base_params = {
        "partnerId": segment["partner_id"],
        "locale": settings.FDR_LOCALE,
        "country": settings.FDR_COUNTRY,
        "network": segment["network"],
        "target": segment["target"],
        "targetKey": segment["target_key"],
        "size": settings.FDR_PAGE_SIZE,
    }
    headers = {
        "User-Agent": settings.USER_AGENT,
        "Referer": f"{settings.SITE}{segment['listing_path']}",
        "Accept": "application/json",
    }
    docs, page = [], 1
    while True:
        resp = requests.get(
            f"{settings.SITE}/product-services/fdr/share/v1/search",
            params={**base_params, "page": page},
            headers=headers,
            timeout=settings.TIMEOUT,
        )
        resp.raise_for_status()
        data = resp.json()
        batch = data.get("docs", [])
        docs.extend(batch)
        if len(docs) >= data.get("numFound", 0) or not batch:
            break
        page += 1
    return docs


def _get(obj, *keys, default=None):
    for k in keys:
        if not isinstance(obj, dict):
            return default
        obj = obj.get(k)
        if obj is None:
            return default
    return obj if obj is not None else default


def _perf(gli: dict, period: str) -> float | None:
    return _get(gli, period, "value")


def _extract_fields(fund: dict, section: str) -> dict:
    cls = fund.get("class") or {}
    comp = fund.get("comp") or {}
    costs = fund.get("costs") or {}
    costs_ea = costs.get("ea") or {}
    fund_info = fund.get("fund") or {}
    last_nav = fund.get("lastNav") or {}
    performances = fund.get("performances") or {}
    gli = performances.get("gli") or {}
    ann = performances.get("ann") or {}
    eligibility_labels = {e.get("label", "") for e in (fund.get("eligibilities") or [])}
    geo_zones = [
        _get(z, "geographicalZone", "label")
        for z in (comp.get("geographicalZones") or [])
        if _get(z, "geographicalZone", "label")
    ]

    return {
        "section": section,
        "isin": fund.get("isin"),
        "name": fund.get("label"),
        "asset_category_1": _get(comp, "assetClass1", "label"),
        "asset_category_2": _get(comp, "assetClass2", "label"),
        "asset_category_3": _get(comp, "assetClass3", "label"),
        "fund_family": comp.get("fundFamily"),
        "management_company": _get(fund_info, "managementCompany", "label"),
        "legal_category": _get(fund_info, "legalCategory", "label"),
        "legal_form": _get(fund_info, "legalForm", "label"),
        "legislation_country": _get(fund_info, "legislationCountry", "iso3Code"),
        "currency": _get(fund, "currency", "iso3Code"),
        "launch_date": fund.get("launchDate"),
        "is_closed": fund.get("closed", False),
        "is_etf": costs.get("isEtf", False),
        "sri": fund.get("syntheticRiskIndicatorNote"),
        "srri": cls.get("srri") or cls.get("syntheticRiskAndRewardIndicator"),
        "volatility": None,
        "benchmark": cls.get("referenceBench", {}).get("label") if isinstance(cls.get("referenceBench"), dict) else None,
        "perf_date": gli.get("date"),
        "perf_ytd": _perf(gli, "ytd"),
        "perf_1m": _perf(gli, "1m"),
        "perf_3m": _perf(gli, "3m"),
        "perf_6m": _perf(gli, "6m"),
        "perf_1y": _perf(gli, "1y"),
        "perf_2y": _perf(gli, "2y"),
        "perf_3y": _perf(gli, "3y"),
        "perf_5y": _perf(gli, "5y"),
        "perf_10y": _perf(gli, "10y"),
        "perf_inception": _perf(gli, "itd"),
        "perf_1y_ann": _perf(ann, "1y"),
        "perf_3y_ann": _perf(ann, "3y"),
        "perf_5y_ann": _perf(ann, "5y"),
        "ter": costs_ea.get("ogc"),
        "entry_fee_max": cls.get("maxDirectSubscriptionFee"),
        "exit_fee_max": cls.get("maxDirectRedemptionFee"),
        "management_fee_max": cls.get("maxDirectFeesManagementFees"),
        "management_fee_actual": cls.get("actualDirectFeesManagementFees"),
        "has_performance_fees": costs.get("performanceFees", False),
        "performance_fees_rate": costs_ea.get("perfFees"),
        "performance_fees_detail": cls.get("overPerfCommissionValueWithDetail"),
        "nav": last_nav.get("value"),
        "nav_date": last_nav.get("date"),
        "nav_daily_change_pct": last_nav.get("variationPercent"),
        "total_assets": last_nav.get("assets"),
        "life_insurance_eligible": fund.get("lifeInsuranceEligibility", False),
        "pea_eligible": cls.get("peaEligibility", "Eligible PEA" in eligibility_labels),
        "peb_eligible": cls.get("pebEligibility", "Eligible PEB" in eligibility_labels),
        "geographic_zones": geo_zones,
        "geographic_exposure": _get(comp, "geographicExposure", "label"),
        "investment_duration": _get(comp, "investmentDuration", "label"),
        "minimum_holding_period": _get(comp, "minimumRecommendedHoldingPeriod", "label"),
        "main_manager": _get(comp, "mainManager", "label"),
        "management_strategy": _get(comp, "managementStrategy", "label"),
        "has_guarantee": comp.get("guaranteeFlag", False),
        "maturity_date": comp.get("opcvmMaturityDate"),
    }


def scrape_and_publish(rabbitmq: RabbitMQ) -> None:
    driver = _build_driver()
    try:
        total_published = 0
        for segment in _SEGMENTS:
            driver.get(f"{settings.SITE}{segment['listing_path']}")
            WebDriverWait(driver, settings.TIMEOUT).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-tip-widget]"))
            )
            _logger.info("Section '%s' listing loaded", segment["section"])

            funds = _fetch_all_funds(segment)
            _logger.info("Fetched %d funds for section '%s'", len(funds), segment["section"])

            for i, raw in enumerate(funds):
                fund_data = _extract_fields(raw, segment["section"])
                rabbitmq.publish(
                    settings.RABBITMQ_QUEUE,
                    json.dumps(fund_data, ensure_ascii=False),
                )
                _logger.info(
                    "[%s] Published [%d/%d] %s — %s",
                    segment["section"],
                    i + 1,
                    len(funds),
                    fund_data["isin"],
                    fund_data["name"],
                )
                total_published += 1

        _logger.info("Done — published %d fund documents total", total_published)
    finally:
        driver.quit()
