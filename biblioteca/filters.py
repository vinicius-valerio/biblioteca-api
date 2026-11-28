from datetime import date

from django.db.models import Count, F, Q
from django_filters import rest_framework as filters

from .models import Emprestimo, Livro


class LivroFilter(filters.FilterSet):
    editora = filters.CharFilter(field_name="editora", lookup_expr="icontains")
    ano_minimo = filters.NumberFilter(field_name="ano_publicacao", lookup_expr="gte")
    ano_maximo = filters.NumberFilter(field_name="ano_publicacao", lookup_expr="lte")
    disponivel = filters.BooleanFilter(method="filtrar_disponivel")

    class Meta:
        model = Livro
        fields = ("autor", "categoria", "editora", "ano_minimo", "ano_maximo", "disponivel")

    def filtrar_disponivel(self, queryset, name, value):
        queryset = queryset.annotate(
            ativos=Count("emprestimos", filter=Q(emprestimos__data_devolucao__isnull=True))
        )
        if value:
            return queryset.filter(ativos__lt=F("total_exemplares"))
        return queryset.filter(ativos__gte=F("total_exemplares"))


class EmprestimoFilter(filters.FilterSet):
    data_inicio = filters.DateFilter(field_name="data_emprestimo", lookup_expr="gte")
    data_fim = filters.DateFilter(field_name="data_emprestimo", lookup_expr="lte")
    devolvido = filters.BooleanFilter(method="filtrar_devolvido")
    em_atraso = filters.BooleanFilter(method="filtrar_em_atraso")

    class Meta:
        model = Emprestimo
        fields = ("livro", "leitor", "data_inicio", "data_fim", "devolvido", "em_atraso")

    def filtrar_devolvido(self, queryset, name, value):
        return queryset.filter(data_devolucao__isnull=not value)

    def filtrar_em_atraso(self, queryset, name, value):
        atrasados = Q(data_devolucao__isnull=True, data_prevista_devolucao__lt=date.today())
        if value:
            return queryset.filter(atrasados)
        return queryset.exclude(atrasados)
