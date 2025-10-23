# Guia de Ambiente Virtual (venv)

## O que é um Ambiente Virtual?

Um ambiente virtual Python é um diretório isolado que contém uma instalação independente do Python e suas bibliotecas. Isso significa que:

- Cada projeto pode ter suas próprias dependências, independentemente de outros projetos
- Evita conflitos entre versões de bibliotecas
- Facilita o compartilhamento do projeto (via `requirements.txt`)
- Não polui a instalação global do Python

## Por que usar venv?

### Vantagens

1. **Isolamento**: Cada projeto tem suas próprias dependências
2. **Reprodutibilidade**: Outros desenvolvedores podem recriar o mesmo ambiente
3. **Segurança**: Não afeta o sistema Python global
4. **Organização**: Mantém o projeto limpo e profissional
5. **Múltiplas versões**: Permite usar diferentes versões de bibliotecas em projetos diferentes

### Exemplo de Problema sem venv

```
Projeto A requer opencv-python 4.5.0
Projeto B requer opencv-python 4.8.0
→ Conflito! Apenas uma versão pode estar instalada globalmente
```

Com venv, cada projeto tem sua própria versão isolada.

## Como Funciona?

### Estrutura de Diretórios

Após executar `./setup_venv.sh`, a estrutura ficará:

```
camera-viewer/
├── venv/                    # Ambiente virtual (NÃO comitar no git)
│   ├── bin/                 # Executáveis (Linux/Mac)
│   ├── Scripts/             # Executáveis (Windows)
│   ├── lib/                 # Bibliotecas instaladas
│   └── pyvenv.cfg           # Configuração do venv
├── camera_viewer.py         # Código do projeto
├── requirements.txt         # Lista de dependências
├── setup_venv.sh            # Script de configuração
└── run.sh                   # Script de execução
```

### O que acontece ao ativar?

Quando você executa `source venv/bin/activate`:

1. O PATH do sistema é modificado temporariamente
2. Python e pip agora apontam para o venv, não para o sistema
3. Seu prompt muda para mostrar `(venv)` no início
4. Tudo instalado com `pip` vai para `venv/lib/`

## Comandos Principais

### Criar ambiente virtual
```bash
# Linux/Mac
python3 -m venv venv

# Windows
python -m venv venv
```

### Ativar ambiente virtual
```bash
# Linux/Mac
source venv/bin/activate

# Windows
venv\Scripts\activate

# Git Bash no Windows
source venv/Scripts/activate
```

### Verificar se está ativo
```bash
# O prompt deve mostrar (venv) no início
# Verifique qual Python está sendo usado:
which python      # Linux/Mac
where python      # Windows
```

### Instalar pacotes
```bash
# Com venv ativo
pip install opencv-python
pip install Pillow

# Ou instalar tudo do requirements.txt
pip install -r requirements.txt
```

### Salvar dependências
```bash
# Gera requirements.txt com todas as dependências instaladas
pip freeze > requirements.txt
```

### Desativar ambiente virtual
```bash
deactivate
```

### Remover ambiente virtual
```bash
# Simplesmente delete a pasta
rm -rf venv          # Linux/Mac
rmdir /s venv        # Windows
```

## Boas Práticas

### ✅ FAÇA

1. **Sempre use venv** para projetos Python
2. **Adicione venv/ ao .gitignore** (já está configurado)
3. **Mantenha requirements.txt atualizado**
4. **Ative o venv antes de trabalhar no projeto**
5. **Use scripts de automação** (`setup_venv.sh`, `run.sh`)

### ❌ NÃO FAÇA

1. **Não commite a pasta venv/** no git (é pesada e desnecessária)
2. **Não instale pacotes sem ativar o venv** (vai para o sistema global)
3. **Não misture pip install global com venv**
4. **Não use sudo com pip** (nunca é necessário com venv)

## Fluxo de Trabalho Recomendado

### Primeira vez (Setup)
```bash
# Clone o projeto
git clone <repositório>
cd camera-viewer

# Configure o ambiente
./setup_venv.sh        # Linux/Mac
setup_venv.bat         # Windows
```

### Trabalho diário
```bash
# Execute direto com os scripts
./run.sh               # Linux/Mac
run.bat                # Windows

# Ou ative manualmente
source venv/bin/activate
python camera_viewer.py
deactivate
```

### Adicionando nova dependência
```bash
# Ative o venv
source venv/bin/activate

# Instale a nova biblioteca
pip install nova-biblioteca

# Atualize requirements.txt
pip freeze > requirements.txt

# Commite o requirements.txt atualizado
git add requirements.txt
git commit -m "Add nova-biblioteca dependency"
```

## Troubleshooting

### "python: command not found"
- **Linux/Mac**: Use `python3` em vez de `python`
- **Windows**: Certifique-se que Python está no PATH

### "Permission denied" ao executar scripts
```bash
chmod +x setup_venv.sh run.sh
```

### Venv não ativa no Windows
- Use PowerShell ou CMD, não Git Bash
- Se PowerShell bloquear, execute como admin:
  ```powershell
  Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
  ```

### Pacotes instalados não funcionam
- Certifique-se que o venv está ativo (`which python` deve apontar para venv)
- Reinstale os pacotes: `pip install -r requirements.txt`

### "ModuleNotFoundError" mesmo com venv ativo
- Verifique se está usando o Python correto: `which python`
- Reinstale as dependências: `pip install -r requirements.txt --force-reinstall`

## Alternativas ao venv

Embora venv seja a ferramenta padrão do Python, existem alternativas:

- **virtualenv**: Versão mais antiga e com mais recursos que venv
- **conda**: Gerenciador de ambientes da Anaconda (bom para ciência de dados)
- **pipenv**: Combina pip e venv em uma ferramenta
- **poetry**: Gerenciador moderno de dependências e ambientes

Para este projeto, venv é suficiente e recomendado por ser nativo do Python 3.3+.

## Resumo Rápido

```bash
# Setup (uma vez)
./setup_venv.sh

# Executar (sempre)
./run.sh

# Ou manual
source venv/bin/activate
python camera_viewer.py
deactivate
```

**Lembre-se**: Sempre trabalhe com o venv ativo quando estiver desenvolvendo este projeto!
