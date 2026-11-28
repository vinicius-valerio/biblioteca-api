from datetime import date

from drf_spectacular.utils import extend_schema
from rest_framework import status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.viewsets import ModelViewSet

from .filters import EmprestimoFilter, LivroFilter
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
    filterset_fields = ("nacionalidade",)
    search_fields = ("nome", "nacionalidade")
    ordering_fields = ("nome", "data_nascimento")
    ordering = ("nome",)


class CategoriaViewSet(ModelViewSet):
    queryset = Categoria.objects.all()
    serializer_class = CategoriaSerializer
    search_fields = ("nome", "descricao")
    ordering_fields = ("nome",)
    ordering = ("nome",)


class LivroViewSet(ModelViewSet):
    queryset = Livro.objects.select_related("autor", "categoria")
    serializer_class = LivroSerializer
    filterset_class = LivroFilter
    search_fields = ("titulo", "isbn", "editora", "autor__nome", "categoria__nome")
    ordering_fields = ("titulo", "ano_publicacao", "editora", "autor__nome")
    ordering = ("titulo",)


class LeitorViewSet(ModelViewSet):
    queryset = Leitor.objects.all()
    serializer_class = LeitorSerializer
    filterset_fields = ("ativo",)
    search_fields = ("nome", "email", "matricula")
    ordering_fields = ("nome", "matricula")
    ordering = ("nome",)


class EmprestimoViewSet(ModelViewSet):
    queryset = Emprestimo.objects.select_related("livro", "leitor")
    serializer_class = EmprestimoSerializer
    filterset_class = EmprestimoFilter
    search_fields = ("livro__titulo", "leitor__nome", "leitor__matricula")
    ordering_fields = ("data_emprestimo", "data_prevista_devolucao", "data_devolucao")
    ordering = ("-data_emprestimo",)

    @extend_schema(
        request=None,
        responses={200: EmprestimoSerializer},
        summary="Registra a devolução de um empréstimo",
        description=(
            "Grava a data de devolução com a data de hoje e libera o exemplar "
            "para novos empréstimos. Responde 400 se o empréstimo já foi devolvido."
        ),
    )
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
