from datetime import date

from rest_framework import serializers

from .models import Autor, Categoria, Emprestimo, Leitor, Livro


class AutorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Autor
        fields = ("id", "nome", "nacionalidade", "data_nascimento")

    def validate_nome(self, value):
        nome = value.strip()
        if len(nome) < 3:
            raise serializers.ValidationError("O nome deve possuir pelo menos 3 caracteres.")
        return nome

    def validate_data_nascimento(self, value):
        if value and value > date.today():
            raise serializers.ValidationError("A data de nascimento não pode estar no futuro.")
        return value


class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ("id", "nome", "descricao")

    def validate_nome(self, value):
        nome = value.strip()
        if len(nome) < 3:
            raise serializers.ValidationError("O nome deve possuir pelo menos 3 caracteres.")
        return nome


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

    def validate_titulo(self, value):
        titulo = value.strip()
        if len(titulo) < 2:
            raise serializers.ValidationError("O título deve possuir pelo menos 2 caracteres.")
        return titulo

    def validate_isbn(self, value):
        isbn = value.strip().replace("-", "")
        if not isbn.isdigit() or len(isbn) != 13:
            raise serializers.ValidationError("O ISBN deve conter exatamente 13 dígitos numéricos.")
        return isbn

    def validate_ano_publicacao(self, value):
        ano_atual = date.today().year
        if value < 1450 or value > ano_atual:
            raise serializers.ValidationError(
                f"O ano de publicação deve estar entre 1450 e {ano_atual}."
            )
        return value

    def validate_total_exemplares(self, value):
        if value < 1:
            raise serializers.ValidationError("O livro deve possuir pelo menos 1 exemplar.")
        return value

    def validate(self, attrs):
        if self.instance is not None:
            total = attrs.get("total_exemplares", self.instance.total_exemplares)
            emprestados = self.instance.emprestimos_ativos
            if total < emprestados:
                raise serializers.ValidationError(
                    {
                        "total_exemplares": (
                            f"Há {emprestados} exemplar(es) emprestado(s); "
                            "o total não pode ser menor que isso."
                        )
                    }
                )
        return attrs


class LeitorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Leitor
        fields = ("id", "nome", "email", "matricula", "ativo")

    def validate_nome(self, value):
        nome = value.strip()
        if len(nome) < 3:
            raise serializers.ValidationError("O nome deve possuir pelo menos 3 caracteres.")
        return nome

    def validate_matricula(self, value):
        matricula = value.strip()
        if len(matricula) < 3:
            raise serializers.ValidationError("A matrícula deve possuir pelo menos 3 caracteres.")
        return matricula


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

    def validate_data_emprestimo(self, value):
        if value > date.today():
            raise serializers.ValidationError("A data do empréstimo não pode estar no futuro.")
        return value

    def validate(self, attrs):
        livro = attrs.get("livro") or getattr(self.instance, "livro", None)
        leitor = attrs.get("leitor") or getattr(self.instance, "leitor", None)

        if livro is None or leitor is None:
            return attrs

        if not leitor.ativo:
            raise serializers.ValidationError(
                {"leitor": "Este leitor está inativo e não pode realizar empréstimos."}
            )

        ativos = Emprestimo.objects.filter(leitor=leitor, data_devolucao__isnull=True)
        if self.instance is not None:
            ativos = ativos.exclude(pk=self.instance.pk)

        if ativos.filter(data_prevista_devolucao__lt=date.today()).exists():
            raise serializers.ValidationError(
                {"leitor": "Este leitor possui empréstimo em atraso."}
            )

        if ativos.count() >= Emprestimo.LIMITE_POR_LEITOR:
            raise serializers.ValidationError(
                {
                    "leitor": (
                        f"Este leitor já possui {Emprestimo.LIMITE_POR_LEITOR} "
                        "empréstimos ativos, que é o limite."
                    )
                }
            )

        if ativos.filter(livro=livro).exists():
            raise serializers.ValidationError(
                {"livro": "Este leitor já está com um exemplar deste livro."}
            )

        emprestados = Emprestimo.objects.filter(livro=livro, data_devolucao__isnull=True)
        if self.instance is not None:
            emprestados = emprestados.exclude(pk=self.instance.pk)

        if emprestados.count() >= livro.total_exemplares:
            raise serializers.ValidationError(
                {"livro": f"Não há exemplares disponíveis de '{livro.titulo}'."}
            )

        return attrs
