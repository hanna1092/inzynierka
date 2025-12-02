from kivymd.uix.selectioncontrol import MDCheckbox
from kivymd.uix.label import MDLabel
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.lang import Builder

Builder.load_file("kivy/form.kv")


def build_form(container, form, callback_select):
    for item in form:
        question_text = item["question"]
        question_id = item["question_id"]
        answers = item["responses"]

        question_box = _Question()
        question_label = _QuestionLabel(text=question_text)
        question_box.add_widget(question_label)

        for answer in answers:
            answer_id = answer["response_id"]
            answer_text = answer["response"]

            answer_row = _AnswearRow()

            checkbox = _FormCheckbox(
                group=str(question_id), 
                on_release=lambda cb, q=question_id, a=answer_id: callback_select(q, a)
            )

            label = _Label(text=answer_text)

            answer_row.add_widget(checkbox)
            answer_row.add_widget(label)

            question_box.add_widget(answer_row)

        container.add_widget(question_box)


class _Question(MDBoxLayout):
    pass

class _QuestionLabel(MDLabel):
    pass

class _AnswearRow(MDBoxLayout):
    pass
class _Label(MDLabel):
    pass

class _FormCheckbox(MDCheckbox):
    pass