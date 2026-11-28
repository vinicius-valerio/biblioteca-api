from datetime import date

from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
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

    @action(detail=True, methods=["post"])
    def devolver(self, request, pk=None):
        emprestimo = self.get_object()

        if emprestimo.devolvido:
            return Response(
                {"detail": "Este empréstimo já foi devolvido."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        emprestimo.data_devolucao = date.today()
        emprestimo.save()

        return Response(self.get_serializer(emprestimo).data, status=status.HTTP_200_OK)
