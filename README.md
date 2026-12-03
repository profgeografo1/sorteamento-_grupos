# 👥 Sorteador Modular de Grupos e Assuntos (SMoga)

Aplicação que busca automatizar o sorteamento de grupos e de assuntos. Ao utilizar Chromebooks *low specs* sabemos das limitações existentes e, visando tais problemas, vos entrego uma solução simples em duas versões.

A versão online visa o menor consumo possível de memória RAM e carga do processador, e o arquivo executável para Windows segue exatamente a mesma linha de leveza e agilidade.

> **Agradeço por utilizar nosso sistema.**  
> *Todos os repositórios presentes são fruto da necessidade de arquivos simples para o dia a dia educacional, munido da utilização de inteligência artificial.*

---

## 🚀 Como Utilizar

Escolha a versão mais adequada para o equipamento disponível em sala de aula:

### 🌐 1. Versão Web / Chromebook (Sem Instalação)
Ideal para Chromebooks educacionais e navegadores em geral, rodando diretamente em uma nova guia com baixíssimo consumo de recursos e salvamento automático no navegador:
* 👉 **[Clique aqui para abrir o Sorteador de Grupos Online](https://profgeografo1.github.io/sorteador-grupos/)** *(atualize o nome do repositório no link se necessário)*

### 💻 2. Versão Desktop para Windows (`.exe`)
Ideal para computadores Windows sem necessidade de instalar Python ou bibliotecas adicionais:
* 👉 **[Baixar Sorteador_Grupos_RSR.exe (Última Versão)](../../releases/latest)**

---

## ✨ Funcionalidades Principais

* **Etapas Independentes (Abas):** Crie, renomeie ou exclua múltiplas etapas de atividades (ex.: *Etapa 1 - Seminários*, *Etapa 2 - Debates*) sem perder os sorteios já realizados.
* **Importação Rápida entre Etapas:** Copie listas de alunos e assuntos de uma etapa para outra com um clique, mantendo os grupos anteriores intactos.
* **Dois Modos de Formação de Grupos:**
  * **Padrão (Alunos por Grupo):** Define o tamanho base da equipe e escolhe se eventuais alunos excedentes serão **distribuídos nos grupos existentes** ou formarão um **grupo menor**.
  * **Vagas por Grupo:** Define exatamente quantas vagas cada grupo terá (ex.: `3, 4, 4, 5`), destacando eventuais alunos fora da capacidade com botão rápido de alocação (`+`).
* **Sorteio de Assuntos / Temas:** Atribui temas aleatoriamente aos grupos (com opção de **permitir ou bloquear repetição de tema**) e permite **resortear apenas os assuntos** mantendo os integrantes.
* **Edição Direta e Exportação:** Clique em qualquer grupo, tema ou aluno para editar manualmente, adicionar/remover integrantes e copiar o resultado formatado para colar no Google Sala de Aula, WhatsApp ou documentos.

---

## 🛠️ Arquitetura e Desenvolvimento

O projeto foi construído com foco em zero dependências externas, execução instantânea e baixa pegada de memória:

* **Versão Web (`index.html`):**
  * Desenvolvida em **JavaScript puro (Vanilla JS)** com embaralhamento imparcial **Fisher-Yates**, interface escura (*Dark Mode*) de alto contraste e persistência local automática via `localStorage`.
* **Versão Desktop (`sorteador_grupos.py`):**
  * Transposta para **Python 3** utilizando exclusivamente bibliotecas nativas (`tkinter`, `json`, `random`, `hashlib`, `base64`), salvando as etapas localmente em arquivo JSON (`sorteador_grupos_etapas_v1.json`).
* **Compilação Automatizada (CI/CD):**
  * Configurada via **GitHub Actions** (`.github/workflows/build-sorteador-exe.yml`) com **PyInstaller**, compilando e publicando o executável Windows `.exe` automaticamente a cada atualização no código Python.
* **Integridade e Autoria:**
  * Ambas as versões contam com verificação interna de integridade para preservação dos créditos e links oficiais do projeto.

### Executando o código-fonte localmente (Opcional)
Caso deseje rodar diretamente via interpretador Python:
```bash
python sorteador_grupos.py
