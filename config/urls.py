from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import (
    SpectacularAPIView,
    SpectacularRedocView,
    SpectacularSwaggerView,
)
from rest_framework.routers import DefaultRouter

from biblioteca.views import (
    AutorViewSet,
    CategoriaViewSet,
    EmprestimoViewSet,
    LeitorViewSet,
    LivroViewSet,
)

router = DefaultRouter()
router.register("autores", AutorViewSet, basename="autor")
router.register("categorias", CategoriaViewSet, basename="categoria")
router.register("livros", LivroViewSet, basename="livro")
router.register("leitores", LeitorViewSet, basename="leitor")
router.register("emprestimos", EmprestimoViewSet, basename="emprestimo")

urlpatterns = [
    path("admin/", admin.site.urls),
    path("api/", include(router.urls)),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="swagger-ui"),
    path("api/redoc/", SpectacularRedocView.as_view(url_name="schema"), name="redoc"),
]
