# Insurance — Aplicação Web para Análise de Dados

Projeto didático desenvolvido em Python e Streamlit com o objetivo de apresentar conceitos de desenvolvimento web, manipulação de dados, persistência de informações e visualização interativa.

## Tecnologias utilizadas

- Python 3.12
- Streamlit
- Pandas
- Plotly Express

## Funcionalidades

### Consulta

- Visualização dos registros.
- Filtros por região e condição de fumante.
- Edição de registros.
- Exclusão de registros com confirmação.

### Cadastro

- Inclusão de novos registros.
- Identificação única utilizando UUID.
- Persistência dos dados em arquivo CSV.

### Dashboard

- Valor médio cobrado por região.
- Distribuição dos valores cobrados por condição de fumante.

## Base de dados

O projeto utiliza a base Insurance, contendo informações sobre idade, sexo, IMC, dependentes, condição de fumante, região e custos médicos.

Arquivo utilizado: `dados/insurance.csv`.
A referência exata da fonte original da base não está documentada no material do curso.

### Observação sobre a coluna `charges`

O arquivo original possui a coluna `charges` com os valores gravados com pontos de milhar sobrepostos ao separador decimal (ex.: `2.198.447.061`), o que impede a leitura direta como número decimal e não permite recuperar com segurança o valor original. Por isso, a aplicação remove os pontos e trata a coluna como um número inteiro. Essa limitação é mantida de propósito como material de estudo sobre limpeza de dados.

## Instalação

Com o ambiente virtual Python ativado, execute:

```
python -m pip install -r requirements.txt
```

## Execução

```
python -m streamlit run app.py
```

## Persistência dos dados

A aplicação utiliza um arquivo CSV como mecanismo de armazenamento.

Quando executada localmente, as alterações são gravadas no arquivo `dados/insurance.csv`.

Quando publicada no Streamlit Community Cloud, as alterações realizadas no CSV podem ser perdidas após reinicializações, novas publicações ou substituições da instância. As alterações realizadas na aplicação publicada não são enviadas automaticamente ao repositório GitHub.

Para aplicações de produção, recomenda-se utilizar um banco de dados com armazenamento persistente.

## Finalidade

Projeto desenvolvido para fins educacionais, demonstrando a integração entre desenvolvimento web, análise de dados e visualização interativa.
