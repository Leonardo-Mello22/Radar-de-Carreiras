"""Browser checks for the regions and date-range branch."""
from __future__ import annotations

import argparse
import csv
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def choose(page, key, value):
    expect(page.locator('[data-testid="stApp"]')).to_have_attribute("data-test-script-state", "notRunning")
    widget = page.locator(f".st-key-{key} input")
    widget.click()
    widget.fill(value)
    page.get_by_role("option", name=value, exact=True).click()
    expect(widget).to_have_value(value)
    expect(page.locator('[data-testid="stApp"]')).to_have_attribute("data-test-script-state", "notRunning")


def check(url, evidence, channel=None):
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel=channel)
        for width in (1440, 390):
            page = browser.new_page(viewport={"width": width, "height": 1000})
            page.goto(url, wait_until="domcontentloaded")
            expect(page.get_by_text("432.452", exact=True)).to_be_visible(timeout=15000)
            expect(page.get_by_text("Cada fonte é analisada separadamente", exact=True)).to_be_visible()
            choose(page, "c_regiao", "Sul")
            expect(page.locator(".st-key-c_uf input")).to_have_value("Sul")
            choose(page, "c_de", "Abr/2025")
            expect(page.get_by_text("Abr/2025 a Set/2026 · Sul · TI em geral", exact=True)).to_be_visible()
            old_class = page.locator('div[class*="st-key-export_"]').get_attribute("class")
            old_key = next(item for item in old_class.split() if item.startswith("st-key-export_"))
            choose(page, "c_ate", "Jun/2025")
            expect(page.get_by_text("Abr/2025 a Jun/2025 · Sul · TI em geral", exact=True)).to_be_visible()
            expect(page.locator(f".{old_key}")).to_have_count(0)
            expect(page.locator('[data-testid="stApp"]')).to_have_attribute("data-test-script-state", "notRunning")
            expect(page.get_by_text("medianas mensais por estado", exact=False).first).to_be_visible()
            with page.expect_download() as exported:
                page.get_by_role("button", name="Baixar dados desta tela (CSV)", exact=True).click()
            with exported.value.path().open(encoding="utf-8-sig", newline="") as stream:
                rows = list(csv.DictReader(stream))
            assert len(rows) == 9, (len(rows), rows[0]["Período selecionado"])
            assert {row["Recorte"] for row in rows} == {"PR", "SC", "RS"}
            assert {row["Mês"] for row in rows} == {"Abr/2025", "Mai/2025", "Jun/2025"}
            assert all(row["Preços de referência"] == "Mar/2025" for row in rows)
            assert all(row["Área selecionada"] == "Todas" for row in rows)
            page.get_by_role("button", name="Limpar filtros", exact=True).click()
            expect(page.get_by_text("432.452", exact=True)).to_be_visible()
            choose(page, "c_de", "Set/2026")
            choose(page, "c_ate", "Jan/2025")
            expect(page.get_by_text("O mês inicial deve ser anterior ou igual ao mês final.", exact=True)).to_be_visible()
            expect(page.locator('[data-testid="stMetric"]')).to_have_count(0)
            page.get_by_role("button", name="Limpar filtros", exact=True).click()
            expect(page.get_by_text("432.452", exact=True)).to_be_visible()
            page.locator(".st-key-c_de").scroll_into_view_if_needed()
            page.screenshot(path=str(evidence / f"filtros_{width}.png"))
            for index, heading in ((1, "Como é o perfil"), (2, "O que dá para estimar"),
                                   (3, "O que a turma"), (4, "De onde vêm os números")):
                page.locator(f".st-key-navtab_{index} button").click()
                expect(page.locator(".pintro h2")).to_contain_text(heading)
                expect(page.locator('[data-testid="stException"]')).to_have_count(0)
            page.close()
        browser.close()
    print("OK: desktop/mobile, cinco abas, Sul, intervalo livre, CSV, reset e datas invertidas.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8502/")
    parser.add_argument("--evidencias", type=Path, required=True)
    parser.add_argument("--channel", help="Navegador instalado opcional, por exemplo msedge.")
    args = parser.parse_args()
    args.evidencias.mkdir(parents=True, exist_ok=True)
    check(args.url, args.evidencias, args.channel)
