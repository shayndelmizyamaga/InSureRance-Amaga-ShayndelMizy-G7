from django.db import migrations


STARTER_LESSONS = [
    (
        "How Insurance Works",
        "Insurance helps people manage the cost of specified losses. Many policyholders pay "
        "premiums into a pool, and the insurer uses that pool to pay covered claims. Paying a "
        "premium buys protection for the policy period, even if you never make a claim.\n\n"
        "Think of a student who can replace a lost notebook from savings but could struggle to "
        "pay a large hospital bill. Insurance can help with some large costs, depending on the "
        "events and expenses the policy covers. Savings can still matter for small expenses and "
        "costs the policy leaves out.\n\n"
        "Practice: Pick two unexpected expenses. Which could you handle yourself, and which "
        "would be hard to pay without help?",
    ),
    (
        "Reading an Insurance Policy",
        "An insurance policy is the written agreement. The policyholder owns the policy, "
        "the insurer provides the coverage, and the insured person or property is what the "
        "policy protects. In some policies, the beneficiary is the person designated to "
        "receive a benefit.\n\n"
        "Start by finding the coverage dates, insured people or property, and what events "
        "qualify for a benefit. Then read the limits, exclusions, and any endorsements "
        "that change the original terms. Check whether a waiting period applies. A summary "
        "can help you find these details in the policy wording.\n\n"
        "Practice: If coverage starts on June 10 and an accident happens on June 9, "
        "which section of the policy would you check first?",
    ),
    (
        "Premiums, Deductibles, and Limits",
        "The premium is the price of coverage. A deductible is an amount you pay toward "
        "a covered loss before the insurer pays its share. A coverage limit caps what "
        "the insurer pays under the applicable part of the policy.\n\n"
        "Imagine a covered repair costs ₱12,000 and the policy applies a ₱2,000 deductible. "
        "If the applicable limit is above the remaining cost and no other conditions "
        "affect the payment, the insurer would pay ₱10,000. A real claim may have different "
        "rules or several limits.\n\n"
        "Practice: If two policies have the same premium, what difference would a larger "
        "deductible make to your share of a covered repair?",
    ),
    (
        "Health Insurance Basics",
        "Health insurance can help pay for eligible care, such as consultations, tests, "
        "or hospital treatment, depending on the plan. A plan may limit which hospitals "
        "or clinics you can use or require approval before certain services.\n\n"
        "A copayment is a fixed share of an eligible service, while coinsurance is a "
        "percentage share. Check the plan's rules for deductibles, cost sharing, service "
        "limits, and exclusions when estimating what a visit may cost.\n\n"
        "Practice: Your clinic says it accepts your plan. What else could you ask about "
        "the particular test you need before assuming it is covered?",
    ),
    (
        "Life Insurance and Beneficiaries",
        "Life insurance typically pays a death benefit to the named beneficiary if the "
        "insured person dies while covered and the policy conditions are met. That benefit "
        "may help someone who depends on the insured person's income or support.\n\n"
        "Term life offers coverage for a defined period. Permanent life policies are "
        "designed to provide longer-term coverage while their requirements are met. "
        "The policy explains how long coverage lasts, what premiums apply, and how to "
        "name or update a beneficiary.\n\n"
        "Practice: What might change the beneficiary or coverage questions you would ask "
        "if someone began depending on your income?",
    ),
    (
        "Property and Motor Insurance",
        "Property insurance can help with damage or loss to covered belongings or "
        "buildings. In a rented unit, the owner's building coverage and the tenant's "
        "belongings are separate concerns. Check whose property a policy covers and "
        "whether the loss that occurred is included.\n\n"
        "Motor insurance can address damage to your vehicle or liability for harm you "
        "cause to others, depending on the coverage. Damage from a collision and damage "
        "from flooding may be handled by different parts of a policy.\n\n"
        "Practice: After a flood damages your vehicle and a laptop inside it, which items "
        "and causes of loss would you look for in the policy?",
    ),
    (
        "Accident and Travel Insurance",
        "Personal accident coverage typically pays specified benefits for accidental "
        "injury, disability, or death. The policy defines the events and activities that "
        "qualify and the benefit available for each.\n\n"
        "Depending on the plan, travel coverage may help with emergency medical expenses, "
        "baggage loss, or cancellation for listed reasons. Check the travel dates, "
        "destinations, exclusions, and any rules about activities or existing health conditions.\n\n"
        "Practice: A trip includes a hike and a nonrefundable booking. Which policy terms "
        "would tell you whether a hiking injury or cancellation could be covered?",
    ),
    (
        "Preparing and Filing a Claim",
        "A claim is a request for a benefit under a policy. Find the steps and deadlines "
        "in the policy and use the insurer's official contact channel. The insurer may "
        "ask for a claim form, receipts, photos, or a report, depending on what happened.\n\n"
        "Keep copies of your documents and track when and how you reported the loss. If "
        "the payment is lower than expected or the claim is denied, ask for the written "
        "reason and compare it with your coverage, limits, and exclusions.\n\n"
        "Practice: If water damages your room, what records could you safely collect to "
        "show what happened and what was damaged?",
    ),
    (
        "Evaluating Insurance Offers",
        "Compare offers for the same type of coverage. Review the premium, dates, limits, "
        "exclusions, and claims process in writing. A low price may reflect narrower "
        "coverage, so compare what each policy would do for the same example loss.\n\n"
        "Pressure to pay immediately, missing policy terms, and payments to an "
        "unverified account are warning signs. Use the Philippine Insurance Commission "
        "resources in Insurance Corner to find independent contact information and "
        "check the seller and payment instructions. Treat one-time codes and passwords as private.\n\n"
        "Practice: A seller asks for a transfer today and promises the policy next week. "
        "Which details would you independently check before making a payment?",
    ),
]


def normalized_title(title):
    return " ".join(title.split()).casefold()


def add_starter_lessons(apps, schema_editor):
    Lesson = apps.get_model("lessons", "Lesson")
    lessons = Lesson.objects.using(schema_editor.connection.alias)
    titles = list(lessons.values_list("title", flat=True))
    slots = len(STARTER_LESSONS) - len(titles)
    if slots <= 0:
        return

    existing_titles = {normalized_title(title) for title in titles}
    missing = [
        Lesson(title=title, content=content)
        for title, content in STARTER_LESSONS
        if normalized_title(title) not in existing_titles
    ]
    lessons.bulk_create(missing[:slots])


class Migration(migrations.Migration):
    dependencies = [("lessons", "0007_add_insurance_corner_resources")]
    operations = [migrations.RunPython(add_starter_lessons, migrations.RunPython.noop)]
