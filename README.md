# GuaipeCare

Coleira inteligente comunitária com NFC e aplicação web para consultar informações de saúde de cães e gatos e registrar avistamentos voluntários. A tag armazena apenas uma URL: não depende de GPS ativo ou bateria na coleira.

Projeto desenvolvido na disciplina de **Metodologia Científica para Computação**, Universidade Federal de Pelotas (UFPel).

**English:** A Flask/SQLite prototype for NFC-based community animal care. It provides public animal profiles and optional browser-based sighting submissions, without continuous GPS tracking.

## Funcionamento

1. A pessoa lê a tag NFC (ou acessa a URL do animal) e abre o perfil no navegador.
2. O perfil apresenta as informações cadastradas, galeria e horário do último avistamento.
3. Ao tocar em **Registrar avistamento**, o navegador solicita permissão para obter a localização.
4. Somente quando a localização é obtida e a API confirma o registro, o horário é atualizado.

```text
Tag NFC → GET /a/<tag> → perfil do animal
                           ↓ registro voluntário
                 Geolocation API + fetch
                           ↓
                 POST /avistamento/<tag>
                           ↓
                    Flask → SQLite
```

Esse fluxo registra a posição do dispositivo que encontrou o animal, não a posição contínua do animal.

## Demonstração local

Testado com Python 3.12 e Flask 3.1.

```bash
git clone https://github.com/LucioVagner/guaipeCare.git
cd guaipeCare
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run.py
```

Abra [http://localhost:5000](http://localhost:5000). Com um banco novo, o modo de demonstração cadastra dois perfis ilustrativos, sem localizações ou registros de vacinação inventados.

| Animal | Perfil |
|---|---|
| Almofadinhas | [localhost:5000/a/almofadinhas](http://localhost:5000/a/almofadinhas) |
| Caramelo | [localhost:5000/a/QI3u1Kd84hk](http://localhost:5000/a/QI3u1Kd84hk) |

`python seed.py` adiciona os perfis ausentes sem sobrescrever os registros existentes. Um banco criado em versões anteriores poderá conter dados antigos de demonstração: use outro arquivo SQLite para testar esta versão sem alterar seu banco anterior.

```bash
GUIAPECARE_DATABASE_URL=sqlite:///demo-nova.db python run.py
```

### Usar com uma tag NFC

Grave um registro URI/NDEF na tag, contendo a URL HTTPS do perfil, por exemplo `https://seu-dominio/a/almofadinhas`. O celular precisa oferecer suporte à leitura dessa tag. O navegador exige um contexto seguro (HTTPS ou localhost) para geolocalização.

## API

| Método e rota | Função |
|---|---|
| `GET /` | Menu dos animais no modo demo |
| `GET /a/<tag>` | Perfil público |
| `POST /avistamento/<tag>` | Registrar coordenadas |
| `GET /tecnologias` | Material de apresentação do projeto |

O endpoint aceita JSON com números dentro dos limites de latitude e longitude. Retorna 201 em caso de sucesso, 400 para dados inválidos, 404 para tags inexistentes, 413 para requisições grandes e 429 para registros repetidos no intervalo configurado.

Exemplo **somente para teste com banco de demonstração**, usando coordenadas fictícias:

```bash
curl -X POST http://localhost:5000/avistamento/almofadinhas \
  -H 'Content-Type: application/json' \
  -d '{"latitude": 0, "longitude": 0}'
```

Para consultar registros localmente, use `python ver_avistamentos.py`. O comando imprime coordenadas; restrinja o acesso ao terminal e banco.

## Privacidade e segurança

- A geolocalização é solicitada apenas após ação explícita. Permissão negada, falhas ou timeout não geram nenhum registro.
- Os perfis públicos exibem o horário, não as coordenadas.
- A aplicação armazena coordenadas, horário e ID do animal, sem exigir cadastro do visitante. Logs do servidor de hospedagem podem conter informações de acesso.
- Há validação de coordenadas, limite de corpo da requisição e intervalo de 60 segundos entre registros de uma mesma tag. O intervalo é uma proteção simples, não uma garantia contra abuso simultâneo ou falsificação de GPS.
- Tags aleatórias dificultam adivinhação, mas uma URL pública compartilhada não é autenticação.

O modo de demonstração é o padrão para uso local. Fora da demo, defina `GUIAPECARE_DEMO=0`, forneça uma `SECRET_KEY` própria e configure o banco via `GUIAPECARE_DATABASE_URL`. A listagem de animais fica desativada e não há seed automático.

Não exponha o servidor de desenvolvimento do Flask à internet. Para uma implantação real, ainda são necessários HTTPS, servidor de produção, controle de acesso administrativo, política de retenção de dados e proteção contra escrita abusiva. Não use dados reais de pessoas ou animais sem autorização.

## Testes

```bash
python -m unittest discover -s tests -v
node --test tests/geolocalizacao.test.js
```

Os testes Python usam SQLite em memória, sem acessar o banco de demonstração. Os testes JavaScript simulam o navegador e verificam que não há envio sem ação ou autorização.

## Estrutura

```text
app/
  models.py                  Animal e Avistamento
  routes_public.py           Páginas e endpoint de avistamento
  templates/                 Perfis, menu demo, apresentação
  static/                    CSS, JavaScript e mídia
tests/                       Testes de backend e geolocalização
config.py                    Configuração local e de demonstração
run.py                       Ponto de entrada
seed.py                      Perfis de teste
ver_avistamentos.py           Consulta local do histórico
docs/                        Material acadêmico
```

[Business Model Canvas](docs/canvas_guaipecare.pdf)

## Escopo

O protótipo contempla perfis, galeria, registro voluntário, persistência SQLite e consulta local. Painel administrativo autenticado, cadastro por cuidadores, mapa protegido de avistamentos e QR Code são evoluções futuras. Ainda não houve validação desta revisão em uma coleira física ou em campo.

## Equipe

- Lucas Dias
- Lúcio Vagner
- Luísa Böhm

**Professoras:** Ana Marilza Pernas e Tatiana Aires.

Universidade Federal de Pelotas — UFPel
