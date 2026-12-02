from navigation_demo.views import cv_flat_question_answer, cv_page_answer, cv_question_answer, cv_questionnaire_answer

urlpatterns = (
    cv_questionnaire_answer.urlpatterns
    + cv_page_answer.urlpatterns
    + cv_question_answer.urlpatterns
    + cv_flat_question_answer.urlpatterns
)
