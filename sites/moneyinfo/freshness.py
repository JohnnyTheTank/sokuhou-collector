"""List editorial price review dates and their private source references."""
import argparse
from datetime import date, timedelta

from case_articles import CASES, AVERAGE
from case_finances import SOURCES

REVIEWS = {
    "case-family-trip": (14, ("rail", "stay", "stay_tax", "kyoto_bus", "reserved")),
    "case-weeknight-dinner": (14, ("deli", "cook", "kit", "deli_delivery", "deli_shipping", "deli_frozen",
                                  "dinner_rice", "dinner_side", "dinner_soup")),
    "case-temporary-appliances": (30, ("rental", "rental_setup", "rental_area", "purchase", "recycle",
                                      "recycle_dropoff", "purchase_delivered", "purchase_pickup", "purchase_recycle")),
    "article": (30, ("stamp", "brokerage")),
    "travel-cost-average": (180, ("tourism",)),
    # the consultation type (consult/*.md): the sources are kept in the editors' notes, not in the repository
    "case-marriage-new-life": (180, ()), "case-household-check-50s": (180, ()), "case-retirement-30million": (180, ()), "case-hobby-cost-compare": (180, ()), "case-savings-30million-years": (180, ()), "case-fixed-cost-review": (180, ()), "case-monthly-30000-accumulation": (90, ()), "case-side-job-employer-notice": (90, ()), "case-saving-1million-yearly": (180, ()), "case-moving-cost-saving": (180, ()), "case-family4-saving": (180, ()), "case-food-cost-saving": (180, ()), "case-single-living-saving": (180, ()), "case-university-living-cost": (180, ()), "case-car-household-budget": (180, ()), "case-saving-accounts-comparison": (90, ()), "case-first-living": (180, ()), "case-childbirth-leave": (180, ()), "case-parent-care": (180, ()), "case-deposit-types": (90, ()), "case-year-end-expenses": (40, ()),
    "case-hobby-side-income": (90, ()), "case-income-plus-1million": (90, ()), "case-passive-income-500k": (90, ()), "case-side-job-tax-return": (40, ()),
}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--as-of", type=date.fromisoformat, default=date.today())
    parser.add_argument("--due", action="store_true", help="期限が来た記事だけを表示")
    args = parser.parse_args()
    for case in (*CASES, AVERAGE):
        days, refs = REVIEWS[case["slug"]]
        checked = date.fromisoformat(case["checked"])
        expires = checked + timedelta(days=days)
        if args.due and expires > args.as_of:
            continue
        print(f"{case['slug']}.html  確認 {checked}  次回 {expires}")
        for ref in refs:
            print(f"  {SOURCES[ref]}")
