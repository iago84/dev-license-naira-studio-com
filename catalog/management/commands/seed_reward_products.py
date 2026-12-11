"""Registra en el catalogo los productos ancla de la recompensa de Kickstarter
(idempotente, dry-run por defecto).

Ancla (segun `CROWDFUNDING-NAIRA-STUDIO/08-STATUS-APPS-FOR-REWARD.md` §5):
    art-code-lab · autodesigner · suyoka-music-machine

Base de datos aplicada (verificable):
    - slug/nombre: `datos_campana.json` + `08` §5.
    - platform: `08` (Art Code Lab = app de escritorio Python -> pyqt6;
      Autodesigner = Django -> web; Music Machine = C++/JUCE -> native).
    - price_eur = 15.00: tier Starter de `04`/`12` (1 licencia de app a elegir);
      el precio suelto de catalogo todavia figura como PENDIENTE en los add-ons
      de `12`, asi que 15 € es la unica cifra trazable por app.
    - updates_months = 12: mismo patron que `SDK/mock/products.example.json`.

Uso:
    python manage.py seed_reward_products            # dry-run
    python manage.py seed_reward_products --apply     # escribe
"""

from __future__ import annotations

from decimal import Decimal

from django.core.management.base import BaseCommand
from django.db import transaction

from catalog.models import Edition, Product

# Ediciones de la campana: una licencia perpetua por app.
PRICE_EUR = Decimal("15.00")
UPDATES_MONTHS = 12

PRODUCTS = [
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


class Command(BaseCommand):
    help = (
        "Registra los productos/ediciones ancla de la recompensa "
        "(idempotente, dry-run por defecto)."
    )

    def add_arguments(self, parser):
        parser.add_argument("--apply", action="store_true", help="Escribe los cambios.")

    def handle(self, *args, **options):
        apply = options["apply"]
        prod_created = prod_updated = 0
        ed_created = ed_updated = 0

        with transaction.atomic():
            for spec in PRODUCTS:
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
                    code=Edition.CODE_PERPETUAL,
                    defaults={
                        "name": spec["edition"]["name"],
                        "features": spec["edition"]["features"],
                        "updates_months": UPDATES_MONTHS,
                        "price_eur": PRICE_EUR,
                    },
                )
                ed_created += int(e_created)
                ed_updated += int(not e_created)

                self.stdout.write(
                    f"  - {product.slug} [{product.platform}] "
                    f"edicion {edition.code} = {edition.price_eur} EUR"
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
