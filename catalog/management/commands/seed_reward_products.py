"""Registra en el catalogo los productos de la recompensa de Kickstarter
(idempotente, dry-run por defecto).

Apps ancla - Creative Suite (según `CROWDFUNDING-NAIRA-STUDIO/04-RECOMPENSAS.md` §7):
    art-code-lab · autodesigner · anime-poster-lab · math-shape-lab · suyoka-music-machine

Extras PyQt6 - Suyoka Software / grupo B (según `04-RECOMPENSAS.md` §16):
    image-batch-converter · build-forge-studio · audio-stem-extractor ·
    subtitle-editor · lofi-generator · dream-diary · inspiration-deck · my-writer-app

Módulos SaaS (según `04-RECOMPENSAS.md` §24):
    erp · recruiterflow · skeletor · commerceflow · chatbot-integration ·
    ultra-scrapper · job-scout · audio-stem-extractor-saas

Base de datos aplicada (verificable):
    - slug/nombre/plataforma: `04-RECOMPENSAS.md` + `08-STATUS-APPS-FOR-REWARD.md` §5.
    - platform: `08` (Art Code Lab = app de escritorio Python -> pyqt6;
      Autodesigner = Django -> web; Music Machine = C++/JUCE -> native;
      Anime Poster Lab / Math Shape Lab = PyQt6 -> pyqt6;
      ImageBatchConverter / BuildForgeStudio / AudioStemExtractor / etc = PyQt6 -> pyqt6).
    - price_eur = 15.00: tier Starter de `04`/`12` (1 licencia de app a elegir);
      el precio suelto de catalogo todavia figura como PENDIENTE en los add-ons
      de `12`, asi que 15 € es la unica cifra trazable por app.
    - updates_months = 12: mismo patron que `SDK/mock/products.example.json`.
    - Los modulos SaaS usan codigo `subscription_yearly` (acceso anual en tiers altos).

Uso:
    python manage.py seed_reward_products            # dry-run
    python manage.py seed_reward_products --apply     # escribe
"""

from __future__ import annotations

from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Edition, Product

# Ediciones de la campana: una licencia perpetua por app de escritorio,
# suscripcion anual para los modulos SaaS.
PRICE_EUR = Decimal("15.00")
UPDATES_MONTHS = 12

# Apps de escritorio (licencia perpetua, 12 meses de updates).
DESKTOP_PRODUCTS = [
    {
        "slug": "art-code-lab",
        "name": "ART CODE LAB",
        "platform": Product.PLATFORM_PYQT6,
        "category": "creative-coding",
        "edition": {
            "name": "Perpetua",
            "features": ["editor", "sandbox", "gallery", "export"],
        },
    },
    {
        "slug": "autodesigner",
        "name": "AUTODESIGNER",
        "platform": Product.PLATFORM_WEB,
        "category": "design",
        "edition": {
            "name": "Perpetua",
            "features": ["gallery", "svg", "dxf", "pdf"],
        },
    },
    {
        "slug": "anime-poster-lab",
        "name": "ANIME POSTER LAB",
        "platform": Product.PLATFORM_PYQT6,
        "category": "generative-art",
        "edition": {
            "name": "Perpetua",
            "features": ["poster-generation", "concept-art", "export"],
        },
    },
    {
        "slug": "math-shape-lab",
        "name": "MATH SHAPE LAB",
        "platform": Product.PLATFORM_PYQT6,
        "category": "visual-computation",
        "edition": {
            "name": "Perpetua",
            "features": ["fourier-harmonics", "shape-generation", "export"],
        },
    },
    {
        "slug": "suyoka-music-machine",
        "name": "SUYOKA MUSIC MACHINE",
        "platform": Product.PLATFORM_NATIVE,
        "category": "music",
        "edition": {
            "name": "Perpetua",
            "features": ["engine", "ui"],
        },
    },
]

# Extras PyQt6 / Suyoka Software (licencia perpetua, 12 meses de updates).
PYQT6_EXTRAS = [
    {
        "slug": "image-batch-converter",
        "name": "IMAGE BATCH CONVERTER",
        "platform": Product.PLATFORM_PYQT6,
        "category": "utility",
        "edition": {
            "name": "Perpetua",
            "features": ["batch-conversion", "progress", "qthread"],
        },
    },
    {
        "slug": "build-forge-studio",
        "name": "BUILD FORGE STUDIO",
        "platform": Product.PLATFORM_PYQT6,
        "category": "utility",
        "edition": {
            "name": "Perpetua",
            "features": ["build-env", "dev-tools", "main-window"],
        },
    },
    {
        "slug": "audio-stem-extractor",
        "name": "AUDIO STEM EXTRACTOR",
        "platform": Product.PLATFORM_PYQT6,
        "category": "audio",
        "edition": {
            "name": "Perpetua",
            "features": ["bpm", "pitch", "trim", "normalize"],
        },
    },
    {
        "slug": "subtitle-editor",
        "name": "SUBTITLE EDITOR",
        "platform": Product.PLATFORM_PYQT6,
        "category": "utility",
        "edition": {
            "name": "Perpetua",
            "features": ["subtitle-editing"],
        },
    },
    {
        "slug": "lofi-generator",
        "name": "LOFI GENERATOR",
        "platform": Product.PLATFORM_PYQT6,
        "category": "music",
        "edition": {
            "name": "Perpetua",
            "features": ["lofi-generation"],
        },
    },
    {
        "slug": "dream-diary",
        "name": "DREAM DIARY",
        "platform": Product.PLATFORM_PYQT6,
        "category": "utility",
        "edition": {
            "name": "Perpetua",
            "features": ["dream-logging"],
        },
    },
    {
        "slug": "inspiration-deck",
        "name": "INSPIRATION DECK",
        "platform": Product.PLATFORM_PYQT6,
        "category": "utility",
        "edition": {
            "name": "Perpetua",
            "features": ["inspiration-cards"],
        },
    },
    {
        "slug": "math-shape-lab",
        "name": "MATH SHAPE LAB",
        "platform": Product.PLATFORM_PYQT6,
        "category": "visual-computation",
        "edition": {
            "name": "Perpetua",
            "features": ["fourier-harmonics", "shape-generation", "export"],
        },
    },
    {
        "slug": "naira-quicktube",
        "name": "NAIRA DL / QUICKTUBE DOWNLOADER",
        "platform": Product.PLATFORM_PYQT6,
        "category": "utility",
        "edition": {
            "name": "Perpetua",
            "features": ["download", "playlist", "audio-conversion"],
        },
    },
]

# Apps de escritorio Electron de Suyoka Software (licencia perpetua, 12 meses de updates).
SUYOKA_APPS = [
    {
        "slug": "suyoka-audiobook-generator",
        "name": "SUYOKA Audiobook Generator",
        "platform": Product.PLATFORM_ELECTRON,
        "category": "media",
        "edition": {
            "name": "Perpetua",
            "features": ["epub-to-audiobook", "multiple-voices", "auto-chapters"],
        },
    },
    {
        "slug": "suyoka-disk-analyzer",
        "name": "SUYOKA Disk Analyzer",
        "platform": Product.PLATFORM_ELECTRON,
        "category": "files",
        "edition": {
            "name": "Perpetua",
            "features": ["visual-disk-map", "giant-files-detection", "extension-classification"],
        },
    },
    {
        "slug": "suyoka-duplicate-hunter",
        "name": "SUYOKA Duplicate Hunter",
        "platform": Product.PLATFORM_ELECTRON,
        "category": "files",
        "edition": {
            "name": "Perpetua",
            "features": ["duplicate-files", "similar-images", "duplicate-docs"],
        },
    },
    {
        "slug": "suyoka-file-renamer",
        "name": "SUYOKA File Renamer",
        "platform": Product.PLATFORM_ELECTRON,
        "category": "files",
        "edition": {
            "name": "Perpetua",
            "features": ["mass-rename", "preview", "rules-by-extension"],
        },
    },
    {
        "slug": "suyoka-hub",
        "name": "SUYOKA Hub",
        "platform": Product.PLATFORM_ELECTRON,
        "category": "utility",
        "edition": {
            "name": "Perpetua",
            "features": ["app-launcher", "shared-settings", "dark-mode"],
        },
    },
    {
        "slug": "suyoka-media-converter",
        "name": "SUYOKA Media Converter",
        "platform": Product.PLATFORM_ELECTRON,
        "category": "media",
        "edition": {
            "name": "Perpetua",
            "features": ["video-to-audio", "audio-to-audio", "image-to-image"],
        },
    },
    {
        "slug": "suyoka-metadata-cleaner",
        "name": "SUYOKA Metadata Cleaner",
        "platform": Product.PLATFORM_ELECTRON,
        "category": "privacy",
        "edition": {
            "name": "Perpetua",
            "features": ["remove-exif", "remove-gps", "drag-drop"],
        },
    },
    {
        "slug": "suyoka-ocr-studio",
        "name": "SUYOKA OCR Studio",
        "platform": Product.PLATFORM_ELECTRON,
        "category": "ai",
        "edition": {
            "name": "Perpetua",
            "features": ["image-to-text", "scan-to-text", "translate"],
        },
    },
    {
        "slug": "suyoka-pdf-toolkit",
        "name": "SUYOKA PDF Toolkit",
        "platform": Product.PLATFORM_ELECTRON,
        "category": "pdf",
        "edition": {
            "name": "Perpetua",
            "features": ["merge", "split", "compress", "rotate", "extract-pages"],
        },
    },
    {
        "slug": "suyoka-stem-extractor",
        "name": "SUYOKA Stem Extractor",
        "platform": Product.PLATFORM_ELECTRON,
        "category": "audio",
        "edition": {
            "name": "Perpetua",
            "features": ["stem-extraction", "bpm", "pitch", "normalize"],
        },
    },
    {
        "slug": "suyoka-subtitle-studio",
        "name": "SUYOKA Subtitle Studio",
        "platform": Product.PLATFORM_ELECTRON,
        "category": "media",
        "edition": {
            "name": "Perpetua",
            "features": ["generate-srt", "translate", "sync", "burn-subtitles"],
        },
    },
    {
        "slug": "suyoka-whisper-transcriber",
        "name": "SUYOKA Whisper Transcriber",
        "platform": Product.PLATFORM_ELECTRON,
        "category": "ai",
        "edition": {
            "name": "Perpetua",
            "features": ["audio-to-transcription", "local-processing", "srt-vtt"],
        },
    },
    {
        "slug": "suyoka-youtube-downloader",
        "name": "SUYOKA YouTube Downloader",
        "platform": Product.PLATFORM_ELECTRON,
        "category": "media",
        "edition": {
            "name": "Perpetua",
            "features": ["youtube-download", "playlists", "mp3-mp4"],
        },
    },
]

# Modulos SaaS (suscripcion anual, acceso en tiers altos).
SAAS_PRODUCTS = [
    {
        "slug": "erp",
        "name": "ERP",
        "platform": Product.PLATFORM_API,
        "category": "saas",
        "edition": {
            "name": "Suscripcion anual",
            "features": ["erp-access"],
        },
    },
    {
        "slug": "recruiterflow",
        "name": "RecruiterFlow",
        "platform": Product.PLATFORM_API,
        "category": "saas",
        "edition": {
            "name": "Suscripcion anual",
            "features": ["recruiterflow-access"],
        },
    },
    {
        "slug": "skeletor",
        "name": "Skeletor",
        "platform": Product.PLATFORM_API,
        "category": "saas",
        "edition": {
            "name": "Suscripcion anual",
            "features": ["skeletor-access"],
        },
    },
    {
        "slug": "commerceflow",
        "name": "CommerceFlow",
        "platform": Product.PLATFORM_API,
        "category": "saas",
        "edition": {
            "name": "Suscripcion anual",
            "features": ["commerceflow-access"],
        },
    },
    {
        "slug": "chatbot-integration",
        "name": "Chatbot Integration",
        "platform": Product.PLATFORM_API,
        "category": "saas",
        "edition": {
            "name": "Suscripcion anual",
            "features": ["chatbot-access"],
        },
    },
    {
        "slug": "ultra-scrapper",
        "name": "UltraScrapper",
        "platform": Product.PLATFORM_API,
        "category": "saas",
        "edition": {
            "name": "Suscripcion anual",
            "features": ["scraping-access"],
        },
    },
    {
        "slug": "job-scout",
        "name": "JobScout",
        "platform": Product.PLATFORM_API,
        "category": "saas",
        "edition": {
            "name": "Suscripcion anual",
            "features": ["job-scout-access"],
        },
    },
    {
        "slug": "audio-stem-extractor-saas",
        "name": "AudioStemExtractor (SaaS)",
        "platform": Product.PLATFORM_API,
        "category": "saas",
        "edition": {
            "name": "Suscripcion anual",
            "features": ["audio-stem-access"],
        },
    },
]


def _upsert(spec, edition_code, updates_months, price_eur):
    product, _ = Product.objects.update_or_create(
        slug=spec["slug"],
        defaults={
            "name": spec["name"],
            "platform": spec["platform"],
            "category": spec["category"],
            "is_active": True,
        },
    )
    edition, _ = Edition.objects.update_or_create(
        product=product,
        code=edition_code,
        defaults={
            "name": spec["edition"]["name"],
            "features": spec["edition"]["features"],
            "updates_months": updates_months,
            "price_eur": price_eur,
        },
    )
    return product, edition


class Command(BaseCommand):
    help = (
        "Registra los productos/ediciones de la recompensa de crowdfunding "
        "(idempotente, dry-run por defecto)."
    )

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true", help="Escribe los cambios.")

    def handle(self, *args, **options):
        apply = options["apply"]
        prod_created = prod_updated = 0
        ed_created = ed_updated = 0

        specs = DESKTOP_PRODUCTS + PYQT6_EXTRAS + SAAS_PRODUCTS + SUYOKA_APPS
        saas_slugs = {s["slug"] for s in SAAS_PRODUCTS}

        with transaction.atomic():
            for spec in specs:
                is_saas = spec["slug"] in saas_slugs
                edition_code = (
                    Edition.CODE_SUB_YEARLY if is_saas else Edition.CODE_PERPETUAL
                )
                updates = None if is_saas else UPDATES_MONTHS
                price = (
                    Decimal("59.00")
                    if spec["slug"] == "erp"
                    else Decimal("15.00")
                )
                product, p_created = Product.objects.update_or_create(
                    slug=spec["slug"],
                    defaults={
                        "name": spec["name"],
                        "platform": spec["platform"],
                        "category": spec["category"],
                        "is_active": True,
                    },
                )
                prod_created += int(p_created)
                prod_updated += int(not p_created)

                edition, e_created = Edition.objects.update_or_create(
                    product=product,
                    code=edition_code,
                    defaults={
                        "name": spec["edition"]["name"],
                        "features": spec["edition"]["features"],
                        "updates_months": updates,
                        "price_eur": price,
                    },
                )
                ed_created += int(e_created)
                ed_updated += int(not e_created)

                self.stdout.write(
                    f"  - {product.slug} [{product.platform}] "
                    f"edicion {edition.code} = {edition.price_eur} EUR "
                    f"(updates={edition.updates_months})"
                )

            if not apply:
                transaction.set_rollback(True)

        mode = "APPLY" if apply else "DRY-RUN"
        self.stdout.write(
            self.style.SUCCESS(
                f"[{mode}] catalogo: productos {prod_created} nuevos / "
                f"{prod_updated} actualizados; ediciones {ed_created} nuevas / "
                f"{ed_updated} actualizadas."
            )
        )
        if not apply:
            self.stdout.write("Nada escrito (usa --apply para persistir).")
