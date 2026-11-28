from rest_framework import serializers

from .models import Autor, Categoria, Emprestimo, Leitor, Livro


class AutorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Autor
        fields = ("id", "nome", "nacionalidade", "data_nascimento")


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ("id", "nome", "descricao")


class LivroSerializer(serializers.ModelSerializer):
    autor_nome = serializers.CharField(source="autor.nome", read_only=True)
    categoria_nome = serializers.CharField(source="categoria.nome", read_only=True)
    exemplares_disponiveis = serializers.IntegerField(read_only=True)
    disponivel = serializers.BooleanField(read_only=True)

    class Meta:
        model = Livro
        fields = (
            "id",
            "titulo",
            "isbn",
            "ano_publicacao",
            "editora",
            "total_exemplares",
            "autor",
            "autor_nome",
            "categoria",
            "categoria_nome",
            "exemplares_disponiveis",
            "disponivel",
        )


class LeitorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Leitor
        fields = ("id", "nome", "email", "matricula", "ativo")


class EmprestimoSerializer(serializers.ModelSerializer):
    livro_titulo = serializers.CharField(source="livro.titulo", read_only=True)
    leitor_nome = serializers.CharField(source="leitor.nome", read_only=True)
    devolvido = serializers.BooleanField(read_only=True)
    em_atraso = serializers.BooleanField(read_only=True)

    class Meta:
        model = Emprestimo
        fields = (
            "id",
            "livro",
            "livro_titulo",
            "leitor",
            "leitor_nome",
            "data_emprestimo",
            "data_prevista_devolucao",
            "data_devolucao",
            "devolvido",
            "em_atraso",
        )
        read_only_fields = ("data_prevista_devolucao", "data_devolucao")
