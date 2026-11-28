from rest_framework.viewsets import ModelViewSet

from .models import Autor, Categoria, Emprestimo, Leitor, Livro
from .serializers import (
    AutorSerializer,
    CategoriaSerializer,
    EmprestimoSerializer,
    LeitorSerializer,
    LivroSerializer,
)


class AutorViewSet(ModelViewSet):
    queryset = Autor.objects.all()
    serializer_class = AutorSerializer


class CategoriaViewSet(ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer


class LivroViewSet(ModelViewSet):
    queryset = Livro.objects.select_related("autor", "categoria")
    serializer_class = LivroSerializer


class LeitorViewSet(ModelViewSet):
    queryset = Leitor.objects.all()
    serializer_class = LeitorSerializer


class EmprestimoViewSet(ModelViewSet):
    queryset = Emprestimo.objects.select_related("livro", "leitor")
    serializer_class = EmprestimoSerializer
