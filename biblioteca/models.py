from datetime import date, timedelta

from django.db import models


class Autor(models.Model):
    nome = models.CharField(max_length=120)
    nacionalidade = models.CharField(max_length=60, blank=True)
    data_nascimento = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "autor"
        verbose_name_plural = "autores"

    def __str__(self):
        return self.nome


class Categoria(models.Model):
    nome = models.CharField(max_length=60, unique=True)
    descricao = models.CharField(max_length=300, blank=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "categoria"
        verbose_name_plural = "categorias"

    def __str__(self):
        return self.nome


class Livro(models.Model):
    titulo = models.CharField(max_length=200)
    isbn = models.CharField(max_length=13, unique=True)
    ano_publicacao = models.PositiveIntegerField()
    editora = models.CharField(max_length=100)
    total_exemplares = models.PositiveIntegerField(default=1)
    autor = models.ForeignKey(Autor, on_delete=models.PROTECT, related_name="livros")
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name="livros")

    class Meta:
        ordering = ["titulo"]
        verbose_name = "livro"
        verbose_name_plural = "livros"

    def __str__(self):
        return self.titulo

    @property
    def emprestimos_ativos(self):
        return self.emprestimos.filter(data_devolucao__isnull=True).count()

    @property
    def exemplares_disponiveis(self):
        return self.total_exemplares - self.emprestimos_ativos

    @property
    def disponivel(self):
        return self.exemplares_disponiveis > 0


class Leitor(models.Model):
    nome = models.CharField(max_length=120)
    email = models.EmailField(unique=True)
    matricula = models.CharField(max_length=20, unique=True)
    ativo = models.BooleanField(default=True)

    class Meta:
        ordering = ["nome"]
        verbose_name = "leitor"
        verbose_name_plural = "leitores"

    def __str__(self):
        return self.nome


class Emprestimo(models.Model):
    PRAZO_DIAS = 14
    LIMITE_POR_LEITOR = 3

    livro = models.ForeignKey(Livro, on_delete=models.PROTECT, related_name="emprestimos")
    leitor = models.ForeignKey(Leitor, on_delete=models.PROTECT, related_name="emprestimos")
    data_emprestimo = models.DateField(default=date.today)
    data_prevista_devolucao = models.DateField(blank=True)
    data_devolucao = models.DateField(null=True, blank=True)

    class Meta:
        ordering = ["-data_emprestimo", "-id"]
        verbose_name = "emprestimo"
        verbose_name_plural = "emprestimos"

    def __str__(self):
        return f"{self.livro} para {self.leitor}"

    @property
    def devolvido(self):
        return self.data_devolucao is not None

    @property
    def em_atraso(self):
        return not self.devolvido and date.today() > self.data_prevista_devolucao

    def save(self, *args, **kwargs):
        if not self.data_prevista_devolucao:
            self.data_prevista_devolucao = self.data_emprestimo + timedelta(days=self.PRAZO_DIAS)
        super().save(*args, **kwargs)
