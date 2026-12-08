from django.db import migrations


def add_resources(apps, schema_editor):
    resources = apps.get_model("lessons", "InsuranceResource").objects.using(
        schema_editor.connection.alias
    )
    entries = [
        (
            "basics", "Reading an insurance policy",
            "A premium is the price of coverage. A coverage limit caps what a policy pays "
            "for a covered loss. Exclusions describe situations the policy leaves out. "
            "Check these details alongside any deductible and the steps for making a claim.",
            "",
        ),
        (
            "types", "Health insurance",
            "Health insurance helps pay for eligible medical expenses, subject to the "
            "policy terms. Read which services and providers are covered and what costs "
            "you may need to pay yourself.",
            "",
        ),
        (
            "types", "Life insurance",
            "Life insurance generally pays a benefit to named beneficiaries if the insured "
            "person dies while the policy is in force. Review how much the policy pays, "
            "how long coverage lasts, and any exclusions.",
            "",
        ),
        (
            "types", "Property and motor insurance",
            "Property policies can cover damage to belongings or buildings. Motor policies "
            "can cover vehicle damage, liability to others, or both, depending on the policy. "
            "Check which events each policy covers.",
            "",
        ),
        (
            "links", "Insurance Commission consumer FAQs",
            "Learn about insurance policies and consumer assistance from the Philippine Insurance Commission.",
            "https://site.insurance.gov.ph/faqs/",
        ),
        (
            "links", "Directory of insurance companies",
            "Find the Philippine Insurance Commission's official directory and check the date of its latest list.",
            "https://site.insurance.gov.ph/life-and-non-life-companies/",
        ),
        (
            "links", "Insurance Commission contact information",
            "Find official contact details for consumer questions and assistance.",
            "https://site.insurance.gov.ph/contact-us/",
        ),
    ]
    for category, title, content, url in entries:
        resources.get_or_create(
            category=category, title=title, defaults={"content": content, "url": url}
        )


class Migration(migrations.Migration):
    dependencies = [("lessons", "0006_insuranceresource")]
    operations = [migrations.RunPython(add_resources, migrations.RunPython.noop)]
