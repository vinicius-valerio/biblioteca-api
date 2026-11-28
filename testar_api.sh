#!/usr/bin/env bash
# Roteiro de testes da API da Biblioteca.
# Uso: com o servidor no ar (uv run python manage.py runserver), rode ./testar_api.sh

set -u
API="${API:-http://127.0.0.1:8000/api}"

py() { python3 -c "import sys,json;$1"; }
codigo() { curl -s -o /dev/null -w "%{http_code}" "$@"; }
titulos() { py "print([l['titulo'] for l in json.load(sys.stdin)['results']])"; }

ok=0
falhou=0
verificar() {
  if [ "$2" = "$3" ]; then
    echo "  ok     $1 ($3)"
    ok=$((ok + 1))
  else
    echo "  FALHA  $1 — esperado $2, obtido $3"
    falhou=$((falhou + 1))
  fi
}

echo "API em $API"
if ! curl -s -o /dev/null "$API/livros/"; then
  echo "Servidor fora do ar. Rode: uv run python manage.py runserver"
  exit 1
fi

AUTOR=$(curl -s "$API/autores/" | py "print(json.load(sys.stdin)['results'][0]['id'])")
CATEGORIA=$(curl -s "$API/categorias/" | py "print(json.load(sys.stdin)['results'][0]['id'])")

echo
echo "== 1. CRUD do recurso principal (livros) =="
verificar "GET da colecao"  200 "$(codigo "$API/livros/")"
verificar "GET individual"  200 "$(codigo "$API/livros/$(curl -s "$API/livros/" | py "print(json.load(sys.stdin)['results'][0]['id'])")/")"
verificar "GET inexistente" 404 "$(codigo "$API/livros/999999/")"

RESP=$(curl -s -w "\n%{http_code}" -X POST "$API/livros/" -H "Content-Type: application/json" \
  -d "{\"titulo\":\"Livro de Teste\",\"isbn\":\"0000000000001\",\"ano_publicacao\":2024,\"editora\":\"Teste\",\"total_exemplares\":2,\"autor\":$AUTOR,\"categoria\":$CATEGORIA}")
verificar "POST cria" 201 "$(echo "$RESP" | tail -1)"
NOVO_ID=$(echo "$RESP" | sed '$d' | py "print(json.load(sys.stdin)['id'])")

verificar "PUT atualiza por completo" 200 "$(codigo -X PUT "$API/livros/$NOVO_ID/" -H "Content-Type: application/json" \
  -d "{\"titulo\":\"Livro de Teste Editado\",\"isbn\":\"0000000000001\",\"ano_publicacao\":2025,\"editora\":\"Teste\",\"total_exemplares\":3,\"autor\":$AUTOR,\"categoria\":$CATEGORIA}")"
verificar "DELETE remove" 204 "$(codigo -X DELETE "$API/livros/$NOVO_ID/")"

echo
echo "== 2. Validacoes =="
verificar "POST sem titulo" 400 "$(codigo -X POST "$API/livros/" -H "Content-Type: application/json" \
  -d "{\"isbn\":\"0000000000009\",\"ano_publicacao\":2024,\"editora\":\"T\",\"autor\":$AUTOR,\"categoria\":$CATEGORIA}")"

INVALIDO="{\"titulo\":\"X\",\"isbn\":\"123\",\"ano_publicacao\":3000,\"editora\":\"T\",\"total_exemplares\":0,\"autor\":$AUTOR,\"categoria\":$CATEGORIA}"
verificar "POST com quatro campos invalidos" 400 "$(codigo -X POST "$API/livros/" -H "Content-Type: application/json" -d "$INVALIDO")"
curl -s -X POST "$API/livros/" -H "Content-Type: application/json" -d "$INVALIDO" \
  | py "d=json.load(sys.stdin);[print('         -',c+':',m[0]) for c,m in d.items()]"

echo
echo "== 3. Consultas =="
echo -n "  busca textual ?search=o       "; curl -s "$API/livros/?search=o" | titulos
echo -n "  ordenacao ?ordering=-ano      "; curl -s "$API/livros/?ordering=-ano_publicacao" | titulos
echo -n "  filtro ?disponivel=true       "; curl -s "$API/livros/?disponivel=true" | titulos
echo -n "  formato da paginacao          "
curl -s "$API/livros/?page=1&page_size=2" | py "d=json.load(sys.stdin);print({k:d[k] for k in ('page','page_size','total_pages')})"
verificar "pagina alem da ultima"   200 "$(codigo "$API/livros/?page=999")"
verificar "page_size acima de 100"  400 "$(codigo "$API/livros/?page_size=101")"

echo
echo "== 4. Regra de negocio: emprestimo e devolucao =="
LIVRO=$(curl -s "$API/livros/?disponivel=true&page_size=1" | py "print(json.load(sys.stdin)['results'][0]['id'])")
LEITORES=$(curl -s "$API/leitores/?ativo=true" | py "d=json.load(sys.stdin)['results'];print(d[0]['id'], d[1]['id'] if len(d)>1 else d[0]['id'])")
L1=$(echo "$LEITORES" | cut -d' ' -f1)
L2=$(echo "$LEITORES" | cut -d' ' -f2)
echo "  livro $LIVRO, leitores $L1 e $L2"

RESP=$(curl -s -w "\n%{http_code}" -X POST "$API/emprestimos/" -H "Content-Type: application/json" \
  -d "{\"livro\":$LIVRO,\"leitor\":$L1}")
verificar "emprestimo criado" 201 "$(echo "$RESP" | tail -1)"
CORPO=$(echo "$RESP" | sed '$d')
EMP_ID=$(echo "$CORPO" | py "print(json.load(sys.stdin)['id'])")
echo "         prazo calculado automaticamente: $(echo "$CORPO" | py "print(json.load(sys.stdin)['data_prevista_devolucao'])")"

verificar "segundo pedido do mesmo livro recusado" 400 "$(codigo -X POST "$API/emprestimos/" -H "Content-Type: application/json" \
  -d "{\"livro\":$LIVRO,\"leitor\":$L2}")"
curl -s -X POST "$API/emprestimos/" -H "Content-Type: application/json" -d "{\"livro\":$LIVRO,\"leitor\":$L2}" \
  | py "d=json.load(sys.stdin);[print('         -',m[0]) for m in d.values()]"

verificar "devolucao registrada"      200 "$(codigo -X POST "$API/emprestimos/$EMP_ID/devolver/")"
verificar "devolver duas vezes falha" 400 "$(codigo -X POST "$API/emprestimos/$EMP_ID/devolver/")"

RESP=$(curl -s -w "\n%{http_code}" -X POST "$API/emprestimos/" -H "Content-Type: application/json" \
  -d "{\"livro\":$LIVRO,\"leitor\":$L2}")
verificar "o mesmo pedido que falhou agora e aceito" 201 "$(echo "$RESP" | tail -1)"
ULTIMO=$(echo "$RESP" | sed '$d' | py "print(json.load(sys.stdin)['id'])")
curl -s -o /dev/null -X POST "$API/emprestimos/$ULTIMO/devolver/"

echo
echo "  ------------------------------"
printf "   %d testes ok, %d falharam\n" "$ok" "$falhou"
echo "  ------------------------------"
[ "$falhou" -eq 0 ]
