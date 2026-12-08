from django.db import migrations


def add_knowledge_check(apps, schema_editor):
    Quiz = apps.get_model("lessons", "Quiz")
    Question = apps.get_model("lessons", "Question")
    database = schema_editor.connection.alias
    quiz, created = Quiz.objects.using(database).get_or_create(
        kind="check", defaults={"title": "Insurance knowledge check"}
    )
    if not created:
        return
    Question.objects.using(database).bulk_create([
        Question(
            quiz=quiz,
            prompt="What is an insurance premium?",
            option_a="A fee you pay for insurance coverage",
            option_b="A list of events the policy excludes",
            option_c="A request for payment after a loss",
            correct_answer="a",
            explanation="The premium is the price of coverage. The policy explains what it covers.",
        ),
        Question(
            quiz=quiz,
            prompt="Where can you check whether a policy excludes a particular loss?",
            option_a="A promotional message for the policy",
            option_b="The policy wording, including its exclusions",
            option_c="The amount of the first premium alone",
            correct_answer="b",
            explanation="Exclusions describe losses or situations the policy does not cover.",
        ),
        Question(
            quiz=quiz,
            prompt="What is a claim?",
            option_a="A discount for paying a premium early",
            option_b="A list of available coverage options",
            option_c="A request for a benefit under an insurance policy",
            correct_answer="c",
            explanation="A claim asks the insurer to provide a benefit for an event covered by the policy.",
        ),
        Question(
            quiz=quiz,
            prompt="A seller asks you to pay today and promises to send the policy later. What should you do first?",
            option_a="Pause and verify the seller, the payment channel, and the written policy terms",
            option_b="Send a small deposit to reserve coverage",
            option_c="Pay if the seller's profile has several good reviews",
            correct_answer="a",
            explanation="Take time to check the seller and written terms through independent official channels before paying.",
        ),
    ])


class Migration(migrations.Migration):
    dependencies = [("lessons", "0004_learning_assessments")]
    operations = [migrations.RunPython(add_knowledge_check, migrations.RunPython.noop)]
