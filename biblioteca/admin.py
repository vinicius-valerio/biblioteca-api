from django.contrib import admin

from .models import Autor, Categoria, Emprestimo, Leitor, Livro


@admin.register(Autor)
class AutorAdmin(admin.ModelAdmin):
    list_display = ["nome", "nacionalidade", "data_nascimento"]
    search_fields = ["nome"]


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ["nome", "descricao"]
    search_fields = ["nome"]


@admin.register(Livro)
class LivroAdmin(admin.ModelAdmin):
    list_display = ["titulo", "autor", "categoria", "ano_publicacao", "total_exemplares", "exemplares_disponiveis"]
    list_filter = ["categoria", "autor"]
    search_fields = ["titulo", "isbn"]


@admin.register(Leitor)
class LeitorAdmin(admin.ModelAdmin):
    list_display = ["nome", "email", "matricula", "ativo"]
    list_filter = ["ativo"]
    search_fields = ["nome", "email", "matricula"]


@admin.register(Emprestimo)
class EmprestimoAdmin(admin.ModelAdmin):
    list_display = ["livro", "leitor", "data_emprestimo", "data_prevista_devolucao", "data_devolucao"]
    list_filter = ["data_emprestimo", "data_devolucao"]
    search_fields = ["livro__titulo", "leitor__nome"]
